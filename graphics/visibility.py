"""Static polygon BSP for back-to-front rendering without a depth test."""
from ctypes import c_float
from functools import lru_cache
from itertools import chain
from bisect import bisect_left, bisect_right
from math import sqrt, sin, cos, tan, radians

EPS = 1e-6
VERTICAL_FOV = 70


def plane(poly):
    a, b, c = poly[:3]
    x,y,z = (v-u for u,v in zip(a,b))
    i,j,k = (v-u for u,v in zip(a,c))
    nx,ny,nz = y*k-z*j, z*i-x*k, x*j-y*i
    length = sqrt(nx*nx+ny*ny+nz*nz)
    if length < EPS:
        return None
    return nx/length, ny/length, nz/length, -(nx*a[0]+ny*a[1]+nz*a[2])/length


def split(poly, distances, sign):
    result = []
    for i, current in enumerate(poly):
        a,b = distances[i-1],distances[i]
        if (a > EPS and b < -EPS) or (a < -EPS and b > EPS):
            t = a/(a-b)
            result.append(tuple(u+t*(v-u) for u,v in zip(poly[i-1],current)))
        if sign*b >= -EPS:
            result.append(current)
    return result


@lru_cache(maxsize=65536)
def packed(triple):
    """Convert constant arguments once to the native floats used by PyOpenGL."""
    return tuple(map(c_float,triple))


def baked_face(material, vertices):
    """Sample at final vertices so BSP cuts also get the correct shading."""
    if callable(material):
        colors = tuple(packed(material(*v)) for v in vertices)
        material = colors[0] if all(c is colors[0] for c in colors) else colors
    elif isinstance(material,tuple):
        material = packed(material)
    elif type(material).__name__=="Sway":
        paint,_ = baked_face(material.paint, vertices)
        return (material, paint), vertices
    else:
        # Animated water still needs numerical coordinates each frame.
        return material,vertices
    return material,tuple(packed(v) for v in vertices)


