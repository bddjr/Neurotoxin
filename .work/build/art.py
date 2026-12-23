"""Spot-color anatomical prints, type ornaments and independently movable mechanisms."""
from score import *

LIQUID, SILVER = '#ffffff', '#c7c4d2'


def art(name,d,w,h=None):
    return Art(name,d,w,h or w)


def poly(pts, f=None,s=None,w=1,close=True,op=1):
    return path('M'+' '.join(f'{fmt(x)},{fmt(y)}' for x,y in pts)+('Z' if close else ''),f,s,w,op)


def polar(r,a):
    return r*cos(radians(a)),r*sin(radians(a))


def star(n,outer,inner,c,angle=0):
    return poly([polar(outer if i%2==0 else inner,angle+i*180/n) for i in range(n*2)],c)


def cross(c,r=100):
    return rect(-r,-r*.3,2*r,r*.6,c)+rect(-r*.3,-r,r*.6,2*r,c)


def smallheart(c):
    return path('M0 125C-40 79 -144 25 -144 -52C-144 -136 -45 -149 0 -80C40 -149 144 -136 144 -52C144 18 56 67 0 125Z',c)


def make_heart():
    rim = ('M0 135C-29 106 -145 35 -145 -47C-145 -126 -55 -152 0 -88'
           'C55 -152 145 -126 145 -47C145 35 29 106 0 135Z')
    d = path(rim,BONE,BONE,17)+path(rim,RED,K,7)
    d += path('M-116 -58Q-110 -93 -74 -94',None,BONE,10)
    return art('心形',d,308,282)


@lru_cache(None)
def flat(c):
    return art('色纸 '+c,rect(-240,-180,480,360,c),480,360)


@lru_cache(None)
def disc(c=RED):
    return art('印章 '+c,circle(0,0,169,c),338)


@lru_cache(None)
def speed(c=RED):
    rng = random.Random(82)
    d = ''
    for _ in range(117):
        a = rng.random()*360
        r = rng.uniform(26,155)
        d += poly([polar(r,a),polar(174,a+.8),polar(174,a+rng.uniform(1,3.8))],c)
    return art('放射',d,348)


@lru_cache(None)
def ring(c=RED,variant=0):
    if variant==1:
        d = ''.join(circle(0,0,168*(1-i/34)**1.63,None,c,5.7-i*.17) for i in range(31))
    elif variant==2:
        d = ''
        for i in range(25):
            pts = [polar(128+38*sin(t*pi/20*5+i*.23),t*9+i*1.16) for t in range(40)]
            d += poly(pts,None,c,.95)
    elif variant==3:
        d = circle(0,0,133,None,K,30)+circle(0,0,161,None,c,2)
        for start,stop in ((-85,9),(16,52),(77,197),(215,263)):
            d += poly([polar(133,a) for a in range(start,stop+1,2)],None,c,19,False)
        for a in range(0,360,6):
            d += g(path('M0 -147V-157',None,c,3),a=a)
    else:
        d = circle(0,0,143,None,c,1)+circle(0,0,128,None,c,3)+circle(0,0,169,None,c,1)
        for i in range(144):
            d += poly([polar(147,i*2.5),polar(166 if i%6==0 else 154,i*2.5)],None,c,3 if i%6==0 else 1,False)
        for i in range(8):
            d += g(path('M-5 -118L0 -107L5 -118Z',c),a=i*45)
            d += g(label(f'{i*45:03d}',0,-137,17,c),a=i*45+22.5)
    return art(['刻度','黑胶','干涉','分度环'][variant],d,340)


@lru_cache(None)
def screen(c=K):
    dots = []
    for y in range(-172,174,8):
        for x in range(-235,236,8):
            v = sqrt((x+85)**2+(y-64)**2)
            r = 4.7*sat((285-v)/248)
            if r>.4:
                dots.append(f'M{x},{y}h{fmt(r*1.2)}l0.7,{fmt(r)}h-{fmt(r*1.2)}z')
    return art('网点',path(''.join(dots),c),480,360)


