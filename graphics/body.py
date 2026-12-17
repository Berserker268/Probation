"""Relaxed standing pose in the campus varsity uniform."""
from graphics.palette import PAPER


def legs(m,male):
    for s in (-1,1):
        # One sneaker is set slightly forward, with knees above the instep.
        ankle = 11.6 if male else 9.4
        forward = 2.6*s
        hip = 8.2 if male else 9.1
        rows = [
            (7,ankle,forward,5,5.4),(12,ankle,forward,5.5,5.6),
            (17,ankle,forward-.3,5.2,5.2),(30,ankle-.6,forward-1.3,6.25,6.7),
            (42,10,forward+.4,5.8,6),(48,10,forward+1.3,6,6.5),
            (54,9.7,forward+.8,6.55,7),(69,hip+.6,forward*.5,8.1,8.6),
            (80,hip,0,9,10),(90,hip-.5,-.6,9.6,10.5)]
        m.loft(0x344055 if male else 0x394865,[(z,s*x,y,w,d) for z,x,y,w,d in rows])
        x = s*ankle
        m.loft(0xf4eada,[(0,x,forward+4,5.8,11.9),(2.5,x,forward+4,6.1,12.2)])
        m.loft(0x252f43,[(2.5,x,forward+4,6.1,12.2),(5,x,forward+4,6,12),
                         (7,x,forward+2,5.8,9.6),(10,x,forward,5.55,6.2)])
        for z in (6,7,8):
            m.ellipsoid(PAPER,x,forward+13.9-(z-6)*2,z,3,.4,.4,8)
    m.flush()


def sleeve(m,s,shoulder,skin,jacket,male,full):
    # Bend the forearm forward from a recessed elbow. The wrist rests near the hip.
    wrist = shoulder+5.8
    y = 4.4+s*1.5
    if full:
        m.loft(skin,[(z,s*(wrist+dx),y+dy,w,d) for z,dx,dy,w,d in (
            (73,-.5,-1,.8,1.4),(74,-.2,-.6,1.95,2.6),(78,.2,.1,2.7,3.6),
            (82,0,0,2.95,3.9),(86,0,0,2.6,3.1),(89,0,0,2.7,3.1))],14)
        m.ellipsoid(skin,s*(wrist-1.45),y+3.4,80,1.45,1.55,3.7,12)
    bulk = 1 if male else .91
    rows = [(85,5.8,y,3.9,4.3),(91,6,y-.7,4,4.6),(94,6.3,y-1,5,5.4),
            (102,6.8,0,5.6,6),(111,6.6,-2,5.2,5.6),(114,6.3,-2.2,5.6,6),
            (126,4.5,-1,6.1,6.7),(135,2,0,6.7,7.5),(140,.4,0,6.5,7),
            (143,-1,0,5.3,5.8),(145,-3.3,0,3.6,4.1),(146,-5,0,.4,.5)]
    m.loft(jacket,[(z,s*(shoulder+dx),dy,w*bulk,d*bulk) for z,dx,dy,w,d in rows])
    for z in (86,89):
        m.loft(PAPER,[(k,s*wrist,y-.3,4.22*bulk,4.9*bulk) for k in (z,z+1)])


def body(m,skin,jacket,male,full):
    if full:
        m.part = "legs"
        legs(m,male)
    m.part = "torso"
    shoulder = 20 if male else 16.8
    hip = 17.6 if male else 18.3
    waist = 16.8 if male else 14.7
    for s in (-1,1):
        sleeve(m,s,shoulder,skin,jacket,male,full)
    m.loft(jacket,[(z,0,y,w,d) for z,y,w,d in (
        (85,-.5,hip,10.8),(91,-.6,hip+.5,11.6),(95,-.5,hip+.8,11.9),
        (108,0,waist,10.5),(115,.2,waist+.25,10.9),(129,.6,shoulder+1,12),
        (137,0,shoulder+1.6,11.4),(141,0,shoulder,10.5),(144,0,shoulder-3,9),
        (147,0,9,7.6),(148,0,6.1,6.2))])
    m.flush()
    neck = 5.9 if male else 4.95
    m.loft(skin,[(145,0,0,neck+1,6),(150,0,0,neck,5.5),(156,0,0,neck+.3,6)])
    m.flush()
