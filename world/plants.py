"""Trees, flowers, grasses and planters."""
from config import CREAM, GRASS, STONE, TRUNK_RADIUS, WOOD
from math import cos, hypot, sin, tau
from world.geometry import Sway, box, face, tile, tint
from world.state import solid_box


def limb(campus, start, end, base, tip, count=6, sway=None):
    """Tapered bark with parallel cross sections, angled toward a branch tip."""
    for i in range(count):
        a,b = tau*i/count,tau*(i+1)/count
        def vertex(origin,r,angle):
            return origin[0]+r*cos(angle),origin[1]+r*sin(angle),origin[2]
        light = .83-.15*cos(a)-.12*sin(a)+.05*cos(4*a)
        paint = tint(0x78543e, light)
        material = Sway(sway.x, sway.y, sway.phase, sway.base, paint) if sway else 0x78543e
        face(campus, material,vertex(start,base,a),vertex(start,base,b),
             vertex(end,tip,b),vertex(end,tip,a), 1 if sway else light)


def foliage(campus, x,y,z,width,height,color,seed,profile,sides,sway=None):
    """Build a lobed crown or a skirt of needles around an off-centre tip."""
    def shade(u,v,k):
        a,b,c = (u-x)/width,(v-y)/width,(k-z)/height
        light = .54+.61*c-.22*a-.14*b
        return tint(color,light+.085*sin(.31*u+.13*v+.22*k))
    paint = Sway(sway.x, sway.y, sway.phase, sway.base, shade) if sway else shade
    def vertex(i,level):
        t,spread = level
        a = tau*(i%sides)/sides+seed
        radius = width*spread*(1+.15*cos(3*a+seed)+.075*sin(5*a-seed))
        return (x+radius*cos(a)+.13*width*t*cos(seed),
                y+.94*radius*sin(a)+.13*width*t*sin(seed),z+height*t)
    for low,high in zip(profile,profile[1:]):
        for i in range(sides):
            face(campus, paint,vertex(i,low),vertex(i+1,low),
                 vertex(i+1,high),vertex(i,high))


def tree(campus, x, y, pine=False, size=1):
    r = 23*size
    seed = (x*.173+y*.371)%tau
    color = (0x588746,0x719343,0x799e56,0x46764a,0x8b9b43)[int(seed*5/tau)]
    height = r*(1+.09*sin(4*seed))
    if campus.distant:
        box(campus, x,y,0,8,8,1.4*r,WOOD)
        profile = [(0,0),(.14,1),(1,0)] if pine else [(0,0),(.24,1),(.73,.86),(1,0)]
        foliage(campus, x,y,.81*r,r,height*(2.55 if pine else 2.1),
                0x386e55 if pine else color,seed,profile,6)
        return
    campus.tree_sites.append((x,y,r))
    sway = Sway(x, y, seed, 18, None)
    # Keep the trunk upright at eye level so its original collision still fits.
    fork = (x,y,.84*r)
    limb(campus, (x,y,0),(x,y,7),TRUNK_RADIUS,4.7,8)
    limb(campus, (x,y,7),fork,4.7,3.5,8)
    if pine:
        limb(campus, fork,(x,y,1.55*r),3.5,2, sway=sway)
        for i in range(4):
            foliage(campus, x,y,.75*r+i*.47*height,r*(1-.16*i),height*1.21,
                    (0x285840,0x31694d,0x387653,0x49855e)[i],seed+i*1.2,
                    [(0,0),(.13,1),(.52,.58),(1,0)],8, sway)
        return
    # Forked limbs support staggered masses of leaves instead of one solid crown.
    profile = [(0,0),(.32,1),(.77,.84),(1,0)]
    for i in range(3):
        angle = seed+i*tau/3
        u,v = x+.60*r*cos(angle),y+.60*r*sin(angle)
        base = r*(1.03+.11*cos(angle*2))
        limb(campus, fork,(u,v,base+.39*r),2.45,1.15,5, sway=sway)
        foliage(campus, u,v,base,r*(.55+.05*sin(angle)),height*1.10,color,angle,profile,6, sway)
    limb(campus, fork,(x,y,1.98*r),3.4,1.6, sway=sway)
    foliage(campus, x,y,1.72*r,.80*r,height*1.22,color,seed+.8,profile,8, sway)


