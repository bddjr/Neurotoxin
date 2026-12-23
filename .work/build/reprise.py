from direction import *


def circuit(c):
    d = ''
    for j in range(12):
        y = j*27-146
        x = 160-abs(y)*.54
        d += path(f'M-240 {y}H{-x}L{-x+39} {y*.65}H{x-39}L{x} {y}H240',None,c,3)
        d += circle(-x+39,y*.65,5,K,c,2)+circle(x-39,y*.65,5,K,c,2)
    return art('信号通路',d,480,360)


def stripes(c):
    return art('扫描线',''.join(rect(-240,k*5-175,480,2,c,op=.5) for k in range(71)),480,360)


def monitor():
    a,b = span(47)
    stock(a,b,RED,K,.66)
    turn('halo',a,b,disc(K),126,156,295,0,(76,114))
    roll(a,b,'shade',circuit(WINE),241,173,547,70,-63,10)
    injector(a,b,lambda u,t:(81+102*out(u*2),112+27*t,354,77-47*u,1),.25)
    roll(a,b,'glint',waves(K),204,277,524,182,-57,23,.72)
    lyric(47,(150,312,175,3,'z'),(0,'Let the',282,50,159,8,'i','R'),
          (.39,'venom',289,123,261,8,'v','U'),(.82,'flow',337,216,199,8,'w','D'))
    a,b = span(49)
    stock(a,b,INK,RED,.44)
    roll(a,b,'halo',circuit(WINE),238,173,575,74,86,0,.87)
    roll(a,b,'orbit',ekg(SCARLET),248,161,644,-157,71,-10)
    move('arc',a,b,art('平线',rect(-239,-3,478,6,RED),478,6),(-269,197,550,-10),(237,151,550,-10),smooth)
    move('unit',a,b,heart,(314,107,152,13),(387,197,8,95),smooth,.14)
    for j,n in enumerate(['174','086','042','013','000']):
        s,e = a+(b-a)*j/5,a+(b-a)*(j+1)/5
        move('sub',s,e,letters(n,'w' if j<2 else 'r'),(363,249,141,0),(372,249,123,0),out)
    lyric(49,(138,311,175,0,'z'),(0,'Your pulse',158,63,246,-8,'r','L'),
          (.35,'sinking',143,131,177,-8,'i','F'),(.84,'low',134,228,181,-8,'c','F'))
    a,b = span(51)
    stock(a,b,INK,RED,.4)
    turn('halo',a,b,ring(GARNET,1),227,187,435,-129,(-97,82),1,.084)
    roll(a,b,'shade',circuit(RED),231,188,561,91,-41,7)
    for k in range(7):
        def signal(u,t,k=k):
            ph = (t+.17*k)*TAU*.85
            return (238+137*sin(ph),108+25*k+25*sin(ph*2),22+8*cos(ph),ph*72,1-into(u))
        add('f'+str(k),a,b,[capsule,drop,pin][k%3],signal,.07)
    move('unit',a,b,brain,(-29,191,196,-42),(132,191,154,26),out,.05)
    move('sub',a,b,heart,(482,213,166,68),(364,185,146,-29),out,.12)
    move('detail',a+.95,b,art('阻断',g(cross(RED,152),a=45),304),(242,180,11,0),(236,175,162,90),out)
    lyric(51,(232,326,183,0,'e'),(0,'Eat up',94,55,135,3,'i','U'),
          (.37,'synaptic',308,65,233,3,'r','R'),(1.29,'control',216,251,275,-8,'b','D'))
    a,b = span(52)
    stock(a,b,GARNET,K,.9)
    move('unit',a,b,brain,(120,181,178,26),(154,244,134,-44,.13),smooth)
    move('sub',a,b,mask,(120,181,209,13,.1),(102,207,202,-18,.69),smooth)
    move('detail',a,b,stripes(INK),(237,182,550,4,.2),(233,179,554,4,1))
    splinter(a,b,131,158,195)
    lyric(52,(342,288,127,-8,'z'),(0,'Psyche',286,99,241,-8,'i','U'),(.47,'fading',298,190,264,-8,'t','F'))
    a,b = span(53)
    stock(a,b,INK,RED,.96)
    roll(a,b,'halo',circuit(WINE),231,162,583,81,-59,0)
    turn('orbit',a,b,ring(MINT),135,176,221,119,(-51,-41))
    move('unit',a,b,skull,(95,147,66,31),(121,189,171,-22),out)
    move('sub',a+.33,b,cracks,(115,142,21,0),(116,170,541,0),out)
    for j in range(6):
        d = rect(-226,0,452,8+j*2,RED)+rect(-178,17,158,3,MINT)
        move('f'+str(j),a+j*.11,b,art('信号损坏',d,452,20),(-213,56+45*j,412,0),(536,51+45*j,390,0),smooth)
    lyric(53,(304,287,127,0,'x'),(0,'System',304,96,237,0,'w','R'),(.38,'failing',310,191,239,0,'s','L'))
    a,b = span(54)
    t = cue(54,2)
    stock(a,t,INK)
    move('arc',a,t,ekg(RED),(193,172,334,0,.9),(296,181,592,0,.23))
    move('unit',a,t,drop,(100,61,22,-30),(123,199,110,0),smooth)
    sing(54,0,'Your',267,96,114,0,'q','R',until=t)
    sing(54,1,'remedy',301,188,261,0,'c','D',until=t)
    translate(54,(230,306,237,0,'x'),t)
    spoke.add(54)
    shutter(t,RED,8)
    stock(t,b,BONE,K,.43)
    turn('halo',t,b,speed(RED),237,176,510,-68,(-106,84),.89,.083)
    turn('shade',t,b,disc(K),238,175,303,0,(63,51),1,.097)
    floatin('unit',t,b,skull,233,171,226,-6,(72,32),53,.089)
    sung_title(54,('Neuro',167,86,258,-16,'c',1),('toxin',307,245,244,-16,'c',1))
    say('trans',t+.2,b,'神经毒剂',109,288,120,-16,'x','D')


