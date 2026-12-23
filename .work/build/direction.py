from art import *
import etchings

hand = art('手掌',etchings.hands(),316,316)
brain = art('脑回',etchings.brain(),317,280)
lungs = art('呼吸',etchings.lungs(),315,315)


def cue(i, j=0):
    return vocals[i][j][1]/1000


def release(i, j=-1):
    return vocals[i][j][2]/1000


def span(i):
    return cue(i),{23:74.31,33:99.07,45:139.6,62:194.9}.get(i,cue(min(i+1,62)))


def stock(a,b,c,texture=None,alpha=.42,side=1):
    if c!=INK:
        move('base',a,b,flat(c),(240,180,480))
    if texture:
        move('wall',a,b,screen(texture),(240-48*side,222,605,side*3,alpha),
             (240+48*side,135,612,-3*side,alpha))


def center(x,y,width,angle=0,opacity=1):
    return (x,y,width,angle,opacity)


def turn(layer,a,b,pic,x,y,w,spin=95,travel=(0,0),alpha=1,hit=0,angle=0,scale=1):
    dx,dy = travel
    move(layer,a,b,pic,(x-dx/2,y-dy/2,w,angle,alpha),
         (x+dx/2,y+dy/2,w*scale,angle+spin,alpha),hit=hit)


def floatin(layer,a,b,pic,x,y,w,tilt=-10,travel=(18,-14),spin=22,hit=.045,enter=0,fade=1):
    dx,dy = travel
    def fn(u,t):
        p = back(t/min(.48,(b-a)*.52))
        q = into(1-(b-a-t)/.19)
        return (x+dx*(u-.5)+sin(t*2.2)*5+enter*(1-p),y+dy*(u-.5)+cos(t*3.5)*4,
                w*(.15+.85*p+.04*sin(t*3)+.25*q),tilt+spin*(u-.5)+33*(1-p)+8*q,
                fade*sat(2*p)*(1-.76*q))
    add(layer,a,b,pic,fn,hit)


styles = {
    'w': ('bold',BONE,'heavy'), 'r':('bold',SCARLET,'heavy'), 't':('bold','#ff4748','heavy'),
    'k': ('plain',K,'heavy'), 'p':('plain',BONE,'heavy'),
    'c': ('cut',SCARLET,'heavy'), 'v':('cut',BONE,'heavy'),
    'i': ('bold',BONE,'italic'), 'j':('bold',SCARLET,'italic'), 'u':('bold',PINK,'italic'),
    'q': ('bold',BONE,'book'), 'a':('tag',BONE,'mono'), 'm':('bold',BONE,'mono'),
    'b': ('note',K,'heavy'), 's':('slug',K,'heavy'), 'n':('strip',BONE,'mono'),
    'o': ('line',BONE,'heavy'), 'l':('line',RED,'heavy'),
    'z': ('tag',BONE,'cn'), 'x': ('slug',K,'cn'), 'y': ('note',CHERRY,'cn'),
    'h': ('bold',BONE,'seal'),'d':('bold',K,'cn'), 'e':('strip',BONE,'cn')
}


def letters(text,look,ratio=1,segment=None):
    style,c,f = styles[look]
    if f in ('heavy','mono'):
        text = text.upper()
    return word(text,style,c,f,ratio,.035 if f in ('cn','seal') else .015 if f=='heavy' else 0,segment)


# Anticipate half of a 30 Hz frame on sung words and hard cuts.
FRAME_LEAD = .017


def say(layer,a,b,text,x,y,w,angle=0,look='w',motion='L',drift=None,hit=None,ratio=1):
    pic = letters(text,look,ratio) if isinstance(text,str) else text
    lead = min(.06, max(0, a))
    cut = motion == 'cut'
    a -= min(lead,FRAME_LEAD) if cut else lead
    b -= lead
    w *= .9
    dx,dy = drift or {'L':(16,-5),'R':(-18,5),'U':(5,17),'D':(-5,-18),'Z':(9,5),
                      'X':(-10,-4),'F':(5,32),'T':(3,5),'S':(10,2),'cut':(7,-6)}[motion]
    dur = b-a
    arrive = min(.20,dur*.24)
    leave = min(.16,dur*.21)
    mx,my,scale,spin = {'L':(-119,15,.86,-6),'R':(113,-10,.8,8),'U':(9,-101,.84,-15),
                        'D':(-2,105,.88,12),'Z':(0,3,.034,19),'X':(14,-5,1.53,-9),
                        'F':(-10,-93,.87,-6),'T':(15,0,.1,75),'S':(-66,0,1.04,0),'cut':(0,0,1,0)}[motion]
    def pose(u,t):
        k = 1-(back(t/arrive) if motion in ('X','D','Z','T') else out(t/arrive))
        q = into(1-(dur-t)/leave)
        twist = (u-.5)*(-2 if motion in ('R','D','X') else 2)
        return (x+dx*(u-.5)+k*mx+q*(mx*-.55 or -32),
                y+dy*(u-.5)+k*my+q*(99 if motion=='F' else -my*.47)+1.4*sin(u*TAU),
                w*(1+(scale-1)*k+.043*(u-.5)-q*.09), angle+k*spin+twist-q*6,
                (1 if cut else sat(t/(arrive*.29)))*(1-.95*q))
    add(layer,a,b,pic,pose,hit if hit is not None else (.017 if layer!='trans' else 0))


spoke = set()


def sing(i, first, text, x,y,w,angle,look,motion,drift=None, *, until=None):
    chunks = re.findall(r"-?[A-Za-z']+\??",text)
    row = vocals[i][first:first+len(chunks)]
    assert [s.lstrip('-').lower() for s in chunks] == [s.lower() for s,_,_ in row], (i, text, row)
    a = cue(i,first)-FRAME_LEAD
    b = min(until or span(i)[1],release(i)+.065)-FRAME_LEAD
    assert b >= row[-1][2]/1000-FRAME_LEAD-.001, (i,text,b,row)
    dx,dy = drift or {'L':(16,-5),'R':(-18,5),'U':(5,17),'D':(-5,-18),
                      'Z':(9,5),'X':(-10,-4),'F':(5,32),'T':(3,5)}[motion]
    mx,my,scale,spin = {'L':(-12,1,.95,-1),'R':(12,-1,.95,1),'D':(0,10,.94,1),
                        'U':(0,-10,.94,-1),'F':(0,-9,.95,-1),'Z':(0,0,.89,2),
                        'T':(0,0,.93,5),'X':(0,0,1.055,-2)}[motion]
    # Separate words share a moving baseline. Fade the previous word after
    # release without restarting the entire group when another word arrives.
    offset = 0
    end = min(b, row[-1][2]/1000-FRAME_LEAD+1.25)
    for n,(part,(_,on,off)) in enumerate(zip(chunks,row)):
        segment = (offset,offset+len(part)) if len(row)>1 else None
        offset += len(part)
        pic = letters(text,look,segment=segment)
        start = on/1000-FRAME_LEAD
        stop = off/1000-FRAME_LEAD
        def pose(u,t,start=start,stop=stop,end=end):
            now = start+t
            p = (now-a)/(b-a)
            k = 1-back((now-a)/.155)
            q = smooth((now-stop)/.105)
            opacity = (1-.05*q)*(1-smooth((now-max(stop,end-.13)) / max(.001,min(.13,end-stop))))
            return (x+dx*(p-.5)+mx*k,y+dy*(p-.5)+my*k+1.3*sin(p*TAU),
                    .9*w*(1+(scale-1)*k+.03*(p-.5)),angle+spin*k+(p-.5)*1.6,opacity)
        add(voice_layers[first+n],start,end,pic,pose,.017)
    return first+len(row)


def lyric(i,zh,*parts,ends=()):
    a,b = span(i)
    cursor = 0
    for n,(_,text,*spec) in enumerate(parts):
        cursor = sing(i,cursor,text,*spec,until=a+ends[n] if n<len(ends) else b)
    assert cursor==len(vocals[i]), (i,parts)
    translate(i,zh)
    spoke.add(i)


def translate(i,spec,until=None):
    a,b = span(i)
    x,y,w,angle,look,*rest = spec
    say('trans',a,until or min(b,release(i)+.19),lines[i][2],x,y,w,angle,look,*(rest or ['D' if angle<45 else 'U']),
        drift=(7,-6),hit=0)


def pinwheel(a,b,x,y,w,c=RED,spin=100,travel=(24,-16),alpha=.8):
    turn('halo',a,b,disc(c),x,y,w,0,travel,alpha,.043,scale=1.1)
    turn('orbit',a,b,ring(K if c in (RED,BONE,MINT) else RED),x,y,w*.95,spin,travel,.8,.017)


def lookat(a,b,x,y,w,angle=0,dx=24,dy=14,turns=1):
    def axis(u,t):
        zoom = .72+.28*out(t/.25)+.032*sin(t*4.7)
        return x+dx*(u-.5),y+dy*(u-.5),w*zoom,angle+6*sin(t*2.4),1
    def pupil(u,t):
        cx,cy,width,ang,alpha = axis(u,t)
        offset = sin(u*TAU*turns)*width*.118
        return cx+offset*cos(radians(ang)),cy+offset*sin(radians(ang)),width*(.305+.044*cos(t*5)),ang*1.6,alpha
    add('unit',a,b,eye,axis,.03)
    add('sub',a,b,iris,pupil,.077)
    return pupil(1,b-a)


