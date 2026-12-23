import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import JSZip from 'jszip';

// Small test project exercising timer-driven movement, sound, and layered SVGs.
export async function sample() {
    const zip = new JSZip();
    function asset(name, dataFormat, data) {
        const assetId = createHash('md5').update(data).digest('hex');
        const md5ext = `${assetId}.${dataFormat}`;
        zip.file(md5ext, data);
        return {name, dataFormat, assetId, md5ext};
    }
    const costume = (name, body) => ({
        ...asset(name,'svg',`<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">${body}</svg>`),
        bitmapResolution:1, rotationCenterX:240, rotationCenterY:180
    });
    const music = asset('test','mp3',await readFile(new URL('../../neurotoxin_audio.mp3',import.meta.url)));
    function block(opcode, parent, next, inputs={}, fields={}, shadow=false) {
        return {opcode, parent, next, inputs, fields, shadow, topLevel: !parent,
            ...(!parent && {x:0,y:0})};
    }
    const common = {variables:{},lists:{},broadcasts:{},comments:{},volume:100,currentCostume:0};
    const stage = {...common,isStage:true,name:'Stage',layerOrder:0,tempo:60,videoState:'off',
        videoTransparency:50, textToSpeechLanguage:null,
        costumes:[costume('stage','<rect width="480" height="360" fill="#192a39"/><path d="M35 180H445" stroke="#fff"/>')],
        sounds:[{...music,rate:44100,sampleCount:8600000,format:''}],
        blocks:{
            flag: block('event_whenflagclicked',null,'reset'),
            reset:block('sensing_resettimer','flag','play'),
            play:block('sound_play','reset',null,{SOUND_MENU:[1,'menu']}),
            menu:block('sound_sounds_menu','play',null,{},{SOUND_MENU:['test',null]},true)
        }};
    const sprite = {...common,isStage:false,name:'marker',layerOrder:1,visible:true,x:0,y:0,
        size:100,direction:90,draggable:false,rotationStyle:'all around',sounds:[],
        costumes:[costume('marker','<circle cx="240" cy="180" r="20" fill="#f65793"/>')],
        blocks:{
            start:block('event_whenflagclicked',null,'run'),
            run:block('control_forever','start',null,{SUBSTACK:[2,'move']}),
            move:block('motion_setx','run',null,{X:[3,'radius',[4,'0']]}),
            radius:block('operator_multiply','move',null,{NUM1:[1,[4,'180']],NUM2:[3,'sin',[4,'0']]}),
            sin:block('operator_mathop','radius',null,{NUM:[3,'angle',[4,'0']]},{OPERATOR:['sin',null]}),
            angle:block('operator_multiply','sin',null,{NUM1:[1,[4,'180']],NUM2:[3,'timer',[4,'0']]}),
            timer:block('sensing_timer','angle',null)
        }};
    zip.file('project.json',JSON.stringify({targets:[stage,sprite],monitors:[],extensions:[],
        meta:{semver:'3.0.0',vm:'16.1.0',agent:'local smoke test'}}));
    return zip.generateAsync({type:'nodebuffer'});
}
