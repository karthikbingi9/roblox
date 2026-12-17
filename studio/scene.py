"""Y up, actors face +Z. Dimensions in stage units."""
from math import sin,cos,pi
from . import gl
from .gl import box as B, joint as J
def P(): gl.pop()

ink,white,lemon=0x201932,0xfff9ea,0xffc22e
places='school bedroom house neighborhood street park playground mall restaurant hospital beach forest fantasy'.split()

def tree(x,z,h):
    B(x,h/2,z,.36,h,.36,0x97442e)
    for i in range(3):
        B(x+.55*sin(i*4),h+i*.62,z,2.1-i*.32,1.7,1.8,[0x148465,0x4fc957,0xaddc48][i],.72)

def stage(place,t):
    outside=place in 'neighborhood street park playground beach forest fantasy'.split()
    floor=0xfabe75 if not outside else (0xffdc98 if place=='beach' else 0x7bce86)
    if place in ('street','mall','hospital'): floor=0xb0cada
    B(0,-.12,0,32,.23,30,floor)
    for i in range(-7,8):
        B(i*1.5,-.003,0,.014,.004,22,0xa89072)
        B(0,-.003,i*1.5,24,.004,.014,0xa89072)
    if outside:
        for i in range(-4,5):
            x=i*3
            B(x+t*.03,5+i%3,-14,3,1,1,white,.8)
            if place=='beach':
                B(0,.02,-8,30,.05,10,0x23bcd9)
                B(x,.07,-4+i%3+.2*sin(t+i),1.7,.03,.18,white)
            elif place in ('street','neighborhood','fantasy'):
                h=3+(i*5)%4
                B(x,h/2,-8,2.93,h,3,[0xfe856e,0xffd151,0x9971ea][i%3])
                for a in [-.65,.65]:
                    for b in range(1,h):
                        B(x+a,b,-6.46,.63,.68,.1,0x355386 if i%2 else white)
            else: tree(x,-7,2+i%3)
        for s in (-1,1):
            tree(s*3.1,-3.6,2.6)
            if place in ('beach','playground','park'):
                B(s*2,.98,-2,.09,2,.1,white)
                B(s*2,2,-2,2,.38,1.6,0xf45150,.65)
        if place=='fantasy':
            for i in range(17):
                B(3*sin(i),2+sin(t+i*5),-2,.13,.2,.13,lemon,.25,t*60)
    else:
        wall={'school':0x238a83,'restaurant':0xc04a46,'bedroom':0x8874cf,'hospital':0x40bdd0,'mall':0x3669ac}.get(place,0xd58457)
        B(0,4,-4,23,9,.3,wall)
        for y in (.2,1,4.6):
            B(0,y,-3.8,23,.12,.13,0xffd19b)
        for x in (-4.6,-2.6,2.6,4.6):
            B(x,2.8,-3.77,1.85,3,.15,white)
            B(x,2.8,-3.65,1.63,2.8,.14,0x83dfff)
            for y in (2.1,3.5): B(x,y,-3.56,1.65,.065,.06,white)
            B(x,2.8,-3.56,.07,2.8,.07,white)
        B(0,2.7,-3.65,3.1,2.2,.2,0xe19750,.16)
        B(0,2.7,-3.53,2.92,2,.1,0x174553 if place=='school' else 0xffe6b2)
        if place=='school':
            for i in range(4):
                for j in range(3):
                    B(-1+i*.45,3.16-j*.28,-3.46,.28,.05,.04,white,rz=12*sin(i+j))
            B(.93,2.84,-3.45,.72,.72,.06,white,.99)
            for a in [0,115]: B(.93,2.9,-3.4,.045,.29,.05,ink,rz=a)
        elif place=='hospital':
            for a in (0,90): B(0,2.7,-3.4,1.2,.34,.1,0xf03143,rz=a)
        else:
            for i in range(5):
                B(-1+i*.5,2.65,-3.42,.46,1.35,.11,[wall,lemon,0x299eac][i%3],.4,10*i-20)
        for i in (-1,1):
            x=2*i
            B(x,1,-2.3,2.1,.16,1,0xeb9849,.2)
            for d in [-.8,.8]: B(x+d,.48,-2.3,.14,.96,.72,ink)
            for j in range(4):
                B(x,1.16+j*.14,-2.3,.7,.13,.53,[lemon,white,wall,0xfa6243][j])
            if place in ('bedroom','house'):
                B(x,.56,-1.7,2.4,.82,1.3,0xff7260,.45)
                B(x,1,-1.7,.85,.41,.61,white,.6)
            if place=='restaurant':
                B(x,2,-2.3,1,.23,1,lemon,.95)
                B(x,1.83,-2.3,.1,.33,.1,white)
    if place=='restaurant':
        for i in range(-6,7):
            B(.62*i,4.45,-3.2,.62,.72,.7,white if i%2 else 0xf45150,.3)
        for x in (-1.65,1.65):
            B(x,3.97,-2.48,.046,1.6,.05,ink)
            B(x,3.22,-2.48,.76,.39,.62,lemon,.46)
            B(x,3.03,-2.48,.37,.22,.34,white,.72)
    if place=='bedroom':
        for i in range(-8,9):
            B(.45*i,3.84+.006*i*i,-3.29,.16,.2,.12,[lemon,white,0xff7186][i%3],.76)
    if place=='fantasy':
        for x in (-1.9,1.9):
            B(x,2,-5,1.45,4,1.2,0x7364ce)
            for j in range(5): B(x,4+.24*j,-5,1.8-j*.32,.29,1.8-j*.32,0xc94e89)
            B(x,3.27,-4.36,.48,.84,.14,lemon,.4)
    if place=='beach':
        for x in (-2.5,2.5):
            for j in range(5): B(x,.29+j*.56,-2,.17,.56,.17,white if j%2 else 0xff6449)
            B(x,2.62,-2,.94,.45,.09,lemon,rz=6*sin(t*4))
    for s in (-1,1):
        B(s*1.01,.004,0,1.23,.012,.78,0x856350 if not outside else 0x598064,.99)