def grain():
    rng = random.Random(29)
    d = ''
    for col,alpha in [(BONE,.27),(K,.32)]:
        bits = ''.join(f'M{rng.randrange(-239,239)} {rng.randrange(-178,178)}h{fmt(rng.uniform(.1,1.55))}' for i in range(1400))
        d += path(bits,None,col,.75,alpha)
    for i in range(-177,180,4):
        d += rect(-240,i,480,.75,K,op=.072)
    return art('印刷颗粒',d,480,360)


@lru_cache(None)
def waves(c=RED):
    d = ''
    for i in range(-21,22):
        d += path(f'M-239 {i*7}C-100 {i*13-158} {i*5+18} {i*4+164} 239 {i*8-56}',None,c,3 if i%6==0 else .96)
    return art('流体',d,478,356)


@lru_cache(None)
def ekg(c=MINT):
    d = 'M-239 0'
    for i in range(3):
        d += 'h22q12 -22 20 0h15l8 22 9 -89 11 117 10 -50h12q12 -33 24 0h28'
    return art('心电描线',path(d,None,K,9)+path(d,None,c,4),477,140)


def reticle(c):
    d = circle(0,0,112,None,c,2.2)+circle(0,0,5,c)
    for i in range(4):
        d += g(path('M0 -165V-45M-135 -85V-135H-85',None,c,5),a=90*i)
    return art('寻迹',d,330)


def make_eye():
    d = path('M-222 0Q-18 -206 222 -11Q47 185 -222 0Z',BONE,K,10)
    d += path('M-206 -11Q-53 -145 153 -57Q-12 -110 -206 -11Z',PINK)
    d += path('M-231 10Q-35 -216 186 -49L228 -68L207 -38L233 -45L219 -12Q-13 -176 -231 10Z',K)
    d += path('M-218 -14Q-19 -219 196 -60M-187 52Q-8 180 188 29',None,RED,5)
    for j in range(-5,6):
        x = j*31
        y = -103+x*x*.0023
        d += poly([(x-8,y+6),(x*1.18,y-42+abs(j)*3),(x+7,y+5)],K,BONE,1)
        d += poly([(x-4,-y-13),(x*1.16,-y+18),(x+5,-y-16)],K,BONE,1)
    return art('眼睑',d,465,285)


def make_iris():
    d = circle(0,0,158,RED,K,13)+circle(0,0,136,WINE)
    for i in range(60):
        d += g(path('M0 -138L7 -110L0 -63Z',PINK if i%5==0 else RED),a=i*6)
    d += circle(0,0,86,K)+circle(0,0,75,'#50091c',BONE,3)
    d += g(smallheart(RED),0,4,0,.34)+circle(-73,-76,27,BONE)+circle(-29,-103,11,BONE)
    d += g(star(4,38,9,MINT),97,44,13)
    return art('心形瞳孔',d,324)


def make_drop():
    d = path('M0 -164C-27 -77 -112 -10 -112 57A112 105 0 1 0 112 57C112 -18 33 -80 0 -164Z',LIQUID,K,8)
    d += path('M-38 139C78 163 143 49 40 -48C86 58 35 124 -38 139Z',SILVER)
    d += circle(23,67,21,None,SILVER,5)+circle(1,26,8,SILVER)
    d += path('M-79 62Q-100 33 -27 -52L-58 48Q-68 71 -79 62Z',SILVER)+circle(-69,84,9,SILVER)
    return art('毒滴',d,230,330)


def make_syringe():
    d = rect(-163,-35,238,70,SILVER,K,5,r=3)
    d += rect(-159,20,231,10,BONE)+rect(-156,-16,224,34,LIQUID)
    d += rect(-156,14,224,4,SILVER)+rect(-159,-28,228,6,LIQUID)
    d += path('M75 -27L91 -20V20L75 27Z',K,BONE,3)+rect(91,-10,31,20,RED,K,4)
    d += path('M122 -3H232L221 3H122Z',BONE,K,1.6)
    d += rect(-174,-56,14,112,K,BONE,3,r=4)+path('M94 -5H119',None,BONE,2)
    for i in range(28):
        d += rect(-149+i*8,-33,2.3,15 if i%4==0 else 7,K)
    d += label('NEUROTOXIN',-53,2,132,K,'heavy',track=.05,height=21)+g(cross(K),43,1,sx=.106)
    rod = rect(-226,-13,163,26,BONE,K,5)+rect(-225,2,157,8,PINK)
    rod += rect(-234,-43,17,86,K,BONE,3,r=4)+rect(-77,-33,18,66,K,BONE,2,r=3)
    rod += rect(-214,-3,126,3,K)
    return art('针管',d,470,112),art('活塞',rod,470,112)


