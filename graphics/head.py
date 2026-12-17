"""Rounded faces and fitted hair shells for the student turntable."""
from math import cos, sin, tau, sqrt

def hair_back(m,gender,style,hair):
    if gender=="female" and style==0:
        m.ellipsoid(hair,0,-9,184,8.3,8,7.8,24)
    shell(m,style,hair,True,gender=="male")
    m.flush()


def head(m, skin, style, male, hair):
    brow_color = (hair & 0xfefefe) >> 1
    if male or style == 0:
        for side in (-1,1):
            m.ellipsoid(skin,side*13,1,163.2,2.55,2.8,3.85,16)
    # Broaden the lower jaw independently of the shared forehead and hair fit.
    rows = []
    for i in range(25):
        a = tau*(i-12)/48
        z = 166+16*sin(a)
        r = 13.6*cos(a)
        jaw = max(0,(164-z)/14)
        w = r*(1+(.38 if male else -.10)*jaw**2)
        rows.append((z,0,0,w,r))
    m.loft(skin,rows,48)
    m.flush()
    for side in (-1,1):
        # Draw curved markings on the same surface as the skull.
        eye = (.405 if male else .435)*side
        height = 3.48 if male else 4.48
        m.flush()
        m.part = "eyes"
        spot(m,0x87453b,eye,165.5,.295,height+.16)
        spot(m,0xfff4db,eye,165.25,.29,height)
        spot(m,0x45242b,eye-.028*side,166.2,.145,height*.53)
        spot(m,0xfffdf3,eye-.075,167.1,.052,.68)
        if not male:
            stripe(m,brow_color,side*.62,side*.79,168.1,169.25,.43)
        m.flush()
        m.part = "lids"
        for i in range(8):
            a = eye + (i-4)*.074
            b = a+.074
            stripe(m,0x462836,a,b,164+9*(a-eye)**2,164+9*(b-eye)**2,.53)
        m.flush()
        m.part = "head"
        for i in range(4):
            a = side*(.25+i*.115)
            def brow(t):
                if male:
                    return 169.95+.24*t+.28*sin(t)+side*.14
                return 171.35+.88*sin(t*.89)+side*.22
            stripe(m,brow_color,a,a+side*.115,brow(i),brow(i+1),1.12 if male else .57)
        if not male:
            if style==0:
                m.ellipsoid(0xffc850,side*14,2.3,160,.85,.85,1.1,10)
        for i in range(4):
            a = .072*i
            curve = 5+side*4 if male else 12
            stripe(m,0x6e342c if male else 0xa34047,side*a,side*(a+.072),157.8+curve*a*a,
                   157.8+curve*(a+.072)**2,.51 if male else .68)
    m.flush()
    m.ellipsoid(skin,0,13.1,161.7,1.4 if male else 1.05,1.5 if male else 1.18,.94,12)
    m.flush()
    shell(m, style, hair, back=False, male=male)
    m.flush()


def surface(a,z):
    radius = 13.6*sqrt(max(0,1-((z-166)/16)**2))
    return radius*sin(a),radius*cos(a),z,1


def stripe(m,rgb,a,b,z,w,h):
    mid = (a+b)/2
    m.quad(rgb,(surface(a,z),surface(b,w),surface(b,w+h),surface(a,z+h)),
           (sin(mid),cos(mid)))


def spot(m,rgb,a,z,w,h):
    for i in range(14):
        left,right = tau*i/28,tau*(i+1)/28
        u,v = a-w*cos(left),a-w*cos(right)
        p,q = h*sin(left),h*sin(right)
        mid = (u+v)/2
        m.quad(rgb,(surface(u,z-p),surface(v,z-q),surface(v,z+q),surface(u,z+p)),
               (sin(mid),cos(mid)))
    m.flush()


def shell(m,style,hair,back,male):
    # The cap is concentric with the skull. Extend down vertically past
    # the widest ring so the bob cannot cut inward through the jaw.
    count = 64
    previous = None
    for j in range(11):
        ring = []
        for i in range(count):
            a = tau*i/count
            x,y = sin(a),cos(a)
            blend = max(0,min(1,(y-.18)/.48))
            blend = blend*blend*(3-2*blend)
            if male:
                fringe = (175.7+.55*cos(6*a),175+2.8*x,173.1+1.05*cos(12*a))[style]
                nape = 161+7*x*x
                crown = (183.3,185.2,185.6)[style]
                r = (14.15,14.8,15.2)[style]
            else:
                fringe = (176.5-2*y,175+2.7*sin(4*a+.35)-1.35*x,174+.75*cos(7*a))[style]
                nape = (161+7*x*x,148+2.2*cos(5*a),151+.6*cos(4*a))[style]
                crown = 184.8
                r = 14.8
            edge = nape+blend*(fringe-nape)
            t = min(j/9,1)
            z = edge+(crown-edge)*cos(t*tau/4)
            cap_z = z
            if male and style==1:
                lift = max(0,y)*sin(2.75*t)**2*(1-.65*x)
                z += 5.6*lift
                r += 3.5*lift
            if male and style==2:
                curl = sin(13*a+2*t)*sin(13*t)
                r += 1.05*curl
                z += 1.25*curl
            if not male and style==1:
                r += .95*sin(5*a+5*t)*t + max(0,165-z)*.11
            r *= sqrt(max(0,1-(max(cap_z-166,0)/(crown-166))**2))
            if j==10:
                r = max(r-2,13.1*sqrt(max(0,1-((z-166)/16)**2)))
                z += .45
            light = .91+.2*y-.21*x+.22*sin(t*4)+.055*cos(9*a+t)
            ring.append((r*x,r*y,z,light if j<10 else .66))
        if previous:
            for i in range(count):
                a = tau*(i-.5)/count
                sign = -1 if back else 1
                m.quad(hair,(previous[i-1],previous[i],ring[i],ring[i-1]),
                       (sign*sin(a),sign*cos(a)))
        previous = ring
