// From the project root:
// node .work/player/test.mjs --times 0,8.25,42:46:0.5,190
// node .work/player/test.mjs --live 15 --times 0,3.2,8.5,13
// node .work/player/test.mjs --times 0:209:2 --ticks 1 --sheet 4x5 --out preview
// node .work/player/test.mjs --clock --size 0.5 --times 42.49,42.8,43.11,43.42
import {parseArgs} from 'node:util';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import path from 'node:path';
import {chromium} from 'playwright-core';
import {build} from 'esbuild';
import JSZip from 'jszip';
import {sample} from './sample.mjs';

const base=import.meta.dirname;
const options=Object.fromEntries(['input','times','out','live','ticks','size','sheet','tile','warmup'].map(k=>[k,{type:'string'}]));
for(const k of ['sample','verbose','vocals','clock']) options[k]={type:'boolean'};
const {values}=parseArgs({options});
const live=Number(values.live||0);
const ticks=Number(values.ticks||3);
const warmup=Number(values.warmup||ticks);
const size=Number(values.size||1);
const [cols,rows]=(values.sheet||'0x0').split('x').map(Number);
const tile=Number(values.tile||320);
if(values.sheet&&!(cols>=1&&rows>=1&&cols*tile<=8192&&rows*(tile*.75+20)<=8192))
    throw new Error('Expected --sheet 4x5 [--tile 320]');
if(!(ticks>=1&&warmup>=0&&size>0&&size<=4)) throw new Error('Invalid tick count or scale');
const input=values.input||path.join(base,'../../Neurotoxin.sb3');
const mode=live?'live':'seek';
const out=path.resolve(base,values.out||`${values.sample?'sample-':''}${mode}`);
const times=[];
for (const range of (values.times??(live?'':"0,2,8.5,11,52,96,139,151,186,193")).split(',')) {
    if(!range) continue;
    const [a,b=a,dt=1]=range.split(':').map(Number);
    if(!(a>=0&&b>=a&&dt>0&&b<24*3600)) throw new Error('Bad snapshot times');
    for(let t=a;t<=b+1e-6;t+=dt) times.push(Number(t.toFixed(4)));
}
times.sort((a,b)=>a-b);
if(live&&times.at(-1)>live) throw new Error('Snapshot outside live playback interval');
const project=values.sample?await sample():await readFile(input);
const vocalRows=values.vocals?JSON.parse(await readFile(path.join(base,'../build/vocals.json'),'utf8')):null;
if(vocalRows&&(live||values.sample)) throw new Error('Use --vocals with the score and a simulated clock');
if(values.clock&&(live||values.sample)) throw new Error('Use --clock with the score and a simulated clock');
const zip=await JSZip.loadAsync(project);
const json=await zip.file('project.json').async('string');
const {targets,extensions}=JSON.parse(json);
const missing=targets.flatMap(t=>[...t.costumes,...t.sounds].map(a=>a.md5ext||`${a.assetId}.${a.dataFormat}`)).filter(s=>!zip.file(s));
if(missing.length) throw new Error(`Missing assets: ${missing.join(', ')}`);
await mkdir(out,{recursive:true});
console.log({input:values.sample?'sample':input,bytes:project.length,json:Buffer.byteLength(json),extensions,mode,out});

// Route the official browser bundles and their dynamic chunks entirely in memory.
const modules=['scratch-storage','scratch-svg-renderer','scratch-render','scratch-vm'];
const audio=(await build({absWorkingDir:base,entryPoints:['scratch-audio'],globalName:'AudioEngine',
    bundle:true,platform:'browser',write:false})).outputFiles[0].contents;
const html='<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">'
    +'<canvas width="480" height="360"></canvas><script src="/audio.js"></script>'
    +modules.map(m=>`<script src="/${m}/${m}.js"></script>`).join('');
