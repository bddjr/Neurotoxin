"""Assemble a stock Scratch 3 project, including readable, editable block stacks."""
import hashlib
import json
from zipfile import ZipFile, ZIP_DEFLATED
from score import *


assets = {}
targets = []
tick = '逐帧放映'
audio = 'Neurotoxin / Evil Neuro'


def media(name, data, kind):
    md = hashlib.md5(data).hexdigest()
    key = md+'.'+kind
    assets[key] = data
    result = dict(name=name, assetId=md, md5ext=key, dataFormat=kind)
    if kind == 'svg':
        result.update(bitmapResolution=1,rotationCenterX=240,rotationCenterY=180)
    else:
        result.update(rate=48000,sampleCount=10080061,format='')
    return result


def costume(art):
    return media(art.name,svg(art.xml).encode(),'svg')


class Blocks:
    def __init__(self, name, costumes, stage=False):
        self.tag = 'P'+str(len(targets))+'_'
        self.vars = {} if stage else master.vars.copy()
        self.blocks = {}
        self.target = dict(isStage=stage,name=name,variables={},lists={},broadcasts={},blocks=self.blocks,
                           comments={},currentCostume=0,costumes=costumes,sounds=[],volume=100,layerOrder=len(targets))
        if stage:
            self.target.update(tempo=174,videoTransparency=50,videoState='off',textToSpeechLanguage=None)
        else:
            self.target.update(visible=False,x=0,y=0,size=100,direction=90,draggable=False,rotationStyle='all around')
        targets.append(self.target)

    def var(self, name, data=0):
        uid = self.tag+'v'+str(len(self.vars))
        self.vars[name] = [name,uid]
        self.target['lists' if isinstance(data,list) else 'variables'][uid] = [name,data]

    def note(self, message, x, y, w=345, h=125):
        self.target['comments'][self.tag+'note'] = dict(blockId=None,x=x,y=y,width=w,height=h,minimized=False,text=message)

    def stack(self, blocks, parent=None, xy=(35,35)):
        first = None
        for b in blocks:
            uid = self.block(b,parent)
            if first:
                self.blocks[parent]['next'] = uid
            elif not parent:
                self.blocks[uid].update(x=xy[0],y=xy[1],topLevel=True)
            if not first:
                first = uid
            parent = uid
        return first

    def block(self, node, parent):
        code, args, fields, mut, shadow = node
        uid = self.tag+'b'+str(len(self.blocks))
        obj = dict(opcode=code,next=None,parent=parent,inputs={},fields={},shadow=shadow,topLevel=False)
        self.blocks[uid] = obj
        if mut:
            obj['mutation'] = mut
        for key,v in fields.items():
            obj['fields'][key] = self.vars[v] if key in ('VARIABLE','LIST') else v if isinstance(v,list) else [v,None]
        for key,v in args.items():
            if key.startswith('SUBSTACK'):
                item = [2,self.stack(v,uid)]
            elif key=='BROADCAST_INPUT':
                item = [1,[11,tick,'tick']]
            elif key=='COLOR':
                item = [1,[9,v]]
            elif isinstance(v,(float,int)):
                item = [1,[4,str(v)]]
            elif isinstance(v,str):
                item = [3,[12,*self.vars[v]],[4,'0']]
            else:
                child = self.block(v,uid)
                if v[-1]:
                    item = [1,child]
                elif key=='CONDITION' or code in ('operator_and','operator_or','operator_not'):
                    item = [2,child]
                elif key=='COSTUME':
                    menu = self.block(op('looks_costume',{},dict(COSTUME=self.target['costumes'][0]['name']),shadow=True),uid)
                    item = [3,child,menu]
                else:
                    item = [3,child,[4,'0']]
            obj['inputs'][key] = item
        return uid

    def procedure(self, caption, body):
        mut = dict(tagName='mutation',children=[],proccode=caption,argumentids='[]',warp='true')
        proto = op('procedures_prototype',{}, {},dict(mut,argumentnames='[]',argumentdefaults='[]'),True)
        self.stack([op('event_whenbroadcastreceived',{},dict(BROADCAST_OPTION=[tick,'tick'])),
                    op('procedures_call',{}, {},mut)])
        self.stack([op('procedures_definition',dict(custom_block=proto)),*body],xy=(35,205))