def ringing(i,side):
    a,b = span(i)
    # Keep the ear through "ring"; switch to the eye on the first frame of "Vision".
    cut = b+GRAPHIC_LEAD-FRAME_LEAD
    right = side>0
    ink = RED if right else SCARLET
    stock(a,cut,INK,ink,.41,side)
    ear = art('耳廓 / '+('右' if right else '左'),g(etchings.ear(),sx=side,sy=1),216,314)
    def pose(u,t):
        pop = back(t/.34)
        size = 126*(.64+.36*pop+.037*sin(6*t)+.065*smooth((t-1.38)/.15))
        return (240+side*(131+10*(u-.5)+7*sin(3*t)),174-10*cos(3*t),
                size,side*(5-8*cos(2.6*t)-19*(1-pop)),1)
    add('unit',a,cut,ear,pose)

    # The wave fronts share the moving canal's pivot, not the costume centre.
    def source(t):
        x,y,w,ang,_ = pose(t/(cut-a),t)
        dx,dy = -44*side*w/216,20*w/216
        c,s = cos(radians(ang)),sin(radians(ang))
        return x+dx*c-dy*s,y+dx*s+dy*c,ang
    for j,(_,on,_) in enumerate(vocals[i]):
        start = on/1000+GRAPHIC_LEAD-FRAME_LEAD
        col = (ink,BONE,ink,BONE,MINT if right else RED)[j]
        echo = circle(0,0,166,None,col,3)+circle(0,0,156,None,col,1.3)
        def ripple(u,t,offset=start-a):
            x,y,_ = source(t+offset)
            return x,y,38+466*out(t/1.08),0,.91*(1-smooth(t/1.08))
        add(('halo','shade','orbit','arc')[j%4],start,min(cut,start+1.08),
            art('耳鸣 / 回声',echo,340),ripple)
        crest = path('M-118 -93A150 150 0 0 0 -118 93',None,K,14)
        crest += path('M-118 -93A150 150 0 0 0 -118 93',None,col,8)
        crest += path('M-107 -69A127 127 0 0 0 -107 69',None,col,3)
        def wave(u,t,offset=start-a):
            x,y,ang = source(t+offset)
            return x,y,40+236*(t/.62)**.8,ang,1-smooth((t-.19)/.43)
        add(('sub','detail','glint')[j%3],start,min(cut,start+.62),
            art('耳鸣 / 声波',g(crest,sx=side,sy=1),320),wave)
    lyric(i,(240-84*side,314,212,-6 if right else 0,'x'),
          (0,'Your ears',240-91*side,76,224,-8,'w','L' if right else 'R'),
          (.51,'begin to',240-77*side,138,161,-8,'i','D'),
          (.89,'ring',240-79*side,217,248,-8,'t' if right else 'c','Z' if right else 'T'))
    return cut


def injector(a,b,fn,press=.56,fall=True):
    def piston(u,t):
        x,y,w,ang,alpha = fn(u,t)
        r = w/470*(-61+122*smooth((u-press)/.24))
        return x+r*cos(radians(ang)),y+r*sin(radians(ang)),w,ang,alpha
    def fluid(u,t):
        x,y,w,ang,alpha = fn(u,t)
        f = sat((u-press)/(1-press))
        r = w*.49
        return (x+r*cos(radians(ang)),y+r*sin(radians(ang))+w*(.047+.58*into(f)),
                w*.125*out(f*2),-ang*.2,alpha*sat(f*10))
    add('unit',a,b,syringe,fn)
    add('sub',a,b,rod,piston)
    if fall:
        add('detail',a,b,drop,fluid)


def orbiting(a,b,x,y,rx,ry,count=5,pics=None,loops=1.4,size=29,angle=0):
    pics = pics or [capsule,spark,drop,plusmark]
    for j in range(count):
        def fn(u,t,j=j):
            phi = TAU*(j/count+u*loops)
            r,s = cos(phi)*rx,sin(phi)*ry
            ca,sa = cos(radians(angle)),sin(radians(angle))
            return (x+r*ca-s*sa,y+r*sa+s*ca,size*(1+.47*sin(phi))*min(1,.3+u*10),
                    phi*90/pi+40, .8+.2*sin(phi))
        add(f'f{j}',a,b,pics[j%len(pics)],fn,.06)


def splinter(a,b,x,y,r=255,items=shards,scale=1):
    for j in range(7):
        def fn(u,t,j=j):
            dx,dy = polar(r*(.7+.44*(j%3)/2),j*360/7+15)
            d = sat(u)**.72
            return (x+dx*d,y+dy*d+85*u*u,(15+35*(j%3))*scale*back(u*3),
                    j*87+(1 if j%2 else -1)*u*221,1-into(u))
        add(f'f{j}',a,b,items[j%len(items)],fn,.075)


def roll(a,b,layer,pic,x,y,w,dx,dy,angle=0,alpha=.8):
    add(layer,a,b,pic,lambda u,t:(x+dx*(u-.5),y+dy*(u-.5)+12*sin(3*t),w,angle+6*sin(2*t),alpha))


def shutter(t,col,rot=0):
    if t>7:
        t -= .065
    panel = art('快门',rect(-237,-85,474,170,col)+rect(-237,-100,474,5,col),474,200)
    add('wipe',t-.114,t+.116,panel,lambda u,d:(240+sin(radians(rot))*(u-.5)*780,
        180-cos(radians(rot))*(u-.5)*780,676,rot,1))


def bridge(layer, boundary, duration):
    """Continue a prop across a cut without retiming the shots on either side."""
    cut = boundary-GRAPHIC_LEAD
    before = next(c for c in tracks[layer] if abs(c.end-cut)<.0001)
    after = next(c for c in tracks[layer] if abs(c.start-cut)<.0001)
    assert before.pic.xml==after.pic.xml and duration<after.end-after.start
    old = before.fn(1,before.end-before.start)
    original = after.fn
    def joined(u,t):
        pose = original(u,t)
        return pose if t>=duration else tuple(mix(p,q,smooth(t/duration)) for p,q in zip(old,pose))
    after.fn = joined


def registration():
    return art('套色标',g(cross(BONE),sx=.11)+circle(0,0,17,None,BONE,1.3)
               +label('NTX  /  174',73,0,82,BONE),125,36)


def title(a,b,alt=0):
    # The second O is a rotating eye, on the same sloping baseline as NEUR.
    dur = b-a
    stock(a,b,RED if alt else INK,K if alt else WINE,.69)
    turn('halo',a,b,disc(K if alt else GARNET),330,176,302,10,(-92,39),1,.068,scale=1.18)
    turn('shade',a,b,speed(WINE if alt else CHERRY),334,174,478,-57,(-81,37),.95)
    turn('orbit',a,b,ring(RED if alt else BONE),358,114,237,83,(-24,16),.8)
    roll(a,b,'arc',ekg(BONE if alt else SCARLET),231,192,635,-174,105,-14)
    if alt:
        sung_title(23,('NEUR',165,116,271,-10,'v',1.12),('TOXIN',276,225,317,-10,'v',1.08))
        move('glint',a,b,iris,(358,82,91,-18),(361,77,102,36),out,.083)
    else:
        say('v0',a,b,'NEUR',165,116,271,-10,'c','L',(11,-5),.026,1.12)
        say('v1',a+min(.19,.08*dur),b,'TOXIN',276,225,317,-10,'c','R',(-12,6),.034,1.08)
        floatin('glint',a+.06,b,iris,359,78,106,5,(11,-5),34,.083)
    say('trans',a+.26,b,'神经毒剂',139,318,137,-10,'e','D',(7,-5))
    say('v4',a+.21,b,'EVIL NEURO',99,37,114,-10,'a' if alt else 'n','L',(6,-1))
    if dur>2:
        injector(a+.36,b,lambda u,t:(97+36*out(t/.4)+27*u,245-23*u,264+22*sin(u*pi),34-9*u,1),.38)
        orbiting(a+.35,b,337,192,130,147,4,[spark,capsule,plusmark],.71,24,26)
        for u in [1.4,2.78,4.16]:
            t = a+u
            if t+.25<b:
                move('echo',t,t+.28,letters('TOXIN','o'),(270,226,305,-10,.75),(236,245,421,-10,0),out)


def sung_title(i, *parts):
    assert vocals[i][-1][0]=='neurotoxin'
    start = cue(i,-1)-FRAME_LEAD
    end = release(i)+.045
    for n,(text,x,y,w,ang,look,ratio) in enumerate(parts):
        sign = 1 if n else -1
        def pose(u,t,x=x,y=y,w=w,ang=ang,sign=sign):
            k = 1-back(t/.18)
            return (x+sign*(k*12-11*u),y-4*u,w*(.90-.06*k+.035*u),ang+sign*2*k,1-into((u-.93)/.07))
        add(voice_layers[n+2],start,end,letters(text,look,ratio),pose,.03)


def warning(end):
    white = '#ffffff'
    triangle = path('M0 -26L29 24H-29Z',None,white,3.4)
    triangle += path('M-3 -9H3L2 7H-2Z',RED)+circle(0,14,2.8,RED)
    move('v0',0,end,art('三角警告',triangle,62,54),(240,63,58))
    heading = label('警告',-88,0,72,white,'cn',track=.04,height=34)
    heading += path('M-27 -17L-39 17',None,RED,3)
    heading += label('WARNING',55,0,138,white,'heavy',track=.02,height=32)
    move('v1',0,end,art('警告 / WARNING',heading,248,38),(240,127,248))
    for layer,text,y,em,col in [
        ('v2','本片含快速切换与闪烁画面',184,21,white),
        ('v3','画面可能引起不适，谨慎观看',215,21,white),
        ('v4','Rapid cuts and flashes may cause discomfort.',262,16,'#d5d5db'),
        ('v5','Viewer discretion is advised.',285,16,'#d5d5db'),
    ]:
        _,left,_,right,_ = lettering(text,'cn')
        glyphs = typepath(text,(right-left)*em,col,'cn')
        move(layer,0,end,art(text,glyphs,480,360),(240,y,480))