def coda():
    a,b = ringing(57,1),span(58)[1]
    stock(a,b,RED,K,.72)
    lookat(a,b,233,171,321,-17,90,53,2.15)
    roll(a,b,'glint',stripes(INK),229,175,586,126,67,0,.81)
    move('arc',a,b,cracks,(110,105,139,-16),(325,192,562,16),smooth)
    lyric(58,(119,315,154,-6,'e','cut'),(0,'Vision',155,73,235,-10,'v','U'),(.48,'is flickering',281,238,292,-10,'w','R'))
    a,b = span(59)
    stock(a,b,INK,RED,.52)
    turn('halo',a,b,ring(WINE,1),169,191,346,150,(-67,91),1,.05)
    move('unit',a,b,mask,(119,77,161,-18),(165,330,96,158),smooth)
    move('detail',a,b,tide(WINE),(223,484,595,-14),(236,154,616,9),smooth)
    for j in range(6):
        move('f'+str(j),a+.15*j,b,shards[j],(46+60*j,49,46,0),(140+47*j,343,12,239),into)
    lyric(59,(334,314,218,-5,'e'),(0,'Sinking',307,70,236,-8,'r','F'),
          (.4,'until you',311,129,167,-8,'i','F'),(.82,"don't feel",292,181,197,-8,'a','F'),
          (1.21,'a thing',286,242,223,-8,'t','F'),(1.73,'oh',116,260,86,-8,'i','F'))
    a,b = span(60)
    stock(a,b,INK,WINE,.81)
    turn('halo',a,b,ring(RED,2),338,169,300,211,(-63,75),1,.075)
    move('unit',a,b,heart,(346,138,161,-10),(337,241,118,54),smooth,.15)
    orbiting(a,b,337,177,116,103,6,[vial,spark,drop],1.28,37,20)
    roll(a,b,'glint',waves(RED),219,217,558,-86,157,16,.54)
    lyric(60,(129,320,189,-8,'x'),(0,'Relax',143,86,206,-9,'i','L'),
          (.72,'and just',110,154,139,-9,'a','R'),(1.27,'let it',113,201,97,-9,'m','U'),
          (1.63,'flow',199,243,197,-9,'c','D'))
    a,b = span(61)
    stock(a,b,GARNET,INK,.84)
    tunnel(a,b,2)
    add('unit',a,b,lungs,lambda u,t:(125+49*u,166+25*sin(5*t),166+45*sin(6*u),-17+35*u,1),.069)
    roll(a,b,'glint',ekg(MINT),224,149,585,199,-106,-16,.8)
    lyric(61,(315,313,217,6,'z'),(0,'Breathe',296,62,213,7,'c','R'),
          (.55,'me in',331,131,141,7,'i','U'),(.99,"and you'll",338,179,153,7,'a','L'),
          (1.48,'know',317,245,205,7,'t','T'))