def op(code, args=None, fields=None, mut=None, shadow=False):
    return code,args or {},fields or {},mut,shadow


def calc(oper, a, b):
    name = {'+':'add','-':'subtract','*':'multiply','/':'divide','%':'mod','=':'equals','<':'lt','>':'gt','&':'and'}[oper]
    key = 'OPERAND' if oper in '<>=&' else 'NUM'
    return op('operator_'+name,{key+'1':a,key+'2':b})


def plus(a,b): return calc('+',a,b)
def sub(a,b): return calc('-',a,b)
def mul(a,b): return calc('*',a,b)
def div(a,b): return calc('/',a,b)
def math(f,n): return op('operator_mathop',dict(NUM=n),dict(OPERATOR=f))
def put(x,v): return op('data_setvariableto',dict(VALUE=v),dict(VARIABLE=x))
def change(x,v): return op('data_changevariableby',dict(VALUE=v),dict(VARIABLE=x))
def at(name,i): return op('data_itemoflist',dict(INDEX=i),dict(LIST=name))
def goto(x,y): return op('motion_gotoxy',dict(X=x,Y=y))
def test(c,yes,no=None):
    args = dict(CONDITION=c,SUBSTACK=yes)
    if no:
        args['SUBSTACK2'] = no
    return op('control_if_else' if no else 'control_if',args)


def stage():
    global master
    import subprocess
    import numpy as np
    pcm = np.frombuffer(subprocess.check_output([
        'ffmpeg','-v','error','-i',str(ROOT/'neurotoxin_audio.mp3'),'-ac','1',
        '-ar','12000','-f','f32le','pipe:1']),np.float32)
    frame = pcm[:210*12000].reshape(-1,400)
    bands = np.abs(np.fft.rfft(frame*np.hanning(400),axis=-1))
    bass = np.linalg.norm(bands[:,1:6],axis=1)
    transients = np.maximum(0,np.diff(np.log1p(bands),axis=0,prepend=0)).sum(axis=1)
    dynam = .65*bass/np.percentile(bass,94)+.35*transients/np.percentile(transients,94)
    amp = np.clip(np.rint(dynam*100),0,120).astype(int).tolist()
    master = Blocks('Stage',[costume(Art('夜幕',rect(-240,-180,480,360,'#000000')))],True)
    master.target['broadcasts'] = {'tick':tick}
    master.target['sounds'] = [media(audio,(ROOT/'neurotoxin_audio.mp3').read_bytes(),'mp3')]
    master.var('t_ms')
    master.var('拍内')
    master.var('脉冲')
    master.var('低频与瞬态',amp+[0]*20)
    attack = np.clip(transients/np.percentile(transients,98)*100,0,120).astype(int).tolist()
    master.var('瞬态强度',attack+[0]*20)
    master.var('音频强度')
    master.var('脉冲门控')
    master.var('瞬态峰值')
    energy = at('低频与瞬态',plus(1,math('floor',mul('t_ms',.03))))
    transient = at('瞬态强度',plus(1,math('floor',mul('t_ms',.03))))
    gate_curve = mul(mul(div(sub('音频强度',28),36),div(sub('音频强度',28),36)),
                     sub(3,mul(2,div(sub('音频强度',28),36))))
    master.note('NEUROTOXIN   /   174 BPM\n画面由 bddjr 使用 GPT 6.3 Astra 制作\n'
                '使用 Python 脚本生成 SB3 文件，在原版 Scratch 中运行\n'
                '未使用 ScratchScript，未主动投喂任何 Skills\n\n'
                '音乐 Camellia   演唱 Evil Neuro\n词 Camellia & QueenPb   中译 Zynote_\n'
                '音频版权归原作者所有\n\n脉冲随低频能量与瞬态强度变化，低谷自动收住。',590,40,430,235)
    loop = [put('t_ms',mul(op('sensing_timer'),1000)),
            test(calc('>','t_ms',210020),[put('t_ms',210021)]),
            put('音频强度',energy),
            put('瞬态峰值',transient),
            put('拍内',sub(1,calc('%',mul(sub('t_ms',2380.69),.0029),1))),
            test(calc('<','音频强度',28),[put('脉冲门控',0)],
                 [test(calc('>','音频强度',64),[put('脉冲门控',1)],[put('脉冲门控',gate_curve)])]),
            put('脉冲',mul('脉冲门控',plus(.08,plus(mul(.23,mul(mul('拍内','拍内'),'拍内')),
                                                   mul(.2,div('瞬态峰值',100)))))),
            op('event_broadcast',{'BROADCAST_INPUT':tick})]
    master.stack([op('event_whenflagclicked'),op('sensing_resettimer'),put('t_ms',0),
                  op('sound_play',dict(SOUND_MENU=op('sound_sounds_menu',{},dict(SOUND_MENU=audio),shadow=True))),
                  op('control_repeat_until',dict(CONDITION=calc('>','t_ms',210020),SUBSTACK=loop))])