def make_vial():
    d = rect(-61,-130,122,294,K,BONE,4,r=52)+rect(-53,-110,106,266,SILVER,r=48)
    d += rect(-47,-92,94,245,LIQUID,r=44)+rect(-33,70,66,71,SILVER,r=30)
    d += circle(5,115,11,None,LIQUID,3)+circle(-13,125,4,LIQUID)
    d += rect(-66,-157,132,61,K,BONE,3,r=9)+rect(-55,-147,110,31,RED)
    for x in range(-50,56,11):
        d += rect(x,-146,4,29,WINE)
    d += rect(-56,-71,112,173,BONE,K,3)+rect(-45,-59,51,147,K)
    d += label('NX / 174',-19,13,121,BONE,'heavy',-90)+label('NEUROTOXIN',27,15,128,K,'mono',-90)
    d += path('M-42 -91V-78M-42 108Q-40 130 -18 139',None,BONE,8)
    return art('试剂管',d,135,330)


def make_capsule():
    d = rect(-216,-92,432,184,K,BONE,6,r=92)+rect(-205,-81,410,162,BONE,r=81)
    d += path('M0 -81H124A81 81 0 0 1 124 81H0Z',RED)
    d += path('M0 42H128Q164 42 194 10Q171 81 124 81H0Z',WINE)
    d += rect(-6,-79,7,158,K)+path('M23 -56H128L157 -45H23Z',BONE)
    d += label('NX',-106,0,111,K,'heavy',track=.05)+g(cross(BONE),97,-3,sx=.28)
    return art('胶囊',d,440,192)


def make_infinite():
    p = 'M0 0C-257 -294 -257 294 0 0C257 -294 257 294 0 0'
    d = path(p,None,K,43)+path(p,None,BONE,33)+path(p,None,RED,26)
    d += path('M-85 72Q-43 53 0 0Q51 -54 78 -69',None,K,42)+path('M-88 73Q-47 56 0 0Q50 -53 80 -70',None,BONE,32)
    d += path('M-88 73Q-47 56 0 0Q50 -53 80 -70',None,RED,26)
    d += g(path('M-20 -26L20 0L-20 26Z',BONE,K,4),61,-58,-39)
    return art('死循环',d,428,230)


def make_net(c=RED):
    d = ''
    def node(j,r):
        return polar(r*(1+.1*sin(7*j)+.09*cos(3*j)), j*360/17+3*cos(j))
    for j in range(17):
        x,y = node(j,255)
        d += path(f'M0 0L{fmt(x)} {fmt(y)}',None,c,2.8)
        for r in [13,25,41,60,85,116,154,200]:
            x1,y1 = node(j,r)
            x2,y2 = node(j+1 if j<16 else 0,r)
            d += path(f'M{fmt(x1)} {fmt(y1)}Q{fmt((x1+x2)*.42)} {fmt((y1+y2)*.42)} {fmt(x2)} {fmt(y2)}',
                      None,c,1.7)
            if (j+r)%7==0:
                d += circle(x1,y1,3,BONE)
    return art('罗网',d,355)


def make_cracks():
    r = random.Random(650)
    d = ''
    for i in range(12):
        a = 30*i+r.uniform(-9,9)
        pts = [(0,0)]+[polar(k,a+r.uniform(-5,5)) for k in (20,38,72,103,149,193,258,298)]
        d += poly(pts,None,K,4,False)+poly(pts,None,BONE,1.9,False)
        for j in (2,3,5):
            x,y = pts[j]
            branches = [(x,y)]+[polar(k,a+16*(j%2 or -1)) for k in (1.3*j*28,1.8*j*28)]
            d += poly(branches,None,BONE,.8,False)
        d += poly([pts[1],pts[3],polar(29,a+13)],MINT,op=.45)
    return art('放射裂缝',d,480,360)


