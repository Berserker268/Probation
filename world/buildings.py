"""Building facades, entrances and roof profiles."""
from config import CREAM, GLASS, STONE
from config import INK
from math import cos, sin, sqrt, tau
from world.geometry import box, face, roof, tile
from world.layout import PALETTES


def residence_front(campus, x,y,w,d,levels,cap):
    # The long walls face the arrival walk, with a band of framed study windows.
    u = x-w/2 if x>0 else x+w/2
    side = -1 if x>0 else 1
    for floor in range(levels):
        z = 10+39*floor
        box(campus, u+side*3,y,z,8,d,4,CREAM)
        for k in (-2,-1,0,1,2):
            v = y+k*45
            def panel(campus, width,low,high,material):
                a,b = v-side*width/2,v+side*width/2
                face(campus, material,(u,a,z+low),(u,b,z+low),(u,b,z+high),(u,a,z+high))
            def reflection(a,b,k,base=z):
                t = (k-base-10)/20
                return .16+.50*t,.28+.51*t,.38+.54*t
            panel(campus, 33,8,33,INK)
            panel(campus, 29,10,30,reflection)
            if not campus.distant:
                panel(campus, 2,10,30,0x943b32 if x<0 else CREAM)
            panel(campus, 35,6,9,CREAM)
        if x > 0:
            v = y+(-45 if floor%2 else 45)
            box(campus, u+side*8,v,z,16,84,4,cap)
            box(campus, u+side*15,v,z+4,3,84,10,0x608690)
            box(campus, u+side*15,v,z+14,4,86,2,CREAM)
        else:
            for dy in (-67,67):
                box(campus, u+side*6,y+dy,z,11,5,39,0x713f32)
    for k in (-1,1):
        v = y+k*(d/2-9)
        box(campus, u+side*8,v,0,17,15,130,cap)
        box(campus, u+side*17,v,0,2,9,130,CREAM)


def panel(campus, x,y,z,width,height,color):
    """South-facing trim or glazing flush with the facade."""
    l,r = x-width/2,x+width/2
    face(campus, color,(l,y,z),(r,y,z),(r,y,z+height),(l,y,z+height))


def arch(campus, x,y,z,width,rise,color):
    def rim(j):
        a = j*tau/20
        return x+width*.5*cos(a),y,z+rise*sin(a)
    for i in range(10):
        face(campus, color,(x,y,z),rim(i),rim(i+1),(x,y,z))


def gable(campus, x,y,z,width,depth,rise,wall,cap):
    l,r = x-width/2,x+width/2
    f,b = y-depth/2,y+depth/2
    apex,rear = (x,f,z+rise),(x,b,z+rise)
    face(campus, wall,(l,f,z),(r,f,z),apex,apex)
    face(campus, wall,(r,b,z),(l,b,z),rear,rear,.74)
    face(campus, cap,(l,f,z),apex,rear,(l,b,z))
    face(campus, cap,apex,(r,f,z),(r,b,z),rear,.7)
    face(campus, cap,(l,f,z),(l,b,z),(r,b,z),(r,f,z),.7)