def actor(track, items):
    pics,data = encode(items)
    costumes = []
    used = set()
    for pic in pics:
        desc = costume(pic)
        if desc['name'] in used:
            desc['name'] += ' / '+str(len(costumes)+1)
        used.add(desc['name'])
        costumes.append(desc)
    b = Blocks(layers[track],costumes)
    for clip in items:
        if clip.start<=4.4<clip.end:
            x,y,s,d,gh = clip.pose(4.4)
            b.target.update(currentCostume=pics.index(clip.pic),x=round(x),y=round(y),direction=(d+179)%360-179,
                            size=round(s,2),visible=gh<40)
    names = ['横坐标','纵坐标','缩放','方向','虚像']
    for name,arr in zip(['时刻','造型',*names,*[n+'弧' for n in names],'拍幅','索引'],data):
        b.var(name,arr)
    idx,j,u,k = '帧','后帧','进度','弯曲系数'
    for name in (idx,j,u,k):
        b.var(name)
    def curve(n):
        # Quadratic control delta relative to the straight chord.
        return plus(plus(at(n,idx),mul(u,sub(at(n,j),at(n,idx)))),mul(k,at(n+'弧',idx)))
    # u*(1-u) peaks at 1/4. A centered costume can only hit the
    # movement fence when the requested center leaves the stage.
    def close_to_edge(i):
        if not data[1][i]:
            return 0
        return int(any(max(abs(v) for v in data[axis][i:i+2])+.25*abs(data[axis+5][i])
                       > limit-.01 for axis,limit in [(2,240),(3,180)]))
    edges = [close_to_edge(i) for i in range(len(data[0]))]
    prepare = []
    if any(edges):
        b.var('边缘定位',edges)
        # This procedure runs without redraw. Only the final size is painted.
        prepare.append(test(calc('=',at('边缘定位',idx),1),[op('looks_setsizeto',dict(SIZE=150))]))
    draw = [put(j,plus(idx,1)), put(u,div(sub('t_ms',at('时刻',idx)), sub(at('时刻',j),at('时刻',idx)))),
            put(k,mul(u,sub(1,u))),
            test(calc('>',math('abs',sub(op('looks_costumenumbername',{},dict(NUMBER_NAME='number')),at('造型',idx))),0),
                 [op('looks_switchcostumeto',dict(COSTUME=at('造型',idx)))]),
            *prepare,
            op('motion_pointindirection',dict(DIRECTION=curve('方向'))),
            goto(curve('横坐标'),curve('纵坐标')),
            op('looks_setsizeto',dict(SIZE=mul(curve('缩放'),plus(1,mul('脉冲',at('拍幅',idx)))))),
            op('looks_seteffectto',dict(VALUE=curve('虚像')),dict(EFFECT='GHOST')),op('looks_show')]
    b.procedure('定位并绘制曲线帧',[
        put(idx,at('索引',plus(1,math('floor',div('t_ms',250))))),
        op('control_repeat_until',dict(CONDITION=calc('<','t_ms',at('时刻',plus(idx,1))),SUBSTACK=[change(idx,1)])),
        test(calc('>',at('造型',idx),0),draw,[op('looks_hide')])])
    b.note('局部时间 u = (当前时刻 - 起点) / 段长\n每条曲线 = 起点 + (终点 - 起点) × u + 弧 × u × (1 - u)\n拍幅控制重音缩放，造型 0 代表退场。',440,35,435,102)