def opening():
    end = 2.381
    warning(end)
    split = 5.14
    # The graphics track normally starts 80 ms early. Keep the warning isolated.
    title(end+GRAPHIC_LEAD,split)
    cut = cue(0)-.235
    stock(split,cut,BONE,RED,.53,-1)
    roll(split,cut,'halo',waves(RED),241,175,621,-142,101,27,.55)
    turn('shade',split,cut,ring(K),338,246,241,-137,(-8,-9),.84,.03,scale=1.26)
    floatin('orbit',split,cut,iris,347,249,134,8,(-14,-9),55,.09)
    injector(split,cut,lambda u,t:(81+58*out(u*3),27+21*sin(pi*u),493-78*u,24-7*u,1),.31,False)
    for layer in ('unit','sub'):
        bridge(layer,split,.30)
    move('detail',split+.57,6.93,drop,(346,127,6,0),(346,238,47,4),into)
    move('detail',6.93,cut,drop,(346,238,47,4),(329,225,320,-27,0),out)
    say('v1',split+.06,cut,'神经毒剂',110,191,173,0,'d','L')
    say('v2',split+.13,cut,'NEUROTOXIN',109,248,168,0,'s','R')
    say('v3',split+.26,cut,'CAMELLIA',107,290,140,0,'a','U')
    shutter(split,K,-24)
    shutter(cut,RED,20)
    stock(cut,cue(0),BONE)
    move('unit',cut,cue(0),iris,(365,75,105),(334,131,270,22),out)


def verse():
    a,b = span(0)
    stock(a,b,RED,K,.54)
    turn('halo',a,b,ring(K,1),337,164,463,3,(-112,46),.85,.08)
    lookat(a,b,310,142,281,-21,-45,32,1.7)
    turn('arc',a,b,ring(BONE),328,147,233,170,(-95,15))
    move('detail',a+1.1,b,target,(90,57,108,-43,.1),(250,173,164,30),out)
    lyric(0,(331,311,202,-6,'z'),(0,'Captivated',153,72,247,-12,'w','L'),
          (1.06,"can't",88,165,115,-12,'i','X'),(1.5,'resist',160,251,259,-12,'v','Z'))
    a,b = span(1)
    stock(a,b,INK,RED,.84,-1)
    floatin('unit',a,b,brain,134,194,176,-14,(-64,57),25,.04,-137)
    for k,pic in enumerate((ring(RED),ring(RED,3),ring(MINT))):
        turn(['halo','shade','orbit'][k],a,b,pic,146,195,215+36*k,
             (-1)**k*137,(-72,59),1-k*.16,.02,scale=1.21)
    roll(a,b,'detail',ekg(BONE),225,210,607,115,-83,-13)
    move('glint',a+.43,b,drop,(172,220,32,50),(378,163,87,113),smooth,.05)
    lyric(1,(259,327,311,0,'h'),(0,'Every',282,52,105,-4,'i','U'),(.34,'thought',340,104,217,-4,'t','R'),
          (.87,'leads me',347,155,141,-4,'a','R'),(1.22,'back to',269,205,122,-4,'w','L'),
          (1.71,'you',393,252,110,-4,'s','Z'))
    a,b = span(2)
    stock(a,b,INK,RED,.87)
    turn('halo',a,b,ring(RED,2),330,199,320,-178,(-77,7),1,.06,scale=1.21)
    floatin('unit',a,b,mask,317,191,178,21,(-81,-42),-45,.03,150)
    orbiting(a,b,316,175,141,110,6,[iris,pin,spark,drop],.79,37,23)
    lyric(2,(111,284,175,8,'e'),(0,'Mesmerizing',181,66,286,10,'j','T'),
          (1.05,"you're a",111,130,139,9,'m','L'),(1.57,'mess',139,212,209,10,'r','X'))
    a,b = span(3)
    stock(a,b,BONE,RED,.58,-1)
    roll(a,b,'halo',waves(WINE),231,170,558,-93,164,-9,.52)
    add('unit',a,b,infinite,lambda u,t:(241,185,387+43*sin(pi*u),-11+18*sin(u*6),1))
    def looping(u,t):
        theta = u*TAU*1.85
        k = (387+43*sin(pi*u))/428
        p = 191*sin(theta)*k
        q = -87*sin(theta*2)*k
        angle = radians(-11+18*sin(u*6))
        return 241+p*cos(angle)-q*sin(angle),185+p*sin(angle)+q*cos(angle),51,theta*180/pi,1
    add('sub',a,b,pin,looping,.14)
    lyric(3,(138,300,180,-4,'z'),(0,'Trying to get by',165,54,271,-5,'k','U'),
          (.65,'in an',385,51,103,-4,'n','R'),(1.06,'endless',207,189,179,-9,'i','R'),
          (1.42,'loop',372,278,151,-9,'c','T'))
    a,b = span(4)
    shutter(a,RED,-9)
    stock(a,b,INK,RED,.63)
    turn('halo',a,b,ring(WINE,1),155,180,436,12,(81,-60),1,.05)
    turn('arc',a,b,ring(RED),143,185,286,205,(49,-51),1,.04)
    lookat(a,b,165,182,258,23,57,-63,2)
    add('detail',a,b,target,lambda u,t:(145+72*sin(t*4)*(1-u)+40*u,207-43*u+62*cos(t*3)*(1-u),192-88*u,90*u,1))
    floatin('glint',a+1.66,b,spark,222,132,71,10,(9,-31),208,.14)
    lyric(4,(152,312,213,4,'x'),(0,'I seek',344,85,199,8,'w','R'),(.97,'and I will',355,161,158,8,'q','D'),
          (1.78,'find',364,237,164,8,'t','Z'))
    a,b = span(5)
    stock(a,b,GARNET,K,.93)
    pinwheel(a,b,338,188,266,RED,-92,(-32,51),.97)
    turn('shade',a,b,speed(INK),338,206,401,37,(-36,14))
    floatin('unit',a,b,brain,338,188,188,9,(-32,51),25,.04,98)
    move('detail',a+.18,b,target,(432,89,293,-40),(301,188,142,55),out)
    move('glint',a+.24,b,drop,(443,0,11),(302,189,40,-6),out,.12)
    lyric(5,(189,321,258,-6,'y'),(0,'The sickness',168,65,273,-7,'c','L'),
          (.47,'deep in',110,144,153,-7,'i','R'),(.78,'your',84,189,79,-6,'n','U'),
          (1.17,'brain',148,244,203,-6,'w','X'),(1.68,'then',381,299,104,10,'s','D'))
    a,b = span(6)
    stock(a,b,RED,K,.8)
    roll(a,b,'halo',waves(K),222,151,594,154,-155,-37,.61)
    turn('shade',a,b,ring(BONE),348,155,244,-129,(-91,55),.8,.06)
    floatin('unit',a,b,hand,324,188,267,15,(-97,64),-16,.01,220)
    move('sub',a,b,brain,(306,212,180,27),(274,173,76,-30),out,.15)
    sing(6,0,'Seize',161,97,249,-13,'w','L',(0,34))
    sing(6,1,'and',99,179,92,-13,'i','U')
    sing(6,2,'overwrite',235,241,371,-11,'b','L',(22,-27))
    for j in range(2):
        say(['orbit','echo'][j],cue(6,2)+.30+j*.16,b,'overwrite',235,153+j*44,371,-11,
            ['l','o'][j],'L' if j==0 else 'R',(22,-27))
    translate(6,(313,314,172,-6,'z'))
    spoke.add(6)
    a,b = span(7)
    stock(a,b,INK,WINE,.7,-1)
    tunnel(a,b,1)
    floatin('unit',a,b,capsule,178,183,224,-27,(183,47),-176,.06)
    move('glint',a+1.23,b,art('删除',g(cross(RED,118),a=45),236),(350,242,15,45),(343,220,211,-10),back)
    lyric(7,(146,307,201,3,'e'),(0,'Crawl',115,64,168,2,'r','L'),(.38,'inside',273,83,153,2,'i','U'),
          (.83,'and kill',369,158,147,4,'s','R'),(1.36,'the pain',329,237,210,3,'c','D'))


def tunnel(a,b,n=1):
    walls = art('透视廊',rect(-205,-152,410,304,None,RED,9)+rect(-194,-143,388,286,None,BONE,2)
              +path('M-225 -172L-186 -133M225 172L186 133M225 -172L186 -133M-225 172L-186 133',None,RED,5)
              +g(cross(MINT),0,-151,0,.15),452,346)
    for j,layer in enumerate(['halo','shade','orbit','arc']):
        start = a-j*.25*(b-a)/n
        while start < b-.0001:
            end = start+(b-a)/n
            lo,hi = max(a,start),min(b,end)
            def corridor(v,t,j=j,start=start,end=end,lo=lo):
                u = (lo+t-start)/(end-start)
                d = (lo+t-a)/(b-a)
                return (224+63*sin(d*TAU)*(1-u),177+41*cos(d*TAU)*(1-u),
                        23+651*u*u,38*sin(d*TAU)-15+30*u, sat(u*5)*(1-into((u-.87)/.13)))
            add(layer,lo,hi,walls,corridor)
            start = end


def tide(c):
    d = ''
    bands = {WINE:(CHERRY,WINE,WINE,DEEP,WINE,WINE), RED:(RED,RED,CHERRY,RED)}.get(c,(c,))
    for i,y in enumerate(range(-90,171,19)):
        pts = [(x,y+11*sin(x/30+y/39)+6*cos(x/20)) for x in range(-240,241,4)]
        d += poly(pts+[(240,180),(-240,180)],bands[i%len(bands)],K if i else BONE,2)
    return art('液面',d,480,360)