def actor(profile,s,t,u,active,mood,action,mouth,prop,shape=(1,1),listen=0):
    role,voice,pitch,skin,hair,coat,style,size,energy=profile
    skin,hair,coat=[int(c,16) for c in (skin,hair,coat)]
    beat=sin(pi*u)**2
    wave=sin(t*6+s)
    shock=mood=='shock'
    jump=.57*max(0,1-((u-.35)/.24)**2) if action=='jump' else 0
    sit=.38*beat if action=='sit' else 0
    travel=action in ('walk','run')
    stride=2 if action=='walk' else 4
    x=1.01*s
    if travel: x+=s*.46*(1-cos(2*pi*u))
    J(x,jump,0,ry=-s*(13+beat*(19 if action=='turn' else 4)))
    gl.scale(size,size,size)
    if sit: B(0,.29,-.28,.96,.56,.75,0x7f4e36,.18)
    for k in (-1,1):
        step=2*pi*stride*u+(pi if k==1 else 0)
        lift=.23*max(0,sin(step)) if travel else 0
        J(k*.235,.965-sit,0)
        dz=.26*sin(step) if travel else 0
        B(0,-.4+lift*.5,dz*.5+sit*.5,.43,.8-lift-sit,.44,0x253454,.18)
        B(0,-.85+lift+sit,.06+dz+sit,.46,.22,.65,coat,.28)
        B(0,-.924+lift+sit,.06+dz+sit,.47,.082,.67,white,.2)
        P()
    emphasis=mouth*beat if active else listen
    J(0,.94-sit,0,rx=3*wave+4*emphasis,rz=energy*(1.6*wave+s*beat*3)+s*listen*4)
    B(0,.5,0,.99,1.09,.63,coat,.26)
    B(0,.1,0,1.015,.12,.655,ink,.2)
    B(0,.95,-.16,1.12,.36,.74,coat,.48)
    for k in (-1,1):
        B(.145*k,.78,.33,.032,.31,.04,white,rz=7*k)
        B(.135*k,.36,.32,.32,.13,.045,lemon,rz=30*k)
        for j in range(3): B(.29*k+j*.05,.19,.339,.019,.05,.02,white)
        gest=active and (k==-s or shock or action=='shrug')
        swing=beat*(70 if action in ('wave','point') or shock else 35)+wave*8+emphasis*11 if gest else 3*wave
        spread=32*beat if action=='shrug' else 0
        J(.59*k,.86,0,-12-swing,0,k*(9+spread+swing*.1))
        B(0,-.31,0,.4,.78,.51,coat,.24)
        B(0,-.59,0,.426,.09,.535,white,.19)
        J(0,-.67,0,-12-(50 if spread else 18)*beat)
        B(0,-.116,0,.37,.37,.4,skin,.32)
        if k==s and prop:
            B(0,-.18,.29,.42,.53,.17,ink,.24)
            B(0,-.18,.39,.35,.42,.05,lemon)
            B(0,-.15,.43,.22,.1,.04,coat)
        P()
        P()
    J(0,1.06+.025*sin(t*4),0,(-10 if shock else 4)*beat+wave*(4 if active else 2)-listen*9,s*(12 if active else -6)+s*6*listen,s*beat*(13 if mood=='doubt' else -4))
    B(0,.55,0,1.29,1.14,1.09,skin,.31)
    B(0,1,-.12,1.43,.55,1.18,hair,.38)
    for k in (-1,1):
        B(k*.65,.48,0,.19,.29,.22,skin,.48)
        B(k*.6,.86,-.09,.21,.51+style*.13,.95,hair,.35)
        if style==3: B(k*.68,.69,-.53,.52,1.12,.52,hair,.68)
    for i in range(7):
        B((i-3)*.188,1.13+.07*sin(i+style),.41,.35,.46+.14*cos(i*2+style),.46,hair,.49,25*sin(style+1)+12*i-35)
    if style==2:
        B(0,1.32,0,1.52,.43,1.39,coat,.48)
        B(0,1.17,.67,1.54,.13,.74,lemon,.37)
    if style==1:
        B(0,.57,.596,.13,.041,.042,ink)
        for k in (-1,1):
            for d in (-1,1):
                B(k*.263,.575+d*.17,.609,.425,.038,.045,ink,.24)
                B(k*.263+d*.2,.575,.609,.038,.345,.045,ink,.24)
    blink=max(.08,min(1,abs((t+s*.7)%(3.1+style*.23)-.12)*12))
    gaze=s*(.012 if active else .038)+.012*sin(t*2.3)

    for k in (-1,1):
        x=k*.263
        B(x,.55,.546,.24 if shock else .17,(.32 if shock else .25)*blink,.058,white,.72)
        B(x-gaze,.54,.576,.137,.218*blink,.052,ink,.68)
        if blink==1: B(x-gaze-.026,.594,.606,.05,.05,.018,white,.86)
        B(x,.765+shock*.06+(.08*k if mood=='doubt' else 0),.55,.25,.058,.059,hair,.39,k*(22 if mood=='angry' else -12))
        B(k*.41,.358,.551,.15,.043,.026,0xef7867,.58)
    m=mouth if active else 0
    width,opening=shape if active else (1.,1.)
    m=min(1,m*opening)
    B(0,.26,.556,(.2 if shock else .285)*width,.042+.22*m+.035*shock,.057,ink,.62,6*s if mood=='doubt' else 0)
    if mood=='happy' and m<.28:
        for k in (-1,1): B(.128*k*width,.282,.566,.081,.04,.05,ink,.38,k*36)
    if m>.52: B(0,.257+.082*m,.591,.174*width,.036,.024,white,.32)
    if m>.29: B(0,.26-.073*m,.59,.115,.069*m,.02,0xff6781,.55)
    P()
    P()
    P()

