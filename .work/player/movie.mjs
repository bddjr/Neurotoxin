// node .work/player/movie.mjs [--start 0 --end 210 --out .work/review/full.mp4]
// node .work/player/movie.mjs --height 1080 --out Neurotoxin-1080p30.mp4
// node .work/player/movie.mjs --height 1080 --nvenc --out Neurotoxin-1080p30-NVENC.mp4
import {parseArgs} from 'node:util';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {readFile,mkdir,rename,rm} from 'node:fs/promises';
import {createServer} from 'node:http';
import path from 'node:path';
import {chromium} from 'playwright-core';
import {build} from 'esbuild';

const root=path.resolve(import.meta.dirname,'../..');
const {values}=parseArgs({options:{start:{type:'string'},end:{type:'string'},out:{type:'string'},height:{type:'string'},nvenc:{type:'boolean'}}});
const start=Number(values.start??0), end=Number(values.end??210);
const fps=30, height=Number(values.height??360), width=height*4/3, bytes=width*height*4;
if(!Number.isInteger(height)||height%6||height<6||height>2160) throw new Error('Expected an even 4:3 frame size');
const batch=Math.max(1,Math.min(8,Math.floor(16*1024*1024/bytes)));
const count=Math.round((end-start)*fps);
const out=path.resolve(root,values.out??'.work/review/full.mp4');
if(!(start>=0&&end<=210&&count>0)) throw new Error('Expected 0 <= start < end <= 210 (at least one frame)');
if(path.relative(root,out).startsWith('..')||path.isAbsolute(path.relative(root,out))||
    !/\.mp4$/i.test(out)||path.basename(out).includes('_P1_')) throw new Error('Expected an output .mp4 within the project');
await mkdir(path.dirname(out),{recursive:true});
const outputs=values.nvenc
    ? [{file:out,format:'yuv444p'},{file:out.replace(/\.mp4$/i,'-compat.mp4'),format:'yuv420p'}]
    : [{file:out,format:'yuv420p'}];
for(const item of outputs) item.tmp=`${item.file}.${process.pid}.part.mp4`;
const begin=performance.now();
const project=await readFile(path.join(root,'Neurotoxin.sb3'));
const modules=['scratch-storage','scratch-svg-renderer','scratch-render','scratch-vm'];
const audio=(await build({absWorkingDir:import.meta.dirname,entryPoints:['scratch-audio'],
    globalName:'AudioEngine',bundle:true,platform:'browser',write:false})).outputFiles[0].contents;
const html='<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">'
    +`<style>html,body{margin:0;overflow:hidden}canvas{display:block;width:${width}px;height:${height}px}</style>`
    +`<canvas width="${width}" height="${height}"></canvas><script src="/audio.js"></script>`
    +modules.map(m=>`<script src="/${m}/${m}.js"></script>`).join('');