def bloodstream(n):
    i = [8,38,55][n]
    a,b = span(i)
    h = cue(i,4 if n==1 else 3)
    if n==0:
        stock(a,b,INK,RED,.48)
        turn('halo',a,h,ring(RED,2),329,173,393,157,(-61,123),1,.02)
        floatin('unit',a,h,vial,312,160,118,27,(-112,131),141,.055,184)
        move('detail',a+.3,h,drop,(301,197,20,-40),(232,294,122,33),into)
        orbiting(a,h,298,186,108,142,5,[drop,spark,capsule],1.16,33)
        move('arc',a,b,tide(WINE),(256,489,613,6),(215,170,612,-4),smooth)
        roll(h,b,'shade',waves(MINT),235,105,568,109,-117,16,.88)
        orbiting(h,b,246,184,173,98,7,[vial,drop,capsule,spark],1.34,62,-20)
        move('unit',h,b,hand,(87,385,271,34),(136,191,281,-12),out)
        move('detail',h,b,vial,(391,-161,145,-22),(146,119,77,16),out)
        lyric(i,(280,322,226,-5,'y'),(0,'Let the',112,68,152,-12,'i','L'),
              (.51,'dopamine',190,146,299,-12,'c','D',(18,-53)),
              (2.67,'drown',316,196,213,-9,'t','U',(-26,34)),
              (3.19,'everything',287,259,311,-7,'w','F',(29,13)),ends=(3.54,4.08))
    elif n==1:
        stock(a,b,GARNET,K,.96,-1)
        turn('halo',a,b,net,160,159,525,-115,(118,34),1,.038,scale=1.23)
        add('unit',a,b,brain,lambda u,t:(151+166*smooth((u-.23)*2),196+44*cos(u*TAU),
            139+66*back(u*4)-55*smooth((u-.42)*3),-18+36*sin(t*1.2),1),.065)
        move('detail',a+1.15,h,reticle(BONE),(369,36,256,54),(167,193,152,0),out)
        move('detail',h,b,reticle(MINT),(160,168,265,0),(322,198,234,113),smooth)
        orbiting(a,h,157,192,124,116,5,[capsule,pin,drop],1.28,47,-25)
        orbiting(h,b,318,196,112,117,6,[vial,drop,iris],1.52,46,-15)
        lyric(i,(157,320,233,0,'x'),(0,'To conquer',291,67,305,6,'c','R'),
              (.99,'your',366,138,98,6,'i','U'),(1.46,'brain',362,211,181,6,'t','X',(-55,50)),
              (2.65,"it's all I",126,173,171,-14,'w','L'),(3.29,'crave',141,239,208,-14,'i','T'),ends=(3.13,3.21,3.35))
    else:
        stock(a,h,RED,K,.67)
        stock(h,b,INK,RED,.72)
        turn('halo',a,b,ring(K,1),232,207,491,140,(-162,-12),1,.094)
        move('shade',a,h,disc(K),(340,149,216),(242,244,239),hit=.12)
        add('unit',a,h,heart,lambda u,t:(340-98*u,149+95*u,132+56*back(u*3),23-43*u,1),.17)
        splinter(a,h,312,153,275,[capsule,drop,plusmark,vial],1.3)
        move('orbit',h,b,tide(RED),(246,420,610,-7),(251,147,583,2),smooth)
        move('unit',h,b,heart,(242,244,188,-20),(89,371,142,127),smooth,.088)
        roll(a,b,'arc',ekg(MINT),250,204,661,-166,128,-12,.98)
        orbiting(h,b,245,198,161,128,6,[drop,heart,spark],1.47,54,-13)
        lyric(i,(275,314,244,4,'z'),(0,'Let the',138,61,192,5,'i','L'),
              (.4,'dopamine',192,142,331,6,'v','X',(16,-44)),(2.66,'drown',306,119,250,5,'t','D'),
              (3.11,'everything',269,223,322,5,'b','D'),ends=(2.81,3.10))
    shutter(h,K,25)
    a,b = span(i+1)
    mirror = n==1
    cx = 335 if mirror else 136
    stock(a,b,[GARNET,INK,BONE][n],[K,RED,RED][n],.64)
    pinwheel(a,b,cx,164,278,WINE if mirror else K,171,(51,-80))
    turn('shade',a,b,speed(RED),cx,159,381,-70,(-52,86),.76)
    for j in range(2):
        roll(a,b,['arc','unit'][j],ekg([MINT,RED if n!=1 else BONE][j]),244,211+(j-.5)*129,615,
             (-1)**j*196,-91+46*j,-14 if not mirror else 16,.95 if j==0 else .63)
    add('sub',a,b,heart,lambda u,t:(cx+(-1 if mirror else 1)*26*sin(t*1.51),170+37*sin(5*u),
                 (92+85*back(u*4)+17*sin(t*3.9))*(1-.63*into((u-.9)*10)),
                 23*cos(6*u)-15*u,1),.175)
    label174 = art('每分钟',circle(0,0,162,K)+label('174',0,-17,228,BONE,'heavy',track=.01)+label('B P M',0,96,137,MINT),324,324)
    floatin('detail',a+1.2,b,label174,cx,249,90,-18,(-6,39),30,.14)
    if mirror:
        lyric(i+1,(254,324,295,0,'y'),(0,'Nothing quite',150,54,249,-6,'w','U'),
              (.76,'hits the same',141,108,222,-6,'i','L'),(1.73,'since I felt your',152,154,231,-6,'a','R'),
              (2.45,'heart',123,215,193,-6,'r','Z'),(3.01,'racing',155,274,209,-6,'u','L'))
    else:
        lyric(i+1,(243,321,299,-3,'z'),(0,"It's the",297,52,123,7,'q','R'),
              (.48,'only way',326,103,231,7,'w','D'),(1.39,"you'll get my",343,155,195,7,'a','L'),
              (2.27,'heart',338,207,185,7,'t','Z'),(2.83,'racing',325,262,199,7,'i','R'))
    if n==2:
        from reprise import coda
        coda()
        return
    if mirror:
        a,b = span(i+2)
        stock(a,b,INK,RED,.62)
        for j in range(4):
            move(['halo','shade','orbit','arc'][j],a+j*.158,b,ring([RED,WINE,MINT,BONE][j],j%2),
                 (147,175,40,0,1),(104,168,477-j*43,83,.13),out,.041)
        floatin('unit',a,b,brain,137,181,154,0,(-61,31),273,.09)
        lyric(i+2,(318,301,249,0,'e'),(0,'Feeling your',329,83,223,-6,'w','R'),
              (.32,'nerves begin to',325,141,214,-6,'i','U'),(.81,'spin?',315,215,226,-6,'t','T'))
        a,b = span(i+3)
    else:
        a,b = ringing(i+2,-1),span(i+3)[1]
    stock(a,b,BONE,RED,.55)
    if mirror:
        floatin('unit',a,b,mask,341,163,221,-16,(7,25),23,.04,98)
        move('glint',a+.52,b,cracks,(321,164,13,0),(320,159,586,5),out)
        lyric(i+3,(144,268,233,7,'z'),(0,'Your warmth',175,93,265,7,'k','L'),
              (.45,'turn porcelain?',170,184,272,7,'s','U'))
    else:
        turn('halo',a,b,ring(RED,1),329,171,315,40,(-53,65))
        pupil_end = lookat(a,b,327,179,257,47,43,-33)
        lyric(i+3,(136,263,163,-8,'z','cut'),(0,'Vision',140,98,218,-8,'k','X'),
              (.39,'is flickering',172,187,287,-8,'w','R'))
    a,b = span(i+4)
    stock(a,b,INK,WINE,.65)
    turn('shade',a,b,ring(WINE,2),235,207,421,158,(-143,37),1,.03)
    floatin('unit',a,b,hand,348,254,255,9,(48,161),16,.036,74)
    if mirror:
        move('sub',a,b,heart,(286,5,73,-97),(352,276,97,53),smooth,.1)
    else:
        # Release the heart reflected in the pupil into the open hand.
        px,py,pw,angle,_ = pupil_end
        def falling(u,t):
            v = smooth(u)
            return (mix(px,352,v)+36*sin(pi*u),mix(py,276,v)-63*sin(pi*u),
                    mix(pw*.32,97,v),mix(angle,53,v)+32*sin(pi*u),1)
        add('sub',a,b,heart,falling,.077)
    move('glint',a,b,tide(GARNET),(240,482,650,0,.91),(253,267,622,-11,.94),smooth)
    if mirror:
        lyric(i+4,(182,306,269,-5,'x'),(0,'The love',160,62,211,-9,'i','L'),
              (.46,"that I've given",151,140,258,-9,'w','R'),(1.08,'everything',206,211,317,-9,'t','F'),
              (1.8,'oh',377,272,78,-10,'i','T'))
    else:
        lyric(i+4,(149,311,217,0,'y'),(0,'Sinking',151,62,235,4,'t','F',(-42,27)),
              (.49,'until you',154,132,185,4,'i','F'),(.95,"don't feel",176,185,203,4,'w','F'),
              (1.34,'a thing',203,249,211,4,'r','F'),(1.89,'oh',377,253,99,-14,'q','Z'))
    a,b = span(i+5)
    stock(a,b,[WINE,GARNET][n],K,.72)
    turn('halo',a,b,disc(K),145,169,269,0,(70,36),.97,.03)
    turn('orbit',a,b,ring(MINT,2),150,173,295,-89,(69,44),.89)
    floatin('unit',a,b,hand,152,192,229,-20,(42,53),-61,.034,-109)
    add('detail',a,b,drop if not mirror else heart,lambda u,t:(115+111*u,135+28*sin(t*3)-127*u*u,
                53+28*sin(t*2.94),23+89*u,1-into(u)),.08)
    if mirror:
        lyric(i+5,(347,302,189,7,'y'),(0,'No worries',284,77,302,10,'i','R'),
              (.86,'just let it',337,146,187,10,'a','L'),(1.48,'go',352,218,132,10,'c','Z'))
    else:
        lyric(i+5,(332,303,181,5,'z'),(0,'Relax',309,78,227,8,'i','R'),
              (.85,'and just',335,139,131,8,'a','U'),(1.19,'let it',331,180,107,8,'m','D'),
              (1.68,'flow',323,237,200,8,'w','Z'))
    a,b = span(i+6)
    stock(a,b,INK,WINE if mirror else RED,.75)
    roll(a,b,'halo',waves(RED if mirror else CHERRY),240,179,593,134,-52,-10,.74)
    turn('shade',a,b,ring(RED,3),339,176,296,-74,(-39,0),.96,.065)
    turn('orbit',a,b,ring(RED,2),339,184,299,99,(-71,25),.94,.08)
    add('unit',a,b,lungs,lambda u,t:(357-39*u,176-16*sin(t*2),123+71*sin(pi*u)**2,-11+22*u,1),.032)
    for j in range(6):
        start = a+j*.18
        move('f'+str(j),start,b-.11,[drop,capsule,spark][j%3],(j*88,-12,49,-61),(335,124,10,133,0),smooth)
    lyric(i+6,(145,311,209,-6,'e'),(0,'Breathe',149,70,226,-9,'c','L'),
          (.55,'me in',138,140,160,-9,'i','R'),(1.03,["you'll never","take it"][n],139,192,191,-9,'a','L'),
          (1.51,['know','slow'][n],137,250,169,-9,'r','Z'))
    shutter(a,RED,-12)