def pen():
    b = Blocks('脉冲 / 示波器',[costume(Art('光点',circle(0,0,3,RED)))])
    for n in ('相位','圈','半径','角度','拍数','偏转'):
        b.var(n)
    time = div(sub('t_ms',137550),1000)
    osc = [put('拍数',mul(time,2.9)),put('偏转',mul(75,math('sin',mul('拍数',17)))),
           op('pen_penUp'),op('pen_setPenSizeTo',dict(SIZE=2)),
           op('pen_setPenColorToColor',dict(COLOR=RED))]
    # Polar spiral with a travelling wave. The melody tilts its axis over time.
    point = [put('圈',plus(mul('相位',12),mul('拍数',-48))),
             put('角度',plus('圈','偏转')),
             put('半径',plus(plus(6,mul('相位',1.45)),mul(14,math('sin',plus(mul('圈',3),mul('拍数',218)))))),
             goto(plus(mul(37,math('cos',mul('拍数',18))),mul('半径',math('cos','角度'))),
                  mul(mul('半径',math('sin','角度')),plus(.55,mul(.35,math('cos',mul('拍数',20)))))),
             test(calc('=','相位',0),[op('pen_penDown')]),
             test(calc('=','相位',60),[op('pen_setPenColorToColor',dict(COLOR=MINT))]),
             change('相位',1)]
    osc.extend([op('control_repeat',dict(TIMES=118,SUBSTACK=point)),op('pen_penUp')])
    # Clear the last trace even if playback skips across the entire cut.
    b.procedure('绘制变频螺旋',[
        test(calc('>','相位',0),[op('pen_clear'),put('相位',0)]),
        test(calc('&',calc('>','t_ms',138880),calc('<','t_ms',147930)),osc)])


def playback_clock():
    plate = rect(-27,-9,54,18,INK,op=.95)+rect(-27,-9,2,18,SCARLET)
    plate += circle(0,-2.7,1.25,SCARLET)+circle(0,2.7,1.25,SCARLET)
    digits = [costume(Art('数字 '+str(i),typepath(str(i),7,BONE,'mono',height=11,outline=BONE,sw=.4)))
              for i in range(10)]
    b = Blocks('18 / 播放时间',digits+[costume(Art('底板与冒号',plate))])
    b.target.update(rotationStyle="don't rotate",x=-206,y=166)
    b.var('位值')
    b.var('进位',10)
    b.var('已显示秒',-1)

    # Clones inherit the local divisor and position. Create the plate behind the four digits.
    start = [op('event_whenflagclicked'),op('looks_hide')]
    for x,divisor in [(-206,0),(-222,600),(-213,60),(-199,10),(-190,1)]:
        menu = op('control_create_clone_of_menu',fields=dict(CLONE_OPTION='_myself_'),shadow=True)
        start.extend([put('位值',divisor),goto(x,166),op('control_create_clone_of',dict(CLONE_OPTION=menu))])
    b.stack([*start,put('位值',0)],xy=(35,690))

    def select(name):
        menu = op('looks_costume',fields=dict(COSTUME=name),shadow=True)
        return op('looks_switchcostumeto',dict(COSTUME=menu))
    b.stack([op('control_start_as_clone'),
             test(calc('=','位值',0),[select('底板与冒号')],
                  [select('数字 0'),test(calc('=','位值',10),[put('进位',6)])]),
             op('looks_show')],xy=(455,690))

    seconds = math('floor',div('t_ms',1000))
    digit = calc('%',math('floor',div('已显示秒','位值')),'进位')
    b.procedure('按播放时间更新数字',[
        test(calc('>','t_ms',210020),[op('control_delete_this_clone')]),
        test(calc('&',calc('>','位值',0),calc('>',math('abs',sub(seconds,'已显示秒')),0)),[
            put('已显示秒',seconds),
            op('looks_switchcostumeto',dict(COSTUME=plus(1,digit)))])])


def render():
    check()
    stage()
    pen()
    for name,items in tracks.items():
        if items:
            actor(name,items)
    playback_clock()
    meta = dict(semver='3.0.0',vm='11.1.0',agent='Scratch 3.0')
    data = json.dumps(dict(targets=targets,monitors=[],extensions=['pen'],meta=meta),
                      ensure_ascii=False,separators=(',',':')).encode()
    print('project.json',len(data),'assets',len(assets),'layers',len(targets),'blocks',
          sum(len(t['blocks']) for t in targets),'costumes',sum(len(t['costumes']) for t in targets))
    assert len(data)<5_000_000
    with ZipFile(ROOT/'Neurotoxin.sb3','w',compression=ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('project.json',data)
        for filename,raw in assets.items():
            z.writestr(filename,raw)