def partition_plane(faces):
    """Prefer balanced partitions that cut few faces, especially around props."""
    candidates = [[], [], []]
    for normal, _, _ in faces:
        for axis in range(3):
            if abs(normal[axis]) == 1:
                candidates[axis].append(-normal[3]/normal[axis])
                break
    best = None
    score = float("inf")
    for axis,values in enumerate(candidates):
        if not values:
            continue
        values.sort()
        if len(faces)<12:
            cost = values[0]-values[-1]
            position = values[len(values)//2]
        else:
            spans = [list(zip(*poly))[axis] for _,_,poly in faces]
            starts = sorted(map(min,spans))
            ends = sorted(map(max,spans))
            # A split fragment costs additional traversal and vertex calls forever.
            def price(pos):
                low = bisect_left(starts,pos-EPS)
                high = len(faces)-bisect_right(ends,pos+EPS)
                split_count = max(0,low+high-len(faces))
                return max(low,high)+5*split_count
            position = min(values[::max(1,len(values)//12)], key=price)
            cost = price(position)
        if cost < score:
            score = cost
            best = (int(axis==0),int(axis==1),int(axis==2),-position)
    return best or faces[len(faces)//2][0]


def build(faces, ground=False):
    if not faces:
        return None
    normal = (0,0,1,0) if ground else partition_plane(faces)
    nx,ny,nz,d = normal
    low, same, high = [], ([], []), []
    for item in faces:
        original, color, poly = item
        distances = [nx*x+ny*y+nz*z+d for x,y,z in poly]
        below, above = min(distances)<-EPS, max(distances)>EPS
        if below and above:
            for side,sign in ((low,-1),(high,1)):
                side.append((original,color,split(poly,distances,sign)))
        elif below:
            low.append(item)
        elif above:
            high.append(item)
        else:
            # Keep insertion order for pavement, field lines and other decals.
            facing = int(sum(original[i]*normal[i] for i in range(3)) > 0)
            if len(poly)==4:
                same[facing].append(baked_face(color,poly))
            else:
                for i in range(1,len(poly)-1):
                    same[facing].append(baked_face(color,(poly[0],poly[i],poly[i+1],poly[i+1])))
    bounds = None
    if len(faces) >= 14:
        points = [v for _,_,poly in faces for v in poly]
        bounds = tuple((min(axis),max(axis)) for axis in zip(*points))
    return normal, build(low), same, build(high), bounds


def frustum(eye, yaw, pitch, aspect=1.25):
    """Four inward-facing side planes for the camera perspective."""
    forward = sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)
    right = cos(yaw),-sin(yaw),0
    up = -sin(yaw)*sin(pitch),-cos(yaw)*sin(pitch),cos(pitch)
    planes = []
    for axis,scale in ((right,aspect),(up,1)):
        for sign in (-1,1):
            a,b,c = (scale*tan(radians(VERTICAL_FOV/2))*f+sign*v for f,v in zip(forward,axis))
            planes.append((a,b,c,-a*eye[0]-b*eye[1]-c*eye[2],a>0,b>0,c>0))
    return planes


def outside(bounds,planes):
    bx,by,bz = bounds
    for i,j,k,t,u,v,w in planes:
        if i*bx[u]+j*by[v]+k*bz[w]+t < -EPS:
            return True
    return False


def paint(node, eye, emit, planes=(), volumes=()):
    if node is None:
        return
    (a,b,c,d), far, faces, near, bounds = node
    if bounds:
        if outside(bounds,planes) or (volumes and hidden(bounds,eye,volumes)):
            return
    x,y,z = eye
    positive = a*x+b*y+c*z+d >= 0
    if not positive:
        far,near = near,far
    if far:
        paint(far,eye,emit,planes,volumes)
    emit.extend(faces[positive])
    if near:
        paint(near,eye,emit,planes,volumes)

def ground_batches(group):
    """Keep paint order for overlapping decals while bounding nearby patches."""
    batches = []
    for i in range(0,len(group),12):
        subset = group[i:i+12]
        coords = zip(*(point for _,_,poly in subset for point in poly))
        bounds = tuple((min(axis),max(axis)) for axis in coords)
        node = build(subset,ground=True)
        batches.append((bounds,node[2][1]))
    return batches


def cells(faces, size=320, ground=False):
    """Clip once to vertical cells so a distant cell can use simpler geometry."""
    groups = {}
    for normal,color,poly in faces:
        pieces = [((),poly)]
        for axis in (0,1):
            next_pieces = []
            for key,part in pieces:
                index = int(min(v[axis] for v in part)//size)
                while True:
                    distances = [v[axis]-(index+1)*size for v in part]
                    if max(distances) <= EPS:
                        next_pieces.append((key+(index,),part))
                        break
                    if min(distances) < -EPS:
                        next_pieces.append((key+(index,),split(part,distances,-1)))
                        part = split(part,distances,1)
                    index += 1
            pieces = next_pieces
        for key,part in pieces:
            groups.setdefault(key,[]).append((normal,color,part))
    factory = ground_batches if ground else build
    return {key:factory(group) for key,group in groups.items()}


def occluders(eye, buildings, walls=()):
    """Create a shadow volume behind each opaque wall, as seen by the camera."""
    volumes = []
    blocks = ((b.x,b.y,b.width,b.depth,10+39*b.floors) for b in buildings)
    for x,y,w,d,height in chain(walls,blocks):
        for axis in (0,1):
            center,mid = (x,y) if axis==0 else (y,x)
            depth,width = (w,d) if axis==0 else (d,w)
            dist = abs(center-eye[axis])-depth/2
            if dist <= 1:
                continue
            direction = 1 if center>eye[axis] else -1
            # Shrink the silhouette slightly to keep trim and shared edges visible.
            lo = (mid-width/2+1-eye[1-axis])/dist
            hi = (mid+width/2-1-eye[1-axis])/dist
            top = (height-1-eye[2])/dist
            volumes.append((axis,direction,dist+1,lo,hi,top))
    return sorted(volumes,key=lambda v:v[2])


def hidden(bounds,eye,volumes):
    if not bounds:
        return False
    for axis,direction,dist,lo,hi,top in volumes:
        extent = bounds[axis]
        near = (extent[direction<0]-eye[axis])*direction
        if near <= dist or bounds[2][1]-eye[2] >= near*top:
            continue
        far = (extent[direction>0]-eye[axis])*direction
        left,right = bounds[1-axis]
        if (left-eye[1-axis] > lo*(far if lo>0 else near) and
                right-eye[1-axis] < hi*(near if hi>0 else far)):
            return True
    return False


def paint_cells(layers, eye, emit, planes, buildings=(), size=320, walls=()):
    x,y,z = eye
    col,row = x//size,y//size
    volumes = occluders(eye,buildings,walls)
    # A ray leaving the eye crosses cells in increasing Manhattan distance.
    for index,(layer,distant) in enumerate(layers):
        for key in sorted(layer,key=lambda k: abs(k[0]-col)+abs(k[1]-row),reverse=True):
            i,j = key
            dx,dy = (i+.5)*size-x,(j+.5)*size-y
            node = distant.get(key) if dx*dx+dy*dy > 605**2 else layer[key]
            if not node:
                continue
            if index==0:
                for bounds,patch in node:
                    if not outside(bounds,planes) and not hidden(bounds,eye,volumes):
                        emit.extend(patch)
            else:
                paint(node,eye,emit,planes,volumes)