def chopped_o(base, pulses, variation):
    # Each lane recurs after at least three sixteenths (259 ms).
    lanes = ('v8','v9','v10')
    hold = .240
    rng = random.Random(17400+variation)
    anchors = [(57,57),(161,60),(278,54),(411,68),(68,157),
               (407,162),(62,257),(195,278),(376,274),(259,310)]
    prev = (240,180)
    active = []
    for j,pulse in enumerate(pulses):
        t = base+pulse*B/4-FRAME_LEAD
        choices = [(x,y) for x,y in anchors if (x-prev[0])**2+(y-prev[1])**2>145**2]
        prev = rng.choice(choices)
        dx,dy = rng.randrange(-18,19),rng.randrange(-12,13)
        # Keep the original seeded scatter except where the longer holds would collide.
        active = [(end,x,y) for end,x,y in active if end>t]
        def clear(p):
            return all((p[0]+dx-x)**2+(p[1]+dy-y)**2>90**2 for _,x,y in active)
        ax,ay = next(p for p in [prev,*choices] if clear(p))
        x,y = ax+dx,ay+dy
        active.append((t+hold,x,y))
        width = rng.choice((36,43,51,58)) if variation==6 else rng.choice((32,40,47))
        pic = letters('O',('c','t','w','r')[j%4],1.27)
        pose = (x,y,width,rng.randint(-19,19))
        move(lanes[j%len(lanes)],t,t+hold,pic,pose,(*pose,0),lambda u:smooth((u-.75)*4))


def dose(j,second=False):
    i = (46 if second else 15)+j*2
    a,b = span(i)
    down = (148.588 if second else 52.036)+16*B*j
    chopped_o(down,range(12 if second and j==0 else 16,20),j+3*second)
    colors = [RED,INK,BONE] if not second else [GARNET,BONE,INK]
    headline = 'v' if colors[j]==RED else 'c'
    stock(a,down,INK)
    stock(down,b,colors[j],K if colors[j]!=INK else RED,.72)
    # The kick snaps "ONE" from the needle point into a different margin each time.
    one = [(94,70,137,-10),(81,84,111,10),(53,248,131,-90)][j]
    more = [(218,106,163,-10),(123,153,155,9),(127,226,133,-90)][j]
    if second:
        one,more = [(346,60,113,8),(90,72,114,-5),(102,53,134,0)][j],[(354,125,166,8),(224,100,135,-5),(98,111,139,0)][j]
    sing(i,0,'one',*one,'b' if colors[j]==BONE else headline,'X' if j!=2 else 'T')
    sing(i,1,'more',*more,'i' if colors[j]!=BONE else 's','L')
    translate(i,[(386,310,111,-8,'z'),(141,310,117,8,'e'),(332,310,135,0,'x')][j] if not second
              else [(107,316,133,-5,'x'),(125,312,148,-5,'z'),(104,316,126,0,'e')][j])
    move('detail',a,down,syringe,(49,171,106,0),(289,164,213,-6),into)
    move('arc',a,down,ekg(SCARLET),(133,176,109,0,.3),(179,174,410,-4,.93))
    burst = [capsule,drop,spark,plusmark] if not second else [vial,heart,drop,spark]
    if j==0 and not second:
        turn('halo',down,b,speed(K),361,125,481,-47,(-100,40),.85,.06)
        turn('orbit',down,b,ring(BONE),345,106,205,181,(18,122),.83)
        injector(down,b,lambda u,t:(270+51*cos(t*1.7),122+35*sin(t*2.1),348+36*u,129+50*u,1),.28)
        splinter(down,down+1.33,319,139,286,burst,.65)
    elif j==1 and not second:
        turn('halo',down,b,ring(WINE,1),286,149,374,15,(57,92),1,.055)
        floatin('unit',down,b,heart,261,193,171,13,(-80,60),-53,.161,188)
        roll(down,b,'arc',ekg(SCARLET),242,210,628,-213,162,13)
        splinter(down,down+1.49,305,212,241,burst,.6)
    elif not second:
        turn('halo',down,b,ring(RED,2),322,180,332,255,(-105,87),1,.085)
        move('unit',down,b,brain,(509,145,215,78),(283,163,174,-33),out,.073)
        orbiting(down,down+1.6,315,159,122,100,6,[capsule,spark,drop],1,42)
    elif j==0:
        tunnel(down,b,3)
        floatin('unit',down,b,hand,146,168,248,-25,(126,119),75,.04,-112)
        move('sub',down,b,skull,(80,0,41,20),(191,144,133,-69),out,.13)
        splinter(down,down+1.32,179,155,251,burst,.96)
    elif j==1:
        turn('halo',down,b,speed(RED),337,219,452,-85,(-99,-88),.87,.091)
        lookat(down,b,303,189,275,-21,-115,107,2)
        roll(down,b,'glint',ekg(K),246,181,597,-124,-137,19,.77)
        splinter(down,down+1.3,241,88,255,burst,.67)
    else:
        turn('halo',down,b,net,348,163,423,-96,(-112,163),.91,.036)
        floatin('unit',down,b,brain,331,128,176,17,(-66,78),69,.071,117)
        move('sub',down,b,target,(283,118,52,-76),(305,164,215,60),smooth)
        orbiting(down,down+1.75,312,146,153,104,5,[heart,spark,vial],1.16,44,17)
    # Four independent type slugs; the O carries a graphic in its counter.
    p = cue(i,2)-FRAME_LEAD
    off = release(i)+.04
    poses = [(218,219,83,-10),(392,166,54,90),(314,166,64,-13),
             (255,214,79,8),(279,204,72,-16),(261,218,82,0)]
    x,y,step,ang = poses[j+second*3]
    for k,ch in enumerate('DOSE'):
        if k==1:
            ring_color,cross_color = (BONE,RED) if colors[j]==RED else (SCARLET,BONE)
            pic = art('O / 剂量',circle(0,0,152,K,K,11)+circle(0,0,119,None,ring_color,66)
                      +g(cross(cross_color),sx=.55),310)
        else:
            pic = letters(ch,headline,1.1)
        def letterpose(u,age,k=k):
            q = 1-back(age/(.145+.023*k))
            ang0 = ang+(5 if not second else 9)*sin(age*3)
            theta = radians(ang0)
            rad = step*(k-1.5)*(1+q*.055+.026*sin(age*5))
            amp = sin(6.5*age-.88*k)
            rx = x+rad*cos(theta)+(7 if j==2 else 13)*sin(age*2.1)
            ry = y+rad*sin(theta)+amp*9+q*(11 if k%2==0 else -11)
            if second and j==2:
                rx += 14*sin(age*3+k*2)
                ry += 19*sin(age*4+k*1.55)
            return (rx,ry,step*(.87 if k!=1 else 1.02)*(1+.1*amp-.06*q),
                    ang0+(3*amp if k!=1 else 183*age)+q*5,1-into((p+age-off+.115)/.115))
        add(voice_layers[k+2],p,off,pic,letterpose,.066)
    # High-speed forward accent, then a second translation of the underlying image.
    for k in range(2):
        t = down+(4+2*k)*B
        move('top',t,t+.23,spark,(310-k*168,155+k*66,39,0,.95),(383-k*280,85+k*61,208,92,0),out)
    shutter(down,K if colors[j]!=INK else RED,(-1)**j*31)
    spoke.add(i)