def frame(board,cast,place,t,w,h):
    line=next((a for a in board if t<a['end']),board[-1])
    u=max(0,min(1,(t-line['start'])/(line['end']-line['start'])))
    s=line['side']
    shot=line['shot']
    stop=line.get('stop',line['end']-.18)
    reaction=t>=stop and shot=='reaction' and line['end']-stop>=.32
    ease=u*u*(3-2*u)
    target=-s if reaction else s
    wide=shot=='wide'
    cam=0 if wide else target*(1.07 if shot in ('close','reaction','zoom') else .87)
    distance=(8.55 if wide else 4.32 if shot in ('close','reaction','zoom') else 4.98)
    distance*=max(1,.56*h/w)
    distance-=(1-(1-min(1,u*2))**3)*.34 if shot=='zoom' else ease*.18
    if w>h: distance+=.72
    gl.clear(16640)
    gl.identity()
    gl.move(.045*sin(t*73)*max(0,1-u*6) if shot=='zoom' else 0,0,-distance)
    gl.rotate(4,1,0,0)
    gl.rotate((-18*s if shot=='shoulder' else 4*sin(t*1.3)),0,1,0)
    gl.move(-cam,-(1.9 if wide else 2.52),0)
    stage(place,t)
    idx=int((t-line['start'])*50) if line['start']<=t<stop else -1
    amp=line['mouth']
    for k in [-1,1]:
        active=s==k
        actor(cast[(k+1)//2],k,t,u,active,line['emotion'] if active else ('shock' if reaction else 'doubt'),
              line['action'] if active else 'idle',amp[idx] if 0<=idx<len(amp) else 0, k==-1 and any('phone' in l.get('text','').lower() for l in board),
              line['visemes'][idx] if 'visemes' in line and 0<=idx<len(amp) else (1,1),
              0 if active else max(0,1-abs(t-stop-.12)/.34))
    return gl.pixels(w,h)