// A loopback pipe keeps raw RGBA binary and bounds the browser's queue.
let child, sent=0, renderStart, writeError, writing=false;
const server=createServer(async(req,res)=>{
    try {
        const reply=(type,data)=>{res.writeHead(200,{'Content-Type':type});res.end(data);};
        if(req.url==='/frames'&&req.method==='POST'&&child&&req.headers.origin===origin){
            const n=Number(req.headers['content-length'])/bytes;
            if(!Number.isInteger(n)||n<1||n>batch||sent+n>count) throw new Error('Unexpected frame batch size');
            if(writing||Number(req.headers['x-first-frame'])!==sent) throw new Error('Out-of-order batch');
            writing=true;
            for await(const data of req){
                if(writeError) throw writeError;
                if(!child.stdin.write(data)) await once(child.stdin,'drain');
            }
            sent+=n;
            writing=false;
            if(sent===count||sent%240===0) {
                const sec=(performance.now()-renderStart)/1000;
                console.log(`${sent}/${count} frames (${(start+sent/fps).toFixed(2)}s), ${(sent/sec).toFixed(1)} fps`);
            }
            return reply('text/plain','ok');
        }
        if(req.url==='/') return reply('text/html',html);
        if(req.url==='/movie.sb3') return reply('application/octet-stream',project);
        if(req.url==='/audio.js') return reply('text/javascript',audio);
        const [m,...parts]=req.url.slice(1).split('/');
        if(modules.includes(m)&&parts.every(s=>/^[\w.-]+$/.test(s)&&s!=='..')){
            return reply('text/javascript',await readFile(path.join(import.meta.dirname,'node_modules/@scratch',m,'dist/web',...parts)));
        }
        res.writeHead(404).end();
    } catch(e) {
        console.error(e);
        res.writeHead(500).end();
    }
});
server.listen(0,'127.0.0.1');
await once(server,'listening');
const origin=`http://127.0.0.1:${server.address().port}`;
let browser;
try {
    browser=await chromium.launch({headless:true,channel:'chrome',args:[
        '--autoplay-policy=no-user-gesture-required',
        ...(values.nvenc?['--enable-gpu','--use-angle=d3d11','--force-high-performance-gpu']:['--enable-unsafe-swiftshader']),
        '--js-flags=--expose-gc',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding'
    ]});
    const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
    const errors=[];
    page.on('pageerror',e=>{errors.push(e.message);console.error(e.stack);});
    page.on('console',m=>{if(m.type()==='error') console.error(m.text().slice(0,300));});
    await page.goto(origin);
    const loaded=await page.evaluate(async({width,height,hd})=>{
        const canvas=document.querySelector('canvas');
        const vm=new VirtualMachine(), renderer=new ScratchRender(canvas);
        const audio=new AudioEngine();
        vm.attachRenderer(renderer);
        vm.attachStorage(new ScratchStorage.ScratchStorage());
        vm.attachAudioEngine(audio);
        vm.attachV2BitmapAdapter(new ScratchSVGRenderer.BitmapAdapter());
        vm.setCompatibilityMode(true);
        renderer.resize(width,height);
        await audio.audioContext.resume();
        await vm.loadProject(await (await fetch('/movie.sb3')).arrayBuffer());
        const rt=vm.runtime;
        const skins=Object.values(renderer._allSkins).filter(s=>s?._svgImage);
        const deadline=performance.now()+15000;
        while(skins.some(s=>!s._svgImageLoaded)) {
            if(performance.now()>deadline) throw new Error('Incomplete SVG load');
            await new Promise(resolve=>setTimeout(resolve,15));
        }
        for(const {sprite} of rt.targets) {
            if([...sprite.costumes,...sprite.sounds].some(c=>c.broken||!c.asset))
                throw new Error(`Broken media in ${sprite.name}`);
        }
        const gl=renderer.gl;
        const debug=gl.getExtension('WEBGL_debug_renderer_info');
        const gpu=gl.getParameter(debug?.UNMASKED_RENDERER_WEBGL??gl.RENDERER);
        if(hd) {
            // Rasterize the 4x SVG level at 6x for 2x2 samples at a 3x stage zoom.
            // The Scratch stage and output buffer stay at the requested resolution.
            const maxTexture=gl.getParameter(gl.MAX_TEXTURE_SIZE);
            for(const skin of skins) {
                const limit=Math.floor(maxTexture/Math.max(...skin.size));
                const create=skin.createMIP.bind(skin);
                skin.resetMIPs();
                skin.createMIP=scale=>create(Math.min(limit,scale*1.5));
            }
        }
        renderer.resize(width,height);
        const rect=canvas.getBoundingClientRect();
        if(rect.x||rect.y||rect.width!==width||rect.height!==height||devicePixelRatio!==1||
            gl.canvas!==canvas||canvas.width!==width||canvas.height!==height)
            throw new Error('Unexpected stage layout or backing store');
        Object.assign(window,{vm,rt,renderer,skins});
        return {targets:rt.targets.length,svgs:skins.length,gpu,css:[rect.width,rect.height],
            canvas:[canvas.width,canvas.height],buffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],dpr:devicePixelRatio};
    },{width,height,hd:values.nvenc&&height===1080});
    const encoder=values.nvenc?'h264_nvenc':'libx264';
    console.log({out,start,end,width,height,fps,count,encoder,...loaded});
    const encode=({format,tmp})=>[
        '-map','0:v:0','-map','1:a:0','-map_metadata','-1',
        '-vf',`vflip,scale=iw:ih:out_color_matrix=bt709:out_range=tv,format=${format},setsar=1`,
        '-c:v',encoder,'-pix_fmt',format,
        ...(values.nvenc?[
            '-gpu','0','-preset','p7','-tune','hq','-profile:v',format==='yuv444p'?'high444p':'high',
            '-rc','vbr','-cq','10','-b:v','0','-multipass','fullres','-rc-lookahead','24','-bf','3','-g','120'
        ]:['-preset','fast','-crf','15']),
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-c:a','aac','-b:a','256k','-movflags','+faststart',tmp
    ];
    child=spawn('ffmpeg',[
        '-nostdin','-hide_banner','-loglevel','error','-y',
        '-f','rawvideo','-pixel_format','rgba','-video_size',`${width}x${height}`,'-framerate',`${fps}`,'-i','pipe:0',
        '-ss',`${start}`,'-t',`${count/fps}`,'-i',path.join(root,'neurotoxin_audio.mp3'),
        ...outputs.flatMap(encode)
    ],{stdio:['pipe','ignore','inherit'],windowsHide:true});
    child.stdin.on('error',e=>{writeError=e;});
    const done=once(child,'close').catch(e=>{writeError=e;return [1];});
    renderStart=performance.now();
    const result=await page.evaluate(async({start,count,fps,width,height,bytes,batch})=>{
        const gl=renderer.gl;
        const checkStage=()=>{
            if(gl.drawingBufferWidth!==width||gl.drawingBufferHeight!==height||
                gl.canvas.width!==width||gl.canvas.height!==height) throw new Error('Unexpected canvas dimensions');
        };
        const stage=rt.getTargetForStage();
        const time=Object.values(stage.variables).find(v=>v.name==='t_ms');
        const rgba=new Uint8Array(batch*bytes);
        // A single 4x SVG can cache ~32 MiB. Keep its source, but free unused raster data.
        const releaseInactive=()=>{
            const visible=new Set(renderer._visibleDrawList.map(id=>renderer._allDrawables[id].skin));
            for(const skin of skins){
                if(!skin._scaledMIPs.length||visible.has(skin)) continue;
                skin.resetMIPs();
                skin._canvas.width=skin._canvas.height=0;
                skin._silhouette=new skin._silhouette.constructor();
            }
        };
        // Blob storage lives outside the JS heap. Retire each response and
        // collect old Blob handles periodically, even when the heap stays small.
        const send=async(data,first)=>{
            const post=body=>fetch('/frames',{method:'POST',headers:{'X-First-Frame':String(first)},body});
            let response;
            try {
                response=await post(new Blob([data]));
            } catch {
                window.gc();
                response=await post(data);
            }
            if(!response.ok||await response.text()!=='ok') throw new Error('Frame pipe failed');
        };
        let ms=0, pending=null, lag=0;
        rt.currentStepTime=1000/fps;
        rt.updateCurrentMSecs=()=>{rt.currentMSecs=ms;};
        rt.updateCurrentMSecs();
        vm.greenFlag();
        rt._step(); // Let green-flag scripts and clones initialize at time zero.
        for(let n=0;n<count;n++){
            ms=start*1000+n*1000/fps;
            rt._step();
            checkStage();
            if(time&&Math.abs(time.value-ms)>1) lag++;
            if(gl.isContextLost()) throw new Error('Lost WebGL context');
            const i=n%batch;
            gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,rgba.subarray(i*bytes,(i+1)*bytes));
            if(height>360&&(n+1)%fps===0) releaseInactive();
            if(i===batch-1||n===count-1){
                if(pending) await pending;
                if((n+1)%fps===0) window.gc();
                pending=send(rgba.slice(0,(i+1)*bytes),n-i);
            }
        }
        await pending;
        vm.stopAll();
        return {lateTicks:lag};
    },{start,count,fps,width,height,bytes,batch});
    child.stdin.end();
    const [exit]=await done;
    if(writeError) throw writeError;
    if(exit!==0||sent!==count||errors.length) throw new Error(`Encoder exit ${exit}; sent ${sent}; ${errors.join(', ')}`);
    for(const {tmp,file} of outputs) await rename(tmp,file);
    console.log(`Saved ${outputs.map(o=>o.file).join(', ')} in ${((performance.now()-begin)/1000).toFixed(2)}s`,result);
} finally {
    if(child&&child.exitCode===null) child.kill();
    await browser?.close();
    server.closeAllConnections();
    server.close();
    for(const {tmp} of outputs) await rm(tmp,{force:true});
}