def refrain(second=False):
    for j in range(3):
        dose(j,second)
    if second:
        from reprise import monitor
        monitor()
        return
    i = 16
    a,b = span(i)
    stock(a,b,INK,RED,.67)
    roll(a,b,'halo',waves(RED),238,183,628,-136,161,-27)
    move('orbit',a,b,tide(WINE),(215,462,620,14),(244,186,605,-4),smooth)
    for j in range(6):
        p = a+.113*j
        move('f'+str(j),p,b,drop if j%3 else vial,(-23+68*j,-47,28+12*j,-14),(118+64*j,404,67,57),into)
    lyric(i,(142,308,175,-7,'e'),(0,'Let the',119,67,171,-10,'i','L'),
          (.34,'venom',195,156,302,-10,'c','X'),(.88,'flow',319,239,239,-10,'w','F'))
    a,b = span(i+2)
    stock(a,b,GARNET,K,.8)
    for j in range(3):
        def branch(u,t,j=j):
            spread = smooth(t/.29)
            return (247-189*(u-.5),183+70*(j-1)*spread+95*(u-.5)+12*sin(3*t),
                    641,8+6*sin(2*t),(1-j*.21)*(1 if j==1 else spread)*(1-.9*into((u-.84)/.16)))
        add(['halo','arc','orbit'][j],a,b,ekg([RED,SCARLET,BONE][j]),branch)
    move('unit',a,b,heart,(351,88,169,5),(358,287,74,103),smooth,.17)
    bridge('arc',52.036+16*B,.21)
    bridge('arc',a,.29)
    bridge('arc',b,.22)
    bridge('unit',a,.24)
    lyric(i+2,(144,317,172,5,'z'),(0,'Your pulse',193,90,293,8,'c','U'),
          (.5,'sinking',180,176,236,8,'i','F'),(1,'low',160,250,147,8,'t','F'))
    a,b = span(i+4)
    stock(a,b,INK,RED,.55)
    turn('shade',a,b,ring(RED,2),240,180,363,-115,(161,-111),1,.06)
    floatin('unit',a,b,brain,315,187,166,36,(108,71),-119,.061)
    orbiting(a,b,276,183,134,91,6,[capsule,drop,pin],1.12,46,-7)
    lyric(i+4,(316,313,184,-5,'x'),(0,'Eat up',115,65,159,-10,'i','L'),
          (.43,'synaptic',200,147,341,-10,'r','X'),(1.12,'control',216,229,281,-10,'n','R'))
    a,b = span(i+5)
    stock(a,b,INK,RED,.8)
    for j in range(4):
        move(['halo','orbit','shade','arc'][j],a+j*.092,b,mask,(155,177,185,-10,.93),(243-74*j,159,182,9*j,.12),smooth)
    lyric(i+5,(341,286,136,5,'e'),(0,'Psyche',279,113,254,6,'i','R'),(.44,'fading',302,198,257,6,'o','R'))
    a,b = span(i+6)
    stock(a,b,RED,K,.76)
    floatin('unit',a,b,skull,347,160,205,17,(48,-54),-15,.085)
    move('sub',a+.27,b,cracks,(319,182,54,0),(319,182,593,15),out)
    lyric(i+6,(142,293,132,-10,'z'),(0,'System',161,98,263,-10,'k','L'),(.43,'failing',177,189,259,-10,'b','X'))
    a,b = span(i+7)
    end = cue(i+7,2)
    stock(a,end,INK,WINE,.7)
    turn('halo',a,end,ring(RED),356,156,261,180,(78,66))
    floatin('unit',a,end,capsule,319,193,248,-50,(20,-34),89,.025)
    sing(i+7,0,'Your',111,103,122,-10,'i','L',until=end)
    sing(i+7,1,'remedy',169,205,281,-10,'c','D',until=end)
    translate(i+7,(208,312,241,0,'e'),end)
    spoke.add(i+7)
    title(end,b,1)
    shutter(end,BONE,-19)
    stock(b,cue(24),INK,WINE,.75)
    move('unit',b,cue(24),heart,(243,164,173,-24),(319,206,32,0),out,.14)
    for j in range(3):
        t = b+.529*j
        move(['arc','orbit','halo'][j],t,cue(24),ekg([RED,MINT,BONE][j]),
             (53,158,100,-64,.22),(302,185,624,4,.94),out)
    move('glint',b+.52,cue(24),glass,(432,380,219,-63),(322,177,244,18),smooth)


def glasshouse():
    a,b = span(24)
    stock(a,b,TEAL,K,.87)
    turn('halo',a,b,ring(RED,1),326,175,300,-166,(60,-91),.83,.055,scale=1.32)
    lookat(a,b,322,186,249,9,-17,-58)
    move('detail',a,b,glass,(322,177,244,18),(299,149,212,-11),smooth)
    lyric(24,(140,300,204,-12,'y'),(0,"You're",103,76,137,-12,'i','L'),
          (.21,'see-through',175,142,308,-12,'t','R'),(.51,'like',95,200,84,-12,'m','L'),(.7,'glass',192,227,177,-12,'c','Z'))
    a,b = span(25)
    stock(a,b,BONE,RED,.34)
    move('unit',a,b,mask,(295,140,197,-11),(249,210,240,10),smooth)
    move('detail',a,b,glass,(299,149,212,-11),(249,210,251,10))
    move('glint',a,b,cracks,(303,139,26,9),(221,205,661,16),out)
    for j in range(7):
        x,y = polar(121,j*51)
        move(f'f{j}',a+.1*j,b,disc(K),(243+x,184+y,1,0),(223+x,184+y,215 if j%2==0 else 118,0),out)
    lyric(25,(342,303,132,6,'x'),(0,'Broken',180,84,275,8,'s','D'),
          (.36,'and stained',181,159,215,8,'i','L'),(.71,'black',255,230,296,8,'w','X'))
    a,b = span(26)
    stock(a,b,INK,RED,.64)
    turn('halo',a,b,ring(RED),150,195,302,-133,(-7,-26))
    move('unit',a,b,mask,(249,210,240,10),(129,167,204,-13),out)
    move('detail',a+.18,b,eye,(150,121,12,0),(132,152,183,-11),back)
    move('glint',a+.18,b,iris,(150,121,6,0),(132,152,57,44),back,.11)
    lyric(26,(329,290,199,9,'e'),(0,'I see through',313,79,251,10,'w','R'),
          (.32,'your',318,141,102,10,'i','L'),(.52,'mask',325,207,225,10,'r','Z'))
    a,b = span(27)
    stock(a,b,INK,RED,.68)
    move('unit',a,b,mask,(129,167,204,-13),(213,205,347,21),smooth)
    move('detail',a,b,cracks,(142,132,43,-22),(221,199,667,8),out)
    for j in range(5):
        x,y = polar(223,j*72-15)
        move('f'+str(j),a+.115*j,b,drop,(156,146,7,10),(190+x,173+y,44,j*72-103),smooth,.056)
    lyric(27,(137,308,189,-8,'x'),(0,'And seep',312,64,228,-9,'i','R'),
          (.46,'into the',338,133,167,-9,'a','D'),(.8,'cracks',313,218,272,-9,'r','X'))
    a,b = span(28)
    stock(a,b,WINE,K,.83)
    move('shade',a,b,ring(RED,2),(177,151,152,30),(324,182,357,150),smooth)
    move('unit',a,b,hand,(398,412,337,31),(317,236,257,-22),out)
    for j in range(7):
        def glasspath(u,t,j=j):
            dx,dy = polar(159+44*(j%2),j*360/7+14)
            e = out(u*2.7)
            collapse = smooth((u-.26-j*.026)/.57)
            return (mix(174+dx*e,308+32*cos(7*j),collapse),
                    mix(142+dy*e-62*sin(u*pi),191+26*sin(3*j),collapse),
                    62+31*(j%3)-48*collapse,j*60+u*(200+j*7),1)
        add('f'+str(j),a,b,shards[j],glasspath,.027)
    lyric(28,(174,317,242,1,'e'),(0,'Shattered',181,56,292,-5,'c','X'),
          (.42,'fragments',190,118,232,-5,'i','L'),(1.04,'fall into',128,183,164,-5,'a','F'),
          (1.57,'my hands',134,245,213,-5,'w','F'))
    a,b = span(29)
    stock(a,b,INK,RED,.42)
    turn('halo',a,b,ring(RED,2),254,166,417,123,(83,-72),.81,.056)
    move('unit',a,b,hand,(317,236,257,-22),(321,186,205,-14),out)
    move('sub',a,b,art('另一只手',g(etchings.hands(),sx=-1,sy=1),316),
         (48,268,229,-24),(162,176,206,14),out)
    for j in range(7):
        move('f'+str(j),a,a+.59,shards[j],(308+32*cos(7*j),191+26*sin(3*j),14+(j%3)*31,j*67+200),
             (239,161,4,0,0),smooth)
    add('glint',a+.17,b,heart,lambda u,t:(242,168+13*sin(3*t),106*back(u*3),9*sin(4*t),1),.14)
    orbiting(a+.59,b,239,166,123,83,6,[spark,plusmark,shards[0]],1.2,29,-16)
    lyric(29,(215,323,209,0,'h'),(0,'Forever',126,65,190,-12,'i','L'),(.59,'in my arms',352,68,185,9,'w','R'),
          (1.38,'entranced',244,268,328,0,'t','D'))
    a,b = span(30)
    stock(a,b,RED,K,.72)
    turn('halo',a,b,speed(K),318,174,437,56,(-56,42),.73)
    floatin('unit',a,b,mask,329,164,231,12,(62,78),-51,.052,176)
    move('detail',a+1.22,b,cracks,(359,155,27),(344,178,414,-22),out)
    lyric(30,(148,305,162,-7,'z'),(0,'Acting',130,84,179,-8,'w','L'),
          (.57,"like you're",146,148,181,-8,'q','R'),(1.26,'strong',178,225,292,-8,'v','X'))
    a,b = span(31)
    stock(a,b,GARNET,RED,.47)
    turn('halo',a,b,ring(RED),147,174,284,-186,(34,67),1,.049)
    add('unit',a,b,hour,lambda u,t:(145+34*u,184+35*sin(6*u),161+39*u,19+180*smooth(u*1.77),1),.02)
    lyric(31,(339,302,185,9,'x'),(0,'Know',318,73,182,8,'i','R'),
          (.72,"it won't be",324,149,202,8,'w','R'),(1.36,'long',338,222,208,8,'t','U'))
    a,b = span(32)
    stock(a,b,WINE,K,.74,-1)
    lookat(a,b,323,144,260,-9,-38,77,1.6)
    for k in range(4):
        t = a+.347*k
        move(['halo','shade','orbit','arc'][k],t,b,ring([BONE,MINT,BONE,RED][k]),
             (301,124,32,-9,.92),(302,179,460,47,.06),out)
    lyric(32,(173,310,250,-6,'y'),(0,"See what's",138,60,211,-7,'i','L'),
          (.46,'happening?',154,118,241,-7,'w','L'),(1.2,'Every',117,188,137,-7,'a','R'),
          (1.78,'echoing',225,244,312,-7,'c','Z'))
    for k in range(3):
        move('f'+str(k),cue(32,4)+.19+.16*k,b,letters('echoing','o'),(221,236,284,-7,.6),(217,89,465,-7,0),out)
    a,b = span(33)
    stock(a,b,INK,WINE,.94)
    turn('halo',a,b,net,330,169,334,-122,(-43,81),1,.064)
    floatin('unit',a,b,lungs,338,166,175,9,(-24,76),23,.11)
    add('detail',a,b,drop,lambda u,t:(335+26*sin(t*3),25+179*u,14+67*u,22-32*u,1),.056)
    lyric(33,(182,318,243,-4,'x'),(0,'Gasp',124,58,163,-6,'j','L'),
          (.31,'that you take in',141,120,245,-6,'w','R'),(.93,'is laced with',146,175,214,-6,'a','L'),
          (1.38,'my toxin',184,245,297,-6,'t','Z'))
    # A single exhale pulls the lens down the airways.
    a,b = b,cue(34)
    stock(a,b,INK,RED,.57)
    tunnel(a,b,3)
    move('unit',a,a+1.6,lungs,(325,204,183,21),(230,180,33,-139,0),smooth)
    for k,pic in enumerate((iris,brain,mask,skull)):
        s = a+1.17+k*.94
        width = 206 if pic is brain else 254 if pic is iris else 320
        move('sub',s,s+.913,pic,(230,156,18,66,.3),(260,190,width,-32,1),into,.07)
        move('detail',s,s+.913,ring(RED),(253,205,79,-54,.97),(223,192,501,63,0),out)
    orbiting(a,b,235,171,177,144,7,[vial,plusmark,spark,drop],2.28,35,16)
    shutter(b,RED,-29)