def roofline(campus, name,spec,z,wall,cap,trim):
    """Keep the main silhouette in both the near and distant scene."""
    x,y,w,d = spec.x,spec.y,spec.width,spec.depth
    _,front = spec.entrance
    if name == "academic":
        roof(campus, x,y,z,w+12,d+12,cap,25)
        for side in (-1,1):
            u = x+side*(w/2-43)
            box(campus, u,front+37,z,86,84,17,wall)
            roof(campus, u,front+37,z+17,96,94,cap,38)
            if not campus.distant:
                for dx in (-21,0,21):
                    panel(campus, u+dx,front-5,z+2,11,12,INK)
    elif name == "faculty":
        # Set-back glazed meeting room and planted terrace.
        box(campus, x,y,z,w+6,d+6,5,cap)
        box(campus, x-42,y+8,z+5,180,120,26,0x45667a)
        box(campus, x-42,y+8,z+31,192,132,6,trim)
        if not campus.distant:
            for dx in range(-126,44,21):
                panel(campus, x+dx,y-52,z+8,4,23,trim)
            box(campus, x+101,front+19,z+5,80,17,12,0x4e854f)
    elif name == "exam":
        # Barrel vault with skylight strips.
        f,b = front-5,y+d/2+5
        face(campus, cap,(x-w/2-5,f,z),(x-w/2-5,b,z),(x+w/2+5,b,z),(x+w/2+5,f,z))
        def edge(i,v):
            a = tau*i/32
            return x+(w/2+5)*cos(a),v,z+52*sin(a)
        for i in range(16):
            color = 0x9cced8 if i in (4,7,8,11) else cap
            face(campus, color,edge(i,f),edge(i,b),edge(i+1,b),edge(i+1,f),.78+.21*sin(i*tau/32))
            face(campus, wall,(x,f,z),edge(i,f),edge(i+1,f),(x,f,z))
            face(campus, wall,(x,b,z),edge(i+1,b),edge(i,b),(x,b,z),.75)
        arch(campus, x,f,z,130,37,trim)
        arch(campus, x,f,z,116,32,INK)
        for dx in (-40,-20,0,20,40):
            panel(campus, x+dx,f,z,3,31*sqrt(1-(dx/58)**2),trim)
    elif name == "library":
        box(campus, x,y,z,w+6,d+6,7,cap)
        gable(campus, x,front+32,z+7,w+9,110,44,trim,cap)
        gable(campus, x,front+31,z+9,w-34,110,35,cap,cap)
        for i,color in enumerate((0xef735b,0xffcd50,0x4cc9ad)):
            u = x+30*(i-1)
            box(campus, u,y+46,z+7,27,70,12,color)
            if not campus.distant:
                for dy in (21,71):
                    tile(campus, u,y+dy,27,4,CREAM,z+19)
    elif name == "cafe":
        roof(campus, x,y,z,w+16,d+16,cap,28)
        box(campus, x+92,y+8,z,22,24,50,0x98523f)
        box(campus, x+92,y+8,z+50,29,30,5,INK)
        gable(campus, x,front+6,z,96,32,22,trim,cap)
    elif name == "cedar":
        roof(campus, x,y,z,w+10,d+8,cap,22)
        for dx in (-66,66):
            gable(campus, x+dx,y,z,109,d+16,50,wall,cap)
            if not campus.distant:
                panel(campus, x+dx,front-8,z+2,24,20,trim)
                panel(campus, x+dx,front-8,z+4,18,16,INK)
                panel(campus, x+dx,front-8,z+4,2,16,trim)
        box(campus, x-78,y+68,z+22,17,19,46,0x944636)
    else:  # Nikunjo Hall
        box(campus, x,y,z,w+10,d+10,5,cap)
        box(campus, x+32,y+20,z+5,w-96,d-74,28,wall)
        box(campus, x+32,y+20,z+33,w-78,d-60,6,cap)
        panel(campus, x+32,front+57,z+10,112,17,0x44637b)
        if not campus.distant:
            for dx in range(-18,90,18):
                panel(campus, x+dx,front+57,z+10,3,17,trim)


def front_window(campus, name,x,y,z,trim,cap):
    """Layer frame and glass on the wall, preserving the projecting sill."""
    def glass(u,v,k):
        t = (k-z)/25
        return .17+.51*t,.31+.49*t,.42+.49*t
    if name == "library":
        arch(campus, x,y,z+17,25,9,trim)
        arch(campus, x,y,z+17,21,7,glass)
    width = {"cafe":31,"faculty":29,"exam":19}.get(name,24)
    h = 17 if name=="library" else 24
    panel(campus, x,y,z,width,h,INK)
    panel(campus, x,y,z+2,width-4,h-3,glass)
    if campus.distant:
        return
    face(campus, 0xa3c1ce,(x-9,y,z+6),(x-9,y,z+3),(x+9,y,z+h-5),(x+9,y,z+h-2))
    panel(campus, x,y,z+2,2,h-3,trim if name!="cafe" else cap)
    panel(campus, x,y,z+h-6,width,2,cap)
    box(campus, x,y-2,z-2,width+3,5,3,trim)
    if name=="cedar":
        for side in (-1,1):
            panel(campus, x+side*14,y,z,4,h,cap)