BLOOMS = (
    (0xdd4651,0xff9761,0xffedde),
    (0x9768d7,0xd4b2ff,0xfff6e8),
    (0xffbc37,0xff8548,0xc74237),
    (0xee729e,0xffb1bf,0xfff5dc),
)


def flower(campus, x,y,seed,palette):
    """Cupped petals, a pollen centre and two leaves on a slender stem."""
    angle = seed*2.4
    z = 13+2.6*cos(angle)
    size = 3.1+.5*sin(seed)
    color = palette[seed%3]
    # Crossed stem planes remain visible from the sides.
    for dx,dy in ((.32,0),(0,.32)):
        face(campus, 0x42733c,(x-dx,y-dy,5),(x+dx,y+dy,5),
             (x+dx,y+dy,z),(x-dx,y-dy,z))
    for side in (-1,1):
        dx,dy = side*cos(angle),side*sin(angle)
        def leaf(r,w):
            return x+dx*r-dy*w,y+dy*r+dx*w,6+.72*r
        face(campus, 0x63a84c if side>0 else 0x397446,
             leaf(0,0),leaf(2,-1.35),leaf(4.7,0),leaf(2,1.35))
    for j in range(6):
        a = angle+j*tau/6
        dx,dy = cos(a),sin(a)
        lift = .34+.22*sin(a+angle)
        def petal(r,w):
            return x+dx*r-dy*w,y+dy*r+dx*w,z+lift*r
        def blush(u,v,h):
            return tint(color,.71+.33*min(1,hypot(u-x,v-y)/size))
        face(campus, blush,petal(.25,0),petal(size*.66,-1.22),
             petal(size,0),petal(size*.66,1.22))
    # A hexagonal centre takes two quads.
    rim = [(x+1.14*cos(tau*j/6),y+1.14*sin(tau*j/6),z+.52) for j in range(6)]
    pollen = 0x8b4b21 if color==0xffbc37 else 0xffd863
    face(campus, pollen,*rim[:4])
    face(campus, pollen,*rim[3:],rim[0])


def tussock(campus, x,y,seed):
    """A fan of narrow leaves in two shades of sage."""
    for j in range(7):
        angle = seed+j*2.4
        dx,dy = cos(angle),sin(angle)
        h = 10+4*sin(3*angle)
        point = (x+4.6*dx,y+4.6*dy,h)
        face(campus, 0x95ad56 if j%2 else 0x517739,(x-dy,y+dx,5),
             (x+dy,y-dx,5),point,point)


def bed(campus, x, y, width=64):
    solid_box(campus, x,y,width,23)
    seed = int(x*3+y*7)%101
    palette = BLOOMS[seed%len(BLOOMS)]
    box(campus, x,y,0,width,23,5,0xba7655 if seed%2 else STONE)
    tile(campus, x,y,width-5,18,0x427644 if campus.distant else 0x514537,5)
    if campus.distant:
        return
    for dy in (-10,10):
        box(campus, x,y+dy,5,width,3,1.3,CREAM)
    # Keep taller shrubs behind a staggered front row of flowers.
    for j in range(3):
        u = x+(j-1)*width*.31
        if (seed+j)%3==0:
            tussock(campus, u,y+4,seed)
        else:
            foliage(campus, u,y+3,5,6.2,9+2*sin(seed+j),0x51824d,seed+j,
                    [(0,.68),(.58,1),(1,0)],6)
    for i in range(7):
        u = x+(i-3)*(width-10)/7
        flower(campus, u,y-4+1.15*cos(i*2.4+seed),i+seed,palette)


def lawn(x,y,z):
    return tint(GRASS,.97+.065*sin(.017*x+.011*y)+.05*cos(.031*y-.01*x))


def tree_shadow(campus, x,y,r):
    # Elliptic falloff in the same sun direction as the wall and leaf lighting.
    def shade(u,v,z):
        distance = hypot((u-x-.48*r)/(1.31*r),(v-y-.24*r)/r)
        strength = .52*max(0,1-distance**3)
        return tuple(c*(1-strength) for c in lawn(u,v,z))
    center = x+.48*r,y+.24*r,0
    for j in range(10):
        def edge(i):
            a = tau*i/10
            return center[0]+1.31*r*cos(a),center[1]+r*sin(a),0
        face(campus, shade,center,edge(j),edge(j+1),center)