def lifeline():
    a,b = span(34)
    stock(a,b,RED,K,.86)
    turn('halo',a,b,disc(K),142,172,307,0,(45,-30),1,.05)
    turn('orbit',a,b,ring(MINT,2),146,171,311,148,(55,-32),.7,.047)
    floatin('unit',a,b,hand,153,191,238,-11,(91,50),-47,.026,-129)
    add('detail',a,b,heart,lambda u,t:(122+96*u,142+17*sin(3*t),79+49*back(u*3),37-44*u,1),.111)
    move('glint',a+1.21,b,net,(144,153,37,0,0),(176,162,263,38,1),smooth)
    lyric(34,(343,301,190,8,'z'),(0,"You'll feel",293,69,227,7,'i','R'),
          (.87,'you are',340,136,177,7,'a','U'),(1.54,'mine',334,217,225,7,'w','X'))
    a,b = span(35)
    stock(a,b,INK,WINE,.57)
    move('halo',a,b,net,(175,162,265,39),(344,155,534,-68),out)
    move('orbit',a,b,heart,(222,146,132,-9),(333,176,72,-93),smooth,.124)
    move('sub',a+.19,b,net,(338,131,399,0,.3),(322,171,302,-29,.87))
    lyric(35,(146,298,173,-10,'e'),(0,'Caught up',143,81,204,-12,'i','L'),(.4,'in my',140,149,127,-12,'w','R'),
          (.87,'web',185,214,187,-12,'s','T'))
    a,b = span(36)
    stock(a,b,BONE,RED,.6)
    turn('shade',a,b,ring(RED,1),328,176,327,120,(-89,56),1,.067)
    # A spiral confection on a stick; the skull emerges from under the stripes.
    candy = circle(0,0,151,BONE,K,9)
    for j in range(8):
        candy += g(path('M0 0Q45 -118 144 -16Q143 -53 119 -85Q42 -121 0 0Z',RED),a=j*45)
    candy = art('糖衣',candy+circle(0,0,27,RED),310)
    stick = art('糖杖',rect(-11,-145,22,290,K,BONE,4),22,290)
    move('orbit',a,b,stick,(292,329,15,22),(375,323,16,-33),smooth)
    add('unit',a,b,candy,lambda u,t:(358-63*u,152+26*sin(3*t),201+34*sin(4*t),t*115,1),.056)
    move('sub',a+1.44,b,skull,(344,179,10,60),(303,133,176,-12),back,.108)
    orbiting(a,b,321,163,138,113,5,[spark,drop,heart],1.5,39,-17)
    lyric(36,(142,301,185,5,'z'),(0,'A sickly',136,67,183,8,'q','L'),
          (.79,'sweet',150,151,226,8,'r','Z'),(1.99,'sacrifice',170,229,288,8,'k','D'))
    a,b = span(37)
    stock(a,b,INK,RED,.61)
    tunnel(a,b,2)
    for k in range(5):
        t = a+k*.24
        move('f'+str(k),t,b,[heart,capsule,drop,iris,heart][k],
             (73+84*k,395,119,-75),(246,176,17,214,0),out,.07)
    lyric(37,(309,312,218,8,'e'),(0,"I'll feed",126,61,186,10,'i','U'),
          (.71,"until you've",177,129,241,10,'w','F'),(1.31,'fallen',285,185,210,10,'r','F'),
          (1.93,'deep',334,244,162,10,'w','F'),ends=(1.85,2.05,2.35))


def breakdown():
    a,b = span(45)
    end = cue(46)
    stock(a,end,INK)
    move('unit',a,137.553,syringe,(79,171,168,0),(311,179,264,7),into)
    for j in range(3):
        t = 137.553+j*.345
        move(['arc','orbit','halo'][j],t,140.312,ekg([BONE,RED,MINT][j]),
             (67,171,10,0),(241,183,671,(j-1)*39,.07),out,.064)
    sing(45,0,'One',105,84,141,0,'w','L',(12,31))
    sing(45,1,'more',254,153,174,0,'i','R',(7,22))
    sing(45,2,'dose',357,258,191,0,'r','F',(17,62),until=release(45)+.05)
    translate(45,(116,264,127,0,'e'))
    chopped_o(137.553,[17,19,21,*range(22,48),56,58,60,61],6)
    spoke.add(45)
    # Negative space exposes the live Scratch Pen trace behind the props.
    turn('wall',138.86,143.07,ring(WINE),239,182,329,177,(17,-3),.9,.082)
    move('unit',139.14,140.312,heart,(361,272,109,-10),(243,178,46,13),out,.124)
    move('unit',140.312,143.07,heart,(243,178,46,13),(226,180,113,-139),smooth,.1)
    orbiting(139.6,143.07,240,180,166,113,6,[drop,spark,capsule,pin],1.72,35,-36)
    for j in range(5):
        start = 141.69+j*B/2
        move('v'+str(j+3),start,143.07,letters('one more dose','o' if j%2==0 else 'l'),
             (415 if j%2 else 47,176,123,86,.16),(237,40+69*j,409,-6,.74),smooth)
    # The 16th-note burst advances a printing press; only the active row is filled.
    sheet = art('铅字带',''.join(label('DOSE',0,(j-2)*67,339,RED if j%2==0 else WINE,
              'heavy',track=.04,height=59) for j in range(5)),340,340)
    add('shade',143.07,145.829,sheet,lambda u,t:(239+73*sin(t*6),179-65*sin(t*9.1),
        388+39*sin(t*9),14*sin(t*3),.8),.065)
    turn('orbit',143.07,145.829,ring(BONE),246,188,294,254,(-119,-96),.49,.1)
    for j in range(16):
        t = 143.07+j*B/2
        x = 108+84*((j*3)%4)
        y = 67+57*((j*2)%5)
        move('unit',t,min(t+B/2,145.829),[capsule,iris,vial,heart,drop,skull,plusmark,mask][j%8],
             (x,y,55,31*j),(x+14,y+16,142,31*j+41),out)
    for k in range(7):
        move('f'+str(k),143.07+.064*k,145.829,spark if k%2 else capsule,(0,49*k,7,0),
             (479,339-49*k,58,340),smooth,.09)
    turn('halo',145.829,end,ring(RED,2),226,168,310,-147,(11,-30),1,.088)
    for k,layer in enumerate(['shade','orbit','arc','sub','detail']):
        start = 145.829+k*.17
        move(layer,start,end,letters('one more dose','o' if k%2 else 'l'),(238,172,10,94,.1),
             (245,171,563,k*15-34,.9),into)
    move('unit',145.829,147.208,skull,(195,181,38,-61),(232,197,201,12),smooth,.087)
    move('glint',147.208,end,iris,(235,179,281,0),(104,92,21,193),out)
    shutter(145.829,K,31)