const browser=await chromium.launch({headless:true,channel:'chrome',args:[
    '--autoplay-policy=no-user-gesture-required','--enable-unsafe-swiftshader',
    '--disable-background-timer-throttling','--disable-renderer-backgrounding'
]});
const issues=[];
const frames=[];
try {
    const page=await browser.newPage({viewport:{width:Math.ceil(480*size)+20,height:Math.ceil(360*size)+20}});
    page.on('pageerror',e=>{issues.push(e.message);console.error(e.stack);});
    page.on('console',m=>{
        const text=m.text();
        if(m.type()==='error') issues.push(text);
        if(values.verbose||m.type()==='error'||(m.type()==='warning'&&!text.includes('GPU stall'))) console.log(m.type(),text.slice(0,300));
    });
    await page.route('**/*',async route=>{
        const url=new URL(route.request().url());
        if(url.hostname!=='stock.invalid') return route.abort();
        if(url.pathname==='/') return route.fulfill({body:html,contentType:'text/html'});
        if(url.pathname==='/audio.js') return route.fulfill({body:Buffer.from(audio),contentType:'text/javascript'});
        if(url.pathname==='/movie.sb3') return route.fulfill({body:project,contentType:'application/octet-stream'});
        const [m,...parts]=url.pathname.slice(1).split('/');
        if(!modules.includes(m)||parts.some(p=>!/^[\w.-]+$/.test(p)||p==='..')) return route.abort();
        return route.fulfill({path:path.join(base,'node_modules/@scratch',m,'dist/web',...parts)});
    });
    await page.goto('https://stock.invalid/');
    await page.exposeFunction('saveFrame',async ({png,...frame})=>{
        const file=`${frame.wanted.toFixed(3).padStart(7,'0')}.png`;
        await writeFile(path.join(out,file),Buffer.from(png.split(',')[1],'base64'));
        frames.push({...frame,file});
        if(values.verbose||times.length<=30||frames.length%20===0)
            console.log(`${file}: timer=${frame.timer.toFixed(3)}s visible=${frame.visible.length} range=${frame.range} audio=${frame.playing}`);
    });
    const loaded=await page.evaluate(async size=>{
        const canvas=document.querySelector('canvas');
        const vm=new VirtualMachine();
        const rt=vm.runtime;
        const renderer=new ScratchRender(canvas);
        const audio=new AudioEngine();
        vm.attachRenderer(renderer);
        vm.attachStorage(new ScratchStorage.ScratchStorage());
        vm.attachAudioEngine(audio);
        vm.attachV2BitmapAdapter(new ScratchSVGRenderer.BitmapAdapter());
        vm.setCompatibilityMode(true);
        renderer.resize(480*size,360*size);
        await audio.audioContext.resume();
        const bytes=await (await fetch('/movie.sb3')).arrayBuffer();
        const start=performance.now();
        await vm.loadProject(bytes);
        const skins=Object.values(renderer._allSkins).filter(s=>s?._svgImage);
        const deadline=performance.now()+6000;
        while(skins.some(s=>!s._svgImageLoaded)&&performance.now()<deadline)
            await new Promise(resolve=>setTimeout(resolve,20));
        const invalid=skins.filter(s=>!s._svgImageLoaded).map(s=>s.id);
        const broken=[];
        const unknown=new Set();
        const sounds=[];
        const players=[];
        let blocks=0,costumes=0;
        for(const target of rt.targets) {
            const sprite=target.sprite;
            costumes+=sprite.costumes.length;
            for(const c of [...sprite.costumes,...sprite.sounds]) {
                if(c.broken||!c.asset||invalid.includes(c.skinId)) broken.push(`${sprite.name}/${c.name}`);
            }
            for(const s of sprite.sounds) {
                const player=sprite.soundBank.getSoundPlayer(s.soundId);
                const buf=player.buffer;
                players.push(player);
                sounds.push({name:s.name,rate:buf.sampleRate,channels:buf.numberOfChannels,duration:buf.duration});
            }
            for(const {opcode,shadow} of Object.values(target.blocks._blocks)) {
                if(shadow) continue;
                blocks++;
                if(!(rt.getOpcodeFunction(opcode)||rt.getIsHat(opcode)||opcode==='procedures_prototype')) unknown.add(opcode);
            }
        }
        Object.assign(window,{vm,rt,renderer,canvas,audio,players});
        return {ms:Math.round(performance.now()-start),size:[canvas.width,canvas.height],targets:rt.targets.length,
            blocks,costumes,svgs:skins.length,broken,invalid,unknown:[...unknown],sounds,context:audio.audioContext.state};
    },size);
    console.log('Loaded',JSON.stringify(loaded));
    if(loaded.invalid.length||loaded.unknown.length||loaded.broken.length||loaded.sounds.some(s=>s.duration<.01))
        issues.push('Broken media or unknown opcodes');
    const result=await page.evaluate(async ({live,times,ticks,warmup,vocalRows,checkClock})=>{
        const clock=rt.ioDevices.clock;
        const t=()=>clock.projectTimer();
        const elapsed=[],gaps=[],events=[],drift=[],writes=[];
        const gl=renderer.gl;
        let pos=0,prev=0,startAudio=null,nonSilent=0;
        const analyser=audio.audioContext.createAnalyser();
        audio.inputNode.connect(analyser);
        const signal=new Float32Array(analyser.fftSize);
        players.forEach((player,i)=>{
            player.on('play',()=>{
                startAudio=audio.currentTime;
                events.push({play:i,t:t(),audio:startAudio});
            });
            player.on('stop',()=>events.push({stop:i,t:t(),audio:audio.currentTime}));
        });
        const snap=wanted=>{
            const visible=rt.targets.filter(o=>o.visible&&!o.isStage).map(o=>({
                name:o.sprite.name,costume:o.sprite.costumes[o.currentCostume]?.name,
                x:o.x,y:o.y,size:o.size,dir:o.direction,ghost:o.effects?.ghost
            }));
            const pixels=new Uint8Array(canvas.width*canvas.height*4);
            gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
            let min=255,max=0;
            for(let p=0;p<pixels.length;p+=16){
                const value=(pixels[p]*3+pixels[p+1]*6+pixels[p+2])/10;
                min=Math.min(value,min);max=Math.max(value,max);
            }
            const stage=rt.getTargetForStage();
            const vars=Object.fromEntries(Object.values(stage.variables).filter(v=>v.type==='').map(v=>[v.name,v.value]));
            return saveFrame({wanted,timer:t(),visible,range:Math.round(max-min),vars,
                playing:players.some(p=>p.isPlaying),png:canvas.toDataURL()});
        };
        const step=rt._step.bind(rt);
        const run=()=>{
            const now=performance.now();
            if(prev) gaps.push(now-prev);
            prev=now;
            step();
            elapsed.push(performance.now()-now);
            if(live&&startAudio!==null&&players.some(p=>p.isPlaying)) {
                analyser.getFloatTimeDomainData(signal);
                if(signal.some(x=>Math.abs(x)>.0001)) nonSilent++;
                drift.push(1000*(audio.currentTime-startAudio-t()));
            }
        };
        let vocalReport=null;
        if(live) {
            await new Promise((resolve,reject)=>{
                const start=performance.now();
                rt._step=()=>{
                    try {
                        run();
                        while(pos<times.length&&times[pos]<=t()) writes.push(snap(times[pos++]));
                        if(t()>=live) {rt.quit();resolve();}
                        if(performance.now()-start>live*1000+10000) reject(new Error('Clock stopped or reset'));
                    } catch(e){rt.quit();reject(e);}
                };
                vm.start();
                vm.greenFlag();
            });
            await Promise.all(writes);
        } else {
            // Only the timer clock changes. Scratch's actual sequencer, blocks, and renderer run.
            const base=rt.currentMSecs;
            let wanted=0;
            rt.updateCurrentMSecs=()=>{rt.currentMSecs=base+wanted*1000;};
            rt.currentStepTime=1000/30;
            vm.greenFlag();
            for(let i=0;i<warmup;i++) run();
            if(vocalRows) {
                const cues=vocalRows.flatMap((row,i)=>row.map(([text,on,off])=>{
                    let names=[text.toLowerCase()];
                    if(text==='dose'&&[15,17,19,46,48,50].includes(i)) names=[...'dose'];
                    if(text==='neurotoxin') names=[i===23?'neur':'neuro','toxin'];
                    return {text,on,off,names};
                }));
                const actors=rt.targets.filter(o=>o.sprite.name.startsWith('13.'));
                const failures=[], deltas=[];
                const fenced=new Map();
                const originalFence=renderer.getFencedPositionOfDrawable;
                renderer.getFencedPositionOfDrawable=function(id,xy){
                    const [x,y]=xy;
                    const p=originalFence.call(this,id,xy);
                    const error=Math.hypot(p[0]-x,p[1]-y);
                    if(error>0.01){
                        const actor=rt.targets.find(target=>target.drawableID===id);
                        const key=`${actor.sprite.name} | ${actor.sprite.costumes[actor.currentCostume].name}`;
                        const entry=fenced.get(key)??{count:0,peak:0};
                        entry.count++;
                        if(error>entry.peak) Object.assign(entry,{peak:error,at:wanted,x,y,size:actor.size});
                        fenced.set(key,entry);
                    }
                    return p;
                };
                const draw=renderer.draw.bind(renderer);
                let next=0, capture=false;
                // Run every VM tick. Only rasterize requested snapshots and word onsets.
                renderer.draw=()=>{if(capture) draw();};
                for(let frame=0;frame<=6301;frame++){
                    wanted=frame/30;
                    const ms=wanted*1000;
                    const current=cues[next];
                    capture=times[pos]<=wanted || (current && ms>=current.on-17);
                    run();
                    if(current&&ms>=current.on-60){
                        const seen=actors.filter(o=>o.visible&&o.effects.ghost<10&&o.size>1.5)
                            .map(o=>o.sprite.costumes[o.currentCostume].name.split(' / ')[0].toLowerCase());
                        if(current.names.every(n=>seen.includes(n))){
                            const delta=ms-current.on;
                            deltas.push(delta);
                            if(Math.abs(delta)>18) failures.push({text:current.text,ms,delta});
                            next++;
                        } else if(ms>current.on+35){
                            failures.push({missing:current.text,at:current.on,seen});
                            next++;
                        }
                    }
                    while(times[pos]<=wanted) await snap(times[pos++]);
                }
                renderer.draw=draw;
                renderer.getFencedPositionOfDrawable=originalFence;
                vocalReport={expected:cues.length,seen:deltas.length,failures,
                    fencedMoves:[...fenced.values()].reduce((total,e)=>total+e.count,0),
                    fenced:Object.fromEntries(fenced),
                    firstFrameErrorMS:[Math.min(...deltas),Math.max(...deltas)].map(x=>+x.toFixed(2))};
            } else {
                for(const time of times){
                    wanted=time;
                    for(let i=0;i<ticks;i++) run();
                    await snap(time);
                }
            }
            if(checkClock) {
                // Exercise a mid-song restart and every second without rendering extra frames.
                const draw=renderer.draw;
                renderer.draw=()=>{};
                const check=seconds=>{
                    wanted=seconds;
                    step();
                    const clones=rt.targets.filter(o=>!o.isOriginal&&o.sprite.name==='18 / 播放时间');
                    const text=clones.filter(o=>o.visible).sort((a,b)=>a.x-b.x).map(o=>{
                        const name=o.sprite.costumes[o.currentCostume].name;
                        return name==='底板与冒号'?':':name.slice(-1);
                    }).join('');
                    const expected=seconds>210.02?'':[Math.floor(seconds/60),Math.floor(seconds%60)]
                        .map(x=>String(x).padStart(2,'0')).join(':');
                    if(clones.length!==expected.length||text!==expected)
                        throw new Error(`Clock at ${seconds}s: got ${clones.length} clones, "${text}", expected "${expected}"`);
                };
                const restart=()=>{
                    wanted=0;
                    rt.updateCurrentMSecs();
                    vm.greenFlag();
                    step();
                    check(0);
                };
                restart();
                check(119.99);
                restart();
                for(let sec=1;sec<=210;sec++) check(sec);
                check(210.05);
                renderer.draw=draw;
            }
        }
        const stats=values=>{
            if(!values.length) return null;
            values.sort((a,b)=>a-b);
            const rnd=n=>Math.round(n*100)/100;
            return {min:rnd(values[0]),median:rnd(values[Math.floor(values.length/2)]),p95:rnd(values[Math.floor(values.length*.95)]),max:rnd(values.at(-1))};
        };
        const result={events:[...events],vocalReport,steps:elapsed.length,timer:t(),fps:live?Number((gaps.length*1000/gaps.reduce((a,b)=>a+b,0)).toFixed(2)):null,
            activeThreads:rt.threads.length,nonSilent:live?nonSilent:null,audioMinusTimerMS:stats(drift),
            stepMS:stats(elapsed),gapMS:live?stats(gaps):null,glLost:gl.isContextLost()};
        vm.stopAll();
        return result;
    },{live,times,ticks,warmup,vocalRows,checkClock:values.clock});
    if(result.vocalReport&&(result.vocalReport.failures.length||result.vocalReport.seen!==result.vocalReport.expected))
        issues.push('Missing or mistimed sung words');
    if(result.glLost) issues.push('WebGL context lost');
    if(loaded.sounds.length&&!result.events.some(e=>e.play!==undefined)) issues.push('No sound started');
    if(live>2&&loaded.sounds.length&&!result.nonSilent) issues.push('Silent Web Audio output');
    if(frames.length!==times.length) issues.push('Missing snapshots');
    console.log('Playback',JSON.stringify(result));
    const report={mode,loaded,result,issues,frames:frames.sort((a,b)=>a.wanted-b.wanted)};
    await writeFile(path.join(out,'report.json'),JSON.stringify(report,null,2));
    if(values.sheet){
        const sheetPage=await browser.newPage();
        const count=cols*rows;
        for(let offset=0;offset<frames.length;offset+=count){
            const shots=await Promise.all(frames.slice(offset,offset+count).map(async frame=>({
                label:`${frame.timer.toFixed(3)}s`,
                data:`data:image/png;base64,${await readFile(path.join(out,frame.file),'base64')}`
            })));
            const png=await sheetPage.evaluate(async ({shots,cols,tile})=>{
                const canvas=document.createElement('canvas');
                const h=Math.round(tile*3/4);
                canvas.width=cols*(tile+2)+2;
                canvas.height=Math.ceil(shots.length/cols)*(h+20)+2;
                const ctx=canvas.getContext('2d');
                ctx.fillStyle='#25272b';
                ctx.fillRect(0,0,canvas.width,canvas.height);
                ctx.fillStyle='#fff';
                ctx.font='12px monospace';
                ctx.imageSmoothingQuality='high';
                for(const [i,shot] of shots.entries()){
                    const img=new Image();
                    img.src=shot.data;
                    await img.decode();
                    const x=(i%cols)*(tile+2)+2;
                    const y=Math.floor(i/cols)*(h+20)+2;
                    ctx.drawImage(img,x,y,tile,h);
                    ctx.fillText(shot.label,x+4,y+h+14);
                }
                return canvas.toDataURL();
            },{shots,cols,tile});
            const name=`sheet-${String(offset/count+1).padStart(3,'0')}.png`;
            await writeFile(path.join(out,name),Buffer.from(png.split(',')[1],'base64'));
        }
        console.log('Sheets',Math.ceil(frames.length/count));
    }
    if(issues.length){console.error(issues);process.exitCode=1;}
} finally {
    await browser.close();
}
