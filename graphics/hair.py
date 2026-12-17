"""Hair profiles sampled around the head and from crown to ends."""
from math import cos, sin, sqrt, tau


def smooth(v):
    v = max(0,min(1,v))
    return v*v*(3-2*v)


def womens_lock(style,a,t):
    x,y = sin(a),cos(a)
    opening = smooth((y-.33)/.39)
    rear = max(0,-y)
    if style==0:
        # Wolf cut: shaggy cheek-length layers, a flared tail and parted fringe.
        fringe = 173.5+3.3*max(0,1-abs(x)*3)+1.2*sin(17*a+.5)
        ends = 158-16*smooth((rear+.07)/.74)+2.3*sin(13*a)+1.1*cos(21*a)
        crown = 186.7
    elif style==1:
        # Straight bangs round off at the temples above a smooth shoulder cut.
        fringe = 170.8+.64*y+.58*cos(18*a)+.3*sin(9*a)
        ends = 143+3*x*x+.8*sin(9*a)
        crown = 185.2
    else:
        # Draw the temples up over the ears toward the high tie.
        fringe = 176+1.1*sin(4*a)-.65*cos(7*a)
        ends = 159+9*x*x
        crown = 184.6
    edge = ends+(fringe-ends)*opening
    z = edge+(crown-edge)*cos(t*tau/4)
    fall = max(0,168-z)
    crest = sqrt(max(0,1-(max(z-166,0)/(crown-166))**2))
    if style==0:
        ridge = cos(15*a+2.5*sin(3*a)+.32*fall-2*t)
        flare = sin(fall*.51+sin(6*a))*min(1,fall/4)
        radius = 15.6+.72*ridge*t+1.3*flare+.08*fall
        detail = .16*ridge*t+.08*flare
    elif style==1:
        ridge = cos(24*a+sin(7*a)+1.4*t)
        radius = 15.1+.24*ridge*t+.07*fall
        detail = .085*ridge*t
    else:
        ridge = cos(19*a+4*t*x)
        radius = 14.6+.16*ridge*t
        detail = .095*ridge*t
    return radius*crest,z,detail


def mens_lock(style,a,t):
    """Return radius, height and strand shading from crown to hairline."""
    x,y = abs(sin(a)),cos(a)
    front = max(0,y)
    rear = max(0,-y)

    flow = a+.05*sin(5*a+1.2*t)+.028*sin(3*a-.9)
    if style == 0:
        # Paired curtains fall past the temples and curl out above the ear.
        opening = smooth((y-.39)/.43)
        edge = 164-10*rear+opening*(13-5*x*x)+0.48*cos(13*flow)+1.35*sin(a)
        crown = 186.5
        ridge = cos(16*flow-6*sin(a)*t+.7*sin(4*a))
        radius = 15.3+.9*ridge*t+1.65*x*t**5+.65*sin(3*a)*t
    elif style == 1:
        # Short sides expose the ear. Uneven locks extend down the nape.
        fringe = smooth((y-.32)/.35)
        edge = 169+fringe*4.5-19*smooth((rear-.06)/.66)
        edge += (1.24*fringe+1.75*rear)*sin(14*flow+.6)+.6*cos(9*a)+.7*sin(5*a)
        crown = 185.5
        ridge = cos(15*flow+sin(4*a)+3*t)
        radius = 14.4+(front+rear)*1.5+.85*ridge*t+rear*(2*t*t+.95*sin(11*t+a))
    else:
        # Close-cut sides below a high, swept-back crest.
        edge = 160+8*x*x+smooth((y-.16)/.54)*(15-6*x*x+2*x)+.6*sin(5*a)
        crown = 186
        ridge = cos(19*sin(flow)*(1-.38*t)+3*t+.6*sin(7*a))
        radius = 14.05

    z = edge+(crown-edge)*cos(t*tau/4)
    r = radius*sqrt(max(0,1-(max(z-166,0)/(crown-166))**2))
    if style == 0:
        part = max(0,1-abs(sin(a+.075*t))*r/4.8)**2 * (1-rear*smooth(t*2))
        z -= 2.8*part*(1-.85*t)
        r -= 1.6*front*part*t
        light = .14*ridge*t-.33*part
    elif style == 1:
        z += .95*ridge*sin(t*tau/2)
        light = .13*ridge*t
    else:
        top = 1-smooth((t-.58)/.22)
        lift = sin(t*tau/2)*top
        z += (2.55*front+.7*ridge+1.2*sin(a))*lift
        r += (3+.65*ridge)*lift
        light = .14*ridge*lift+.08*(1-top)*(1-front)
    # Follow the direction of growth with fine, uneven grooves.
    if style == 0:
        strand = 34*flow-10*sin(a)*t
    elif style == 1:
        strand = 28*flow+4*t+sin(7*a)
    else:
        strand = 33*sin(a)*(1-.52*t)+3*t
    depth = (.5+.5*cos(strand))**4 * sin(t*2.7)
    r += .34*depth
    light -= .18*depth
    return r,z,light


def ponytail(m,hair,back):
    """A tied crown flowing into a tapered tail behind the shoulders."""
    m.part = "tail_far" if back else "tail_near"
    m.ellipsoid(hair,0,-10,180,5.2,6.2,5.7,20)
    m.flush()
    m.ellipsoid(0xd39a47,0,-13.2,182,4.8,2,5.2,24)
    m.flush()
    m.loft(hair,[
        (140,4,-24,.15,.15),(144,3,-22,2,2.5),
        (152,1,-20,4.2,4),(162,0,-20,5,4.8),
        (172,0,-21,5.5,5.6),(180,0,-20,6.2,6.8),
        (185,0,-19,5.9,5.3),(188,0,-18,4.2,4.2),
        (189.5,0,-17.7,2.5,2.5),
        (190,0,-17,.15,.15)],24)
    m.flush()
    m.part = "head"


def shell(m,style,hair,back,male):
    if not male and style==2 and back:
        ponytail(m,hair,back)
    count = 96
    steps = 9 if male else (18,12,10)[style]
    profile = mens_lock if male else womens_lock
    previous = None
    for j in range(steps+2):
        ring = []
        for i in range(count):
            a = tau*i/count
            x,y = sin(a),cos(a)
            t = min(j/steps,1)
            r,z,detail = profile(style,a,t)
            if j>steps:
                r = max(r-2,13.1*sqrt(max(0,1-((z-166)/16)**2)))
                z += .45
            light = detail+.91+.2*y-.21*x+.22*sin(t*4)+.055*cos(9*a+t)
            sweep = 0
            if male and style==2:
                sweep = 4.8*max(0,(z-178)/10)**1.4
            lean = .9*sin(t*tau/2)*max(0,y) if male else 0
            ring.append((r*x+lean,r*y-sweep,z,light if j<=steps else .66))
        if previous:
            for i in range(count):
                a = tau*(i-.5)/count
                sign = -1 if back else 1
                m.quad(hair,(previous[i-1],previous[i],ring[i],ring[i-1]),
                       (sign*sin(a),sign*cos(a)))
        previous = ring
    if not male and style==2 and not back:
        m.flush()
        ponytail(m,hair,back)