def shard(i):
    pts = [(-129,-107),(141,-100+i*20),(-48+i*24,140)] if i%2 else [(-120,-149),(138,30),(68,142),(-93,73)]
    return art('镜片'+str(i),poly(pts,[BONE,TEAL,WINE,PINK,RED,K,MINT][i],BONE,6)
               +poly([pts[0],pts[1],(8,17)],K,op=.45)+poly([pts[1],pts[2],(-30,15)],BONE,op=.6),275,294)


def make_mask():
    d = path('M-134 -131Q0 -169 134 -131L127 16Q97 130 0 163Q-107 127 -127 16Z',BONE,K,9)
    d += path('M0 -145Q104 -143 130 -130L118 25Q84 126 0 156L30 7Z',PINK)
    d += path('M-113 -45Q-64 -70 -15 -28Q-54 36 -113 -45ZM113 -45Q64 -70 15 -28Q54 36 113 -45Z',K)
    d += path('M-73 50Q0 89 73 50Q4 145 -73 50Z',RED,K,5)
    d += path('M-40 -142L-15 -101L-39 -70L11 -36L-24 17L-8 68L-25 119L3 159',None,K,6)
    d += path('M-15 -101L66 -125M-24 17L-83 46L-112 36',None,K,3)
    return art('伪装',d,280,320)


def make_skull():
    d = path('M-134 -2C-197 -196 200 -196 134 -2Q163 62 65 78L56 132Q0 153 -56 132L-65 78Q-163 62 -134 -2Z',BONE,K,10)
    for s in (-1,1):
        d += g(smallheart(K),s*60,-8,12*s,.317)+g(star(4,19,4,RED),s*59,-11)
        d += rect(s*26-4,98,9,40,K)
    d += path('M0 20L-20 65L0 54L20 65Z',K)+rect(-5,101,10,40,K)
    d += path('M-100 -70Q-63 -132 19 -114L-33 -100Z',PINK)
    return art('毒标',d,310,300)


def make_glass():
    d = rect(-128,-151,256,302,MINT,BONE,5,.34)
    d += path('M-125 1L-125 -47L-40 -148H-2ZM-125 32V70L30 -148H14ZM-49 148L126 -121V-50L-11 148Z',BONE,op=.5)
    d += rect(-123,-146,246,292,None,BONE,2)
    return art('玻璃',d,260,306)


def make_hour():
    d = path('M-102 -133Q-104 -49 -12 0Q-103 55 -102 133H102Q104 49 12 0Q104 -49 102 -133Z',K,BONE,6)
    d += path('M-85 -90H85Q62 -34 0 -7Q-66 -41 -85 -90ZM-89 120Q0 25 89 120Z',RED)
    d += path('M0 -26V80',None,RED,5)
    for y in (-150,132):
        d += rect(-119,y,238,21,RED,K,4)
    d += path('M-74 -118Q-73 -83 -45 -60M-68 96L-47 66',None,BONE,8)
    return art('沙漏',d,240,312)


eye, iris, drop = make_eye(),make_iris(),make_drop()
syringe, rod = make_syringe()
vial,capsule,infinite = make_vial(),make_capsule(),make_infinite()
net,cracks,mask,skull,glass,hour = make_net(),make_cracks(),make_mask(),make_skull(),make_glass(),make_hour()
shards = [shard(i) for i in range(7)]
plusmark = art('十字',cross(BONE,150),300)
spark = art('星芒',star(4,173,31,BONE),346)
heart = make_heart()
badge = art('危险',star(19,172,137,RED)+circle(0,0,119,None,K,6)+g(cross(K),sx=.81),344)
pin = art('定位',circle(0,0,154,BONE,K,10)+circle(0,0,108,RED)+circle(0,0,67,K)+circle(-25,-25,15,BONE),318)
target = reticle(MINT)
paper = grain()