def building(campus, name, spec):
    x,y,w,d,levels = spec.x,spec.y,spec.width,spec.depth,spec.floors
    wall,cap,trim = PALETTES[name]
    _,front = spec.entrance
    height = 10+levels*39
    box(campus, x,y,0,w+6,d+6,10,STONE)
    box(campus, x,y,10,w,d,height-10,wall)
    box(campus, x,y,height,w+12,d+12,6,trim)
    roofline(campus, name,spec,height+6,wall,cap,trim)
    # Wing piers and recessed bands give each frontage a readable silhouette.
    # A dark plinth, bright lintels and repeated vertical trim unify the wings.
    box(campus, x,front-2,9,w,4,7,cap)
    for side in (-1,1):
        u = x+side*(w/2-6)
        box(campus, u,front-3,8,14,12,height-8,trim)
        box(campus, u,front-10,10,7,3,height-12,cap)
        if name=="exam":
            box(campus, x+side*53,front-18,8,14,34,height+13,cap)
            box(campus, x+side*53,front-36,19,6,2,height-16,trim)
        if name=="faculty":
            for level in (1,2):
                u = x+side*84
                z = level*39+10
                box(campus, u,front-14,z,108,29,4,CREAM)
                box(campus, u,front-28,z+15,108,3,3,cap)
                for j in range(8):
                    box(campus, u-49+j*14,front-28,z+4,2,2,12,cap)
    if name=="exam":
        box(campus, x,front-24,height+3,132,48,10,trim)
        roof(campus, x,front-24,height+13,138,52,cap,23)
    if name in ("cedar","maple"):
        residence_front(campus, x,y,w,d,levels,cap)
    for floor in range(levels):
        z = 10+floor*39
        box(campus, x,front-1,z,w,3,4,trim)
        for sign in (-1,1):
            bays = 5 if name=="academic" else 3
            for i in range(bays):
                u = x+sign*(44+i*(w/2-64)/(bays-1))
                front_window(campus, name,u,front,z+9,trim,cap)
    # Repeat windows along both return walls and the rear facade.
    for floor in range(levels):
        z = 20+39*floor
        for side in (() if name in ("cedar","maple") else (-1,1)):
            u = x+side*w/2
            for offset in (-.32,0,.32):
                v = y+d*offset
                if campus.distant:
                    a,b = v-side*14,v+side*14
                    face(campus, INK,(u,a,z),(u,b,z),(u,b,z+22),(u,a,z+22))
                    a,b = v-side*11,v+side*11
                    face(campus, GLASS,(u,a,z+3),(u,b,z+3),(u,b,z+19),(u,a,z+19))
                    continue
                box(campus, u,v,z,4,28,22,INK)
                box(campus, u+side*2,v,z+3,2,22,16,GLASS)
        for i in range(7):
            if campus.distant:
                u,v = x+(i-3)*w/8,y+d/2
                for half,low,high,color in ((11.5,0,22,INK),(9,3,19,GLASS)):
                    face(campus, color,(u+half,v,z+low),(u-half,v,z+low),
                         (u-half,v,z+high),(u+half,v,z+high))
                continue
            box(campus, x+(i-3)*w/8,y+d/2,z,23,4,22,INK)
            box(campus, x+(i-3)*w/8,y+d/2+2,z+3,18,2,16,GLASS)
    if name == "library":
        for dx in (-141,-86,-32,32,86,141):
            box(campus, x+dx,front-10,8,10,16,height-8,trim)
        box(campus, x,front-10,height-6,w,20,7,trim)
    if name == "academic":
        for side in (-1,1):
            for i in range(4):
                u = x+side*(65+i*43)
                box(campus, u,front-6,9,7,11,height-8,trim)
                box(campus, u,front-12,16,3,2,height-22,0xb66250)
            box(campus, x+side*66,front-21,0,12,21,62,trim)
        box(campus, x,front-18,58,156,41,7,cap)
        box(campus, x,front-39,60,156,3,3,0xffc673)
        for dx in (-47,47):
            box(campus, x+dx,front-21,56,24,9,2,0xfff9de)
    box(campus, x,front-4,10,50,8,36,trim)
    for dx in (-10,10):
        box(campus, x+dx,front-9,10,19,4,31,INK)
        box(campus, x+dx,front-12,19,15,2,19,GLASS)
        box(campus, x+dx*.35,front-14,20,2,2,9,0xf6b449)
    for i in range(3):
        box(campus, x,front-16-i*8,0,64+6*i,8,10-i*3,CREAM)
    if name == "cafe":
        for i in range(15):
            u = x+(i-7)*19
            color = cap if i%2 else CREAM
            face(campus, color,(u-9.5,front-35,38),(u+9.5,front-35,38),
                 (u+9.5,front,49),(u-9.5,front,49))
            face(campus, color,(u-9.5,front,49),(u+9.5,front,49),
                 (u+9.5,front-35,38),(u-9.5,front-35,38),.65)
            box(campus, u,front-34,33,19,3,5,color)
    else:
        box(campus, x,front-16,44,66,31,6,cap)
    if name == "academic":
        box(campus, x,front+31,50,60,65,113,wall)
        # Project the dial beyond the cornice and close its rim back to the tower.
        v,back = front-8,front-1.5
        for radius,color in ((23,INK),(20,CREAM)):
            for i in range(24):
                a,b = i*tau/48,(i+1)*tau/48
                left,right = x-radius*cos(a),x-radius*cos(b)
                h,k = radius*sin(a),radius*sin(b)
                face(campus, color,(left,v,132-h),(right,v,132-k),
                     (right,v,132+k),(left,v,132+h))
                if color == INK:
                    face(campus, INK,(left,v,132+h),(right,v,132+k),
                         (right,back,132+k),(left,back,132+h),.9)
                    face(campus, INK,(left,v,132-h),(left,back,132-h),
                         (right,back,132-k),(right,v,132-k),.7)
        for i in range(12):
            a = i*tau/12
            u,z = x+16*cos(a),132+16*sin(a)
            panel(campus, u,v,z-1,2,2,INK)
        panel(campus, x,v,130,3,14,INK)
        panel(campus, x+5,v,130,12,3,INK)
        roof(campus, x,front+31,163,72,76,cap,31)
        box(campus, x,front+31,194,3,3,34,INK)
        box(campus, x+16,front+31,211,30,3,16,0xff5252)
