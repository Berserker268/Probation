"""Rounded faces and fitted hair shells for the student turntable."""
from math import cos, sin, tau, sqrt


from graphics.hair import shell


def hair_back(m,gender,style,hair):
    shell(m,style,hair,True,gender=="male")
    m.flush()


def head(m, skin, style, male, hair):
    brow_color = (hair & 0xfefefe) >> 1
    if male or style==2:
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
