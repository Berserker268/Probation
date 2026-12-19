"""Compact student turntable proportions, with the neck anchored under the head."""
from math import cos, sin, tau
from graphics.palette import INK, PAPER

SOLE = 94
WAIST = 126
SHORTS = 0x354356
LEATHER = 0x804638
GOLD = 0xf1ba53


def legs(m,skin):
    m.part = "legs"
    for side in (-1,1):
        # A little stagger keeps both shoes visible when turning.
        x = side*10.2
        y = side*1.7
        m.loft(skin,[(z,side*u,v,w,d) for z,u,v,w,d in (
            (103,10.2,y,3.45,3.6),(108,9.7,y+.5,3.9,4),
            (112,8.8,y+1.2,4.1,4.3),(116,7.5,y*.7,4.4,4.6),
            (121,6,0,4.8,5.2))])
        # Give each stripe its own band so two surfaces never overlap.
        for low,high,cloth in ((100,104,PAPER),(104,104.7,INK),
                               (104.7,105.5,PAPER),(105.5,106.2,INK),(106.2,107,PAPER)):
            m.loft(cloth,[(z,x,y,4.17,4.35) for z in (low,high)])
        toe = x+side*1.1
        m.loft(0x422e32,[(SOLE,toe,y+2,5,7.2),(95.4,toe,y+2,5.5,7.8)])
        m.loft(LEATHER,[(95.4,toe,y+2,5.5,7.8),(97.5,toe,y+2,5.45,7.7),
                         (98.7,toe,y+1.5,5.1,6.9),(100.5,x,y,4.55,5.1),
                         (101.7,x,y,4.45,4.75)])
        for z in (99,100):
            m.ellipsoid(0xdaa976,x+side*.55,y+8-(z-99)*1.6,z,2.3,.4,.37,8)
        m.loft(SHORTS,[(115,side*7.65,.6,6.5,6.5),(117,side*7.4,.5,6.55,6.6),
                       (124,side*5.4,0,6.25,7.2),(128,side*5,0,5.9,7)])
        m.flush()


def arm(m,side,skin,jacket):
    # Cross sections perpendicular to the upper arm, descending outwards.
    last = None
    for distance,radius,material in (
            (-4,.1,jacket),(-3,3.7,jacket),(0,5.45,jacket),(8,5.65,jacket),
            (9,5.7,PAPER),(10,5.75,jacket),(11,5.8,INK),(11.1,3.7,INK),
            (14,3.8,skin),(18,3.3,skin),(21,3,skin)):
        ring = []
        for i in range(20):
            a = tau*i/20
            x = side*(10+.8*distance+.6*radius*sin(a))
            z = 143-.6*distance+.8*radius*sin(a)
            y = radius*cos(a)+max(0,distance-12)*.19
            ring.append((x,y,z,.85+.18*cos(a)+.16*sin(a)))
        if last:
            for i in range(20):
                a = tau*(i-.5)/20
                m.quad(material,(last[i-1],last[i],ring[i],ring[i-1]),
                       (side*.6*sin(a),cos(a)))
        last = ring
    # Soft palm, curled thumb and three tapered fingertips.
    m.ellipsoid(skin,side*27.6,2.2,129.5,4.45,3.75,4.35)
    for index,length in enumerate((3.25,4.15,3.05)):
        x = 25.55+index*2.7
        m.loft(skin,[(129,side*x,2.6,1.72,2.55),
                     (127,side*x,2.8,1.57,2.45),
                     (129-length,side*(x+.5),3,1.34,1.8),
                     (128.35-length,side*(x+.55),3.1,1.03,1.36),
                     (127.94-length,side*(x+.6),3.1,.18,.23)],12)
    m.ellipsoid(skin,side*24.4,4.45,128.9,2.05,2.05,2.65,12)


def uniform(m,jacket,male):
    shoulder = 13.5 if male else 12.7
    m.loft(jacket,[(125,0,0,10.8,7.6),(130,0,0,11.2,8),
                   (139,0,0,shoulder,8.9),(144,0,0,shoulder,8.6),
                   (147,0,0,10.8,7.4),(149,0,0,5,5)])
    m.loft(INK,[(124,0,0,11.45,7.95),(126.5,0,0,11.45,7.95)])
    m.flush()
    m.patch(GOLD,[(-2,8,123.8),(2,8,123.8),(2,8,126.8),(-2,8,126.8)])
    for side in (-1,1):
        m.patch(PAPER,[(0,8,147),(side*5,6,148),(side*2.8,8.8,142),(0,9,144)])
    m.patch(INK,[(-.9,9,145),(.9,9,145),(1.6,9,133),(0,9,131)])
    m.patch(INK,[(-.9,9,145),(0,9,131),(-1.6,9,133),(-.9,9,145)])
    for x,z,w,h in ((-8,134,1,6),(-8,139,4,1),(-8,136.5,4,1),(-5,137,1,2.6)):
        m.patch(GOLD,[(x,8,z),(x+w,8,z),(x+w,8,z+h),(x,8,z+h)])
    m.flush()


def body(m,skin,jacket,male,full):
    if full:
        legs(m,skin)
    m.part = "torso"
    m.loft(skin,[(146,0,0,4.8,4.8),(154,0,0,4.4,4.5)])
    m.flush()
    for side in (-1,1):
        m.part = "left_arm" if side<0 else "right_arm"
        arm(m,side,skin,jacket)
        m.flush()
    m.part = "torso"
    uniform(m,jacket,male)
