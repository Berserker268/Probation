"""Benches, lights, cafe furniture and signs."""
from config import CREAM, WOOD
from config import INK
from math import cos, sin, tau
from world.geometry import (
    box, face, ring, roof,
    taper, tile,
)
from world.layout import ROUTES, path_sample
from world.state import SeatArc, solid_box, solid_circle


def bench(campus, x, y, nx, ny, radius, length=52):
    """Arc seat with its back facing the unit direction (nx, ny)."""
    arc = SeatArc(x,y,nx,ny,radius,length)
    point = arc.point

    def plank(start, end, front, back, z, height, color, segments):
        # Extrude a strip. Only close the two exposed ends of each plank.
        def section(s):
            return (point(s,front,z), point(s,back,z),
                    point(s,back,z+height), point(s,front,z+height))
        a,b,c,d = section(start)
        face(campus, color,a,d,c,b,.76)
        for i in range(1,segments+1):
            e,f,g,h = section(start+(end-start)*i/segments)
            face(campus, color,a,e,h,d,.9)
            face(campus, color,b,c,g,f,.76)
            face(campus, color,d,h,g,c)
            a,b,c,d = e,f,g,h
        face(campus, color,a,b,c,d,.76)

    half = length/2
    if campus.distant:
        plank(-half,half,-7,8,5,11,WOOD,2)
        return
    campus.seat_arcs.append(arc)
    for s in (-half*.7,half*.7):
        plank(s-2,s+2,-6,6,0,9,INK,1)
    for offset in (-5,0,5):
        plank(-half,half,offset-2,offset+2,9,3,WOOD,6)
    plank(-half,half,5,8,12,9,0xaf7047,6)


def path_bench(campus, route, sample, side, face_away=False):
    """Follow the same spline as the curb. Positive side is left of travel."""
    x,y,dx,dy,curvature = path_sample(ROUTES[route],sample/8)
    nx,ny = -dy*side,dx*side
    # Parallel curves share a centre. Keep a subtle bow on straight stretches.
    offset = 63
    bend = -side*curvature
    radius = offset+1/bend if abs(bend)>1e-6 else 160
    radius = max(76,min(160,abs(radius)))*(1 if radius>0 else -1)
    facing = -1 if face_away else 1
    bench(campus, x+offset*nx,y+offset*ny,nx*facing,ny*facing,radius*facing)


def lamp(campus, x,y,banner=False):
    solid_box(campus, x,y,11,11)
    if campus.distant:
        box(campus, x,y,0,4,4,68,INK)
        box(campus, x,y,68,13,13,15,0xffefaa)
        return
    ring(campus, x+4,y+3,0,8,0,0x625e4a,10)
    box(campus, x,y,0,11,11,6,INK)
    taper(campus, x,y,6,5,2.3,8,0x3f4c5d,8)
    taper(campus, x,y,14,2.3,1.65,49,0x364458,8)
    taper(campus, x,y,63,2,7.5,4,INK,8)
    box(campus, x,y,67,15,15,1.5,INK)
    def lantern(u,v,k):
        glow = max(0,1-abs(k-75)/7)
        return 1,.79+.18*glow,.43+.38*glow
    box(campus, x,y,68.5,11,11,13.5,lantern)
    for dx in (-5.5,5.5):
        for dy in (-5.5,5.5):
            box(campus, x+dx,y+dy,68.5,1,1,13.5,INK)
    # The eave needs a downward-facing underside when seen from eye level.
    box(campus, x,y,82,18,18,2,INK)
    roof(campus, x,y,84,18,18,0x40516a,6)
    taper(campus, x,y,90,1.6,.65,3,0xc69354,6)
    if banner:
        box(campus, x+12,y,59,28,3,3,INK)
        box(campus, x+14,y,27,20,2,32,0x236563)
        face(campus, 0xffcc54,(x+14,y-1,32),(x+22,y-1,43),
             (x+14,y-1,54),(x+6,y-1,43))


def cafe_terrace(campus):
    tile(campus, -825,-751,426,148,0xad8061)
    for i in range(12):
        tile(campus, -825,-815+12*i,424,10,0xc89972)
    for x in (-982,-900,-750,-668):
        y = -746
        for side in (-1,1):
            # Angle the corner seat away from the terrace approach.
            angle = 1.24 if x == -982 and side < 0 else 0
            nx,ny = sin(angle),side*cos(angle)
            bench(campus, x+nx*36,y+ny*36,nx,ny,36,40)
        taper(campus, x,y,0,5,4,16,INK,6)
        solid_circle(campus, x,y,22)
        taper(campus, x,y,16,22,22,3,CREAM,10)
        box(campus, x,y,19,3,3,39,WOOD)
        for j in range(10):
            def edge(k):
                return x+37*cos(tau*k/10),y+37*sin(tau*k/10),48
            a,b,c = edge(j),edge(j+1),(x,y,61)
            color = 0xb44736 if j%2 else CREAM
            face(campus, color,a,b,c,c)
            face(campus, color,b,a,c,c,.78)


GLYPHS = dict(K="55655",J="72252",Q="25573",D="65556",A="25755",B="65656",C="34443",E="74747",
              F="74744",G="34553",H="55755",I="72227",L="44447",
              M="57755",N="57555",O="25552",P="65644",R="65655",
              S="34216",T="72222",U="55557",V="55552",X="55255",
              Y="55222",**{" ":"00000"})


def sign(campus, x,y,z,text,size,north=False):
    if campus.distant:
        return
    width = (len(text)*4+3)*size
    box(campus, x,y+(-1 if north else 1),z-size,width,2,7*size,INK)
    for i,ch in enumerate(text):
        for row,mask in enumerate(GLYPHS[ch]):
            bits = format(int(mask),"03b")
            for j in range(3):
                if bits[j]=="1" and (not j or bits[j-1]=="0"):
                    end = (bits+"0").index("0",j)
                    a = x-width/2+(2+i*4+j)*size
                    b = z+(4-row)*size
                    right = a+(end-j)*size
                    if north:
                        a,right = 2*x-a,2*x-right
                    face(campus, CREAM,(a,y,b),(right,y,b),(right,y,b+size),(a,y,b+size))


def notice_board(campus, x,y,label):
    solid_box(campus, x,y-2,94,10)
    # Campus wayfinding in painted steel, with a cork strip of pinned flyers.
    for dx in (-43,43):
        box(campus, x+dx,y,0,4,6,61,INK)
    box(campus, x,y,18,94,5,41,INK)
    box(campus, x,y-3,20,88,2,21,0xae7355)
    box(campus, x,y-3,41,88,2,15,0x347c80)
    sign(campus, x,y-5,44,label,min(1.75,88/(4*len(label)+3)))
    for i,color in enumerate((0xffdfa2,0xffede1,0xff9483,0x97d6c7,0xfff5eb)):
        u = x-33+i*16
        z = 23+i%2*3
        box(campus, u,y-5,z,12,1,13,color)
        box(campus, u,y-6,z+8,8,1,2,INK)
        box(campus, u,y-6,z+5,7,1,1,0x726261)
        box(campus, u,y-6,z+12,2,1,2,0xbd3240)
    box(campus, x,y,59,104,15,4,0x394051)
    box(campus, x,y-8,60,104,2,2,0xffb855)
