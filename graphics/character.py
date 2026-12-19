"""Procedural student model and portrait lighting."""
from OpenGL.GL import (glVertex3f, glColor3f, glPushMatrix, glPopMatrix,
                       glScalef, glTranslatef, glRotatef, glBegin, glEnd, GL_QUADS)
from functools import lru_cache
from math import cos, radians, sin, tau
from graphics.visibility import packed
from graphics.palette import HAIR_COLORS, JACKETS, SKIN
from graphics.head import head, hair_back
from graphics.body import body, SOLE, WAIST


@lru_cache(maxsize=4096)
def shade(rgb, light):
    return packed(tuple(min(1, ((rgb>>shift)&255)*light/255) for shift in (16,8,0)))


class Model:
    """Cache native vertices and face directions, independent of camera angle."""
    def __init__(self,full):
        self.full = full
        self.layers = []
        self.part = "head"
        self.faces = []

    def quad(self,rgb,points,normal=(0,0)):
        if not self.full and max(p[2] for p in points)<114:
            return
        vertices = tuple((shade(rgb,l),packed((x,z,y))) for x,y,z,l in points)
        self.faces.append((normal[0],normal[1],sum(p[0] for p in points),
                           sum(p[1] for p in points),vertices))

    def flush(self):
        if self.faces:
            self.layers.append((self.part,self.faces))
        self.faces = []

    def draw(self,turn,seconds,walk=None):
        breath, openness = idle_pose(seconds)
        c,s = cos(radians(turn)),sin(radians(turn))
        scale,base = (5.72,640+SOLE*5.72) if self.full else (8.65,1730)
        glPushMatrix()
        if walk is None:
            glTranslatef(262,base,0)
            glScalef(scale,-scale,.01)
            glRotatef(turn,0,1,0)
        # Bring the nearer arm in front of the shirt when turning in profile.
        layers = list(self.layers)
        near = "left_arm" if s>0 else "right_arm"
        if abs(s)>.32:
            arm = next(i for i,(part,_) in enumerate(layers) if part==near)
            torso = max(i for i,(part,_) in enumerate(layers) if part=="torso")
            layers.insert(torso,layers.pop(arm))
        for part,layer in layers:
            # The tail crosses behind the head when the student faces us.
            if (part=="tail_far" and c<0) or (part=="tail_near" and c>=0):
                continue
            if (part=="eyes" and openness<.13) or (part=="lids" and openness>=.13):
                continue
            glPushMatrix()
            if walk is not None and part=="legs":
                direction=1 if layer[0][2]<0 else -1
                glTranslatef(0,WAIST,0)
                glRotatef(direction*22*sin(walk),1,0,0)
                glTranslatef(0,-WAIST,0)
            if walk is not None and part.endswith("_arm"):
                glTranslatef(0,144,0)
                glRotatef((24 if part=="left_arm" else -24)*sin(walk),1,0,0)
                glTranslatef(0,-144,0)
            if part=="torso" or part.endswith("_arm"):
                # Expand from the waist. Arms and jacket details move together.
                glTranslatef(0,WAIST,0)
                glScalef(1+.006*breath,1+.021*breath,1+.02*breath)
                glTranslatef(0,-WAIST,0)
            elif part!="legs":
                glTranslatef(0,.48*breath,0)
                if part=="eyes":
                    glTranslatef(0,164.4,0)
                    glScalef(1,openness,1)
                    glTranslatef(0,-164.4,0)
            glBegin(GL_QUADS)
            last = None
            visible = [(y*c-x*s,v) for nx,ny,x,y,v in layer if ny*c-nx*s>=-1e-8]
            visible.sort(key=lambda item:item[0])
            for _,vertices in visible:
                for rgb,point in vertices:
                    if rgb is not last:
                        glColor3f(*rgb)
                        last = rgb
                    glVertex3f(*point)
            glEnd()
            glPopMatrix()
        glPopMatrix()

    def loft(self,rgb,rows,n=24):
        prev = None
        for z,x,y,w,d in rows:
            ring = []
            for i in range(n):
                a = tau*i/n
                ring.append((x+w*sin(a),y+d*cos(a),z,.78+.23*cos(a)-.18*sin(a)))
            if prev:
                for i in range(n):
                    # Only the front half of each convex cross-section is visible.
                    a = tau*(i-.5)/n
                    self.quad(rgb,(prev[i-1],prev[i],ring[i],ring[i-1]),(sin(a),cos(a)))
            prev = ring

    def ellipsoid(self,rgb,x,y,z,w,d,h,n=16):
        rows = []
        steps = 20 if n==48 else (6 if n<=12 else 10)
        for j in range(steps+1):
            a = tau*(j/steps-.5)/2
            rows.append((z+h*sin(a),x,y,w*cos(a),d*cos(a)))
        self.loft(rgb,rows,n)

    def patch(self,rgb,points):
        self.quad(rgb,[(x,y,z,1) for x,y,z in points],(0,1))


def idle_pose(seconds):
    """Return chest expansion and eye openness from elapsed preview time."""
    breath = .5-.5*cos(tau*seconds/4.3 + .12*sin(seconds*1.6))
    phase = seconds % 17
    for start in (2.6, 6.9, 10.1, 15.3):
        t = phase-start
        if 0 <= t < .25:
            # Fast close, brief hold, slower reopening.
            progress = max(0, 1-t/.085, (t-.12)/.13)
            return breath, progress**2*(3-2*progress)
    return breath, 1.0


def portrait(student,turn,full,seconds):
    model(student.gender,student.skin,student.jacket,student.hair,full,
          student.hair_color).draw(turn,seconds)


@lru_cache(maxsize=8)
def model(gender,tone,uniform,style,full,hair_color=1):
    m = Model(full)
    hair = HAIR_COLORS[hair_color]
    hair_back(m,gender,style,hair)
    skin,jacket = SKIN[tone],JACKETS[uniform]
    male = gender=="male"
    body(m,skin,jacket,male,full)
    m.part = "head"
    head(m,skin,style,male,hair)
    return m