def credit_art(color):
    def line(text,x,y,em,face='cn',limit=218):
        _,l,_,r,_ = lettering(text,face)
        width = min(limit,(r-l)*em)
        return label(text,x+width/2,y,width,color,face,track=0)

    title = label('NEUROTOXIN',0,0,322,color,'heavy',track=.018,height=53)
    trace = path('M-208 0H-157L-152 -6L-147 7L-141 -14L-135 15L-129 0H-71',None,color,1.6)
    subtitle = label('神经毒剂',0,0,98,color,'cn',track=.33,height=18)+trace+g(trace,sx=-1,sy=1)
    notes = ('画面由 bddjr 使用 GPT 6.3 Astra 制作','使用 Python 脚本生成 SB3 文件',
             '在原版 Scratch 中运行','未使用 ScratchScript','未主动投喂任何 Skills')
    left = [line(text,-209,0,14) for text in notes]
    right = []
    for j,(role,name) in enumerate((('VOCAL','Evil Neuro'),('MUSIC','Camellia'),
                                   ('LYRICS','Camellia'),('','+ QueenPb'),('中文译词','Zynote_'))):
        row = ''
        if role:
            row += line(role,26,0,13,'cn' if j==4 else 'mono')+line('/',91,0,13,'mono')
        right.append(row+line(name,112,0,14,'mono'))

    if color=='#ffffff':
        def column(rows,first=0):
            return ''.join(g(row,y=-12+28*j) for j,row in enumerate(rows[first:],first))
        return [('v0',art('Neurotoxin / 神经毒剂',g(title,y=-109)+g(subtitle,y=-58),480,360),180,0),
                ('v1',art(notes[0],g(left[0],y=-12),480,360),180,0),
                ('v2',art('使用 Python 脚本生成 SB3 文件，在原版 Scratch 中运行',column(left,1),480,360),180,0),
                ('v3',art('词曲与演唱',column(right),480,360),180,0)]

    # Put each row on the SVG viewport edge to shear through the actual glyphs.
    strips = ''
    for x,width in [(-172,12),(-140,28),(-95,10),(-61,38),(-15,6),(11,20),(54,11),(93,35),(143,23)]:
        strips += rect(x,-1,width,1.75,color)
    strips += rect(-177,-25,56,1,color)+rect(74,24,107,1,color)
    rows = [title,subtitle,*[l+r for l,r in zip(left,right)]]
    layers = iter(['v4','v5','v0','v1','v2','v3',*[f'f{i}' for i in range(7)],'echo'])
    pieces = [('v9',art('故障 / 断线',strips,480,360),71,6)]
    for i,(row,y,dx) in enumerate(zip(rows,[71,122,168,196,224,252,280],
                                     [(19,-13),(-9,6),(7,-3),(-4,5),(4,-7),(-6,3),(7,-5)])):
        gap = 2 if i==0 else .5
        for sign,offset in zip((-1,1),dx):
            part = art(f'故障 / 第{i+1}行'+('上半' if sign<0 else '下半'),g(row,y=-sign*180),480,360)
            pieces.append((next(layers),part,y+sign*(180+gap),offset))
    return pieces


def credit_syringe(start,end):
    white,black = '#ffffff','#000000'
    scale = 2/3
    def at(x):
        return (240+x*scale,324,480*scale)
    # A moving black backing wipes the liquid out of the fixed barrel.
    fill = rect(-33,-7,66,14,'#dddddf')
    piston = rect(0,-7,70,14,black)+rect(0,-2.6,71,5.2,white)
    piston += rect(0,-7,4,14,white)+rect(69,-11,4,22,white,r=1)
    body = path('M-96 0H-52',None,white,1.8)+rect(-53,-2,11,4,white)
    body += path('M-42 -3L-35 -7V7L-42 3Z',white)
    body += rect(-34,-8,70,16,None,white,2,r=1)+rect(36,-14,3.5,28,white,r=1)
    for n in range(9):
        body += rect(-29+n*7.5,-8,1.8,7 if n%2==0 else 5,black)
        body += rect(-29+n*7.5,-8,1.8,4.5 if n%2==0 else 3,white)
    move('v6',start,end,art('片尾 / 药液',fill,480,360),at(0))
    move('v8',start,end,art('片尾 / 针筒',body,480,360),at(0))
    rod_pic = art('片尾 / 活塞',piston,480,360)
    # Clips exclude their end, so show the emptied barrel for the last frame.
    bottom = end-1/30
    move('v7',start,bottom,rod_pic,at(29),at(-33))
    move('v7',bottom,end,rod_pic,at(-33))


def credits():
    red,cyan,white = (credit_art(c) for c in ('#ff125d','#14f5f5','#ffffff'))
    # Two brief dropouts around each burst, with a longer last red exposure.
    shots = [(200.020,red,1), (200.089,(),0), (200.143,cyan,-1),
             (200.184,red,.6), (200.225,(),0), (200.268,cyan,-.7),
             (200.309,white,0),
             (208.080,cyan,-.55), (208.122,(),0), (208.165,red,.72),
             (208.205,(),0), (208.247,cyan,-1), (208.290,red,1.05),
             (208.445,(),0)]
    for (a,pics,shift),(b,_,_) in zip(shots,shots[1:]):
        for layer,pic,y,dx in pics:
            lead = 0 if layer in voice_layers else GRAPHIC_LEAD
            move(layer,a+lead,b+lead,pic,(240+dx*shift,y,480))
    credit_syringe(shots[0][0],shots[-1][0])


def light_collapse(start,impact):
    # Contract all layers of the last shot together, including their positions.
    for clips in tracks.values():
        for clip in clips:
            if abs(clip.end-(impact-GRAPHIC_LEAD))>.0001 or clip.start<start-GRAPHIC_LEAD-.001:
                continue
            def contract(u,t,fn=clip.fn,duration=clip.end-clip.start):
                x,y,w,ang,alpha = fn(u,t)
                left = duration-t
                pull = smooth(1-left/.63)**1.65
                return (mix(x,240,pull),mix(y,180,pull),w*(1-.98*pull),ang*(1-pull),alpha)
            clip.fn = contract

    # A dark pair of shutters flattens the remaining image into a scanning line.
    black = art('收束 / 遮幅',rect(-240,-180,480,360,'#000000'),480,360)
    for sign,layer in [(-1,'v4'),(1,'v5')]:
        def iris_close(u,t,sign=sign):
            gap = 184*(1-smooth(u)**1.35)
            return 240,180+sign*(181+gap),484,0,1
        add(layer,impact-GRAPHIC_LEAD-.39,impact-GRAPHIC_LEAD,black,iris_close)
    line = ''
    for radius,col,alpha in [(29,'#8a113f',.08),(17,'#cf2147',.13),(9,'#ff3957',.22),
                             (4,'#ff837e',.46),(2,'#ffe2d1',.88),(.9,'#ffffff',1)]:
        line += path(f'M-239 0Q-110 -{radius} 0 -{radius}Q110 -{radius} 239 0'
                     f'Q110 {radius} 0 {radius}Q-110 {radius} -239 0Z',col,op=alpha)
    ray = art('收束 / 水平光带',line,478,58)
    glow = ''
    for j in range(36,0,-1):
        glow += circle(0,0,j*4.5,'#ff274e' if j>15 else '#ffad94',op=.023+.08*(1-j/36)**2)
    for angle in (-32,34,90):
        glow += g(path('M-147 0L-8 -4L0 -9L8 -4L147 0L8 4L0 9L-8 4Z','#ffbfb8',op=.76),a=angle)
    glow += star(8,62,12,'#fff2eb')+circle(0,0,21,'#ffffff')
    flare = art('收束 / 星芒',glow,324)
    white = art('收束 / 热芯',circle(0,0,141,'#ffffff'),282)
    move('top',impact-.145,impact,ray,(240,180,40,0,.3),(240,180,590),into)
    move('grain',impact-.09,impact,flare,(240,180,14,0,.3),(240,180,366),into)
    move('wipe',impact-.065,impact,white,(240,180,3),(240,180,85),into)
    move('wipe',impact,impact+.17,white,(240,180,85),(240,180,5),out)
    move('top',impact,impact+.93,ray,(240,180,590),(240,180,12,0,.48),smooth)
    move('grain',impact,impact+.93,flare,(240,180,366),(240,180,14,0,.9),out)
    move('grain',impact+.93,199.50+GRAPHIC_LEAD,flare,(240,180,14,0,.9),(240,180,5,0,0),smooth)


def finale():
    a,b = span(62)
    # The rising 3.8 kHz tone ends in a broadband accent at 198.23 s.
    impact = 198.23+GRAPHIC_LEAD
    stock(a,192.726,RED,K,.62)
    stock(192.726,impact,INK,WINE,.75)
    sing(62,0,'One',96,69,135,-11,'w','L')
    sing(62,1,'more',218,108,169,-11,'i','R')
    def final_dose(u,t):
        settle = back(t/.19)
        fade = smooth((u-.77)/.23)
        return 236+6*u,214+9*u,310+17*(1-settle)-30*u,-11+4*u,1-fade
    add('v2',cue(62,2)-FRAME_LEAD,release(62),letters('dose','c'),final_dose)
    translate(62,(335,297,133,-11,'e'))
    spoke.add(62)
    turn('halo',a,b,speed(WINE),325,185,474,-46,(-74,45),.92,.07)
    move('unit',192.726,b,vial,(439,-94,82,-15),(334,139,132,66),out,.08)
    # The title's eye closes around the last dose, then the waveform drains away.
    turn('orbit',b,impact,ring(RED),228,176,276,103,(94,-52),.88,.047)
    move('arc',b,impact,ekg(SCARLET),(196,162,593,-14,1),(244,176,114,0,.1),smooth)
    lookat(b,impact,236,181,315,-8,100,-68,1.39)
    for k,pic in enumerate([drop,heart,brain,capsule,skull,mask,spark]):
        theta = k*360/7
        def last(u,t,theta=theta):
            x,y = polar(252*(1-.47*into(u)),theta+u*97)
            return (249+x+54*u,173+y*.71-29*u,52+13*sin(4*t+theta),theta-137*u,1-.35*into(u))
        add('f'+str(k),b,impact,pic,last,.08)
    light_collapse(192.726,impact)
    credits()


def finish():
    for k in range(95):
        t = cue(0)+k*2
        if t >= 197:
            break
        sign = 1 if k%2 else -1
        end = min(t+2,197)
        opacity = 0 if end<t+2 else .72
        move('grain',t,end,paper,(240+6*sign,180-5*sign,505,0,.72),
             (240-6*sign,180+5*sign,505,0,opacity))
