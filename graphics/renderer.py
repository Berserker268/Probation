"""Prepare spatial cells and render the campus and selection page."""
from OpenGL.GL import (
    GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_MODELVIEW, GL_PROJECTION,
    GL_QUADS, glBegin, glClear, glColor3f,
    glEnd, glLoadIdentity, glMatrixMode, glVertex3f,
    glViewport,
)
from OpenGL.GLU import gluLookAt, gluPerspective
from OpenGL.GLUT import glutSwapBuffers
from config import EYE_HEIGHT, GATE_Y, HALL_BY_GENDER
from functools import lru_cache
from graphics import visibility, play as gameplay
from graphics.first_person import draw_body
from graphics.indoor import indoor_faces, navigation
from graphics.trees import draw_sway
from graphics.water import draw_water
from world.geometry import Sway
from math import cos, exp, radians, sin, tau
from time import perf_counter
from world.campus import draw_campus
from world.geometry import Water, face, tint
from world.layout import DECK_HEIGHT, BUILDINGS


water_time = 0.0
water_visible = False


def render_faces(faces):
    """Replay the ordered geometry, retaining colour between adjacent faces."""
    global water_visible
    last = None
    for rgb,poly in faces:
        if isinstance(rgb,Water):
            water_visible = True
            draw_water(rgb,poly,water_time)
            last = None
            continue
        if isinstance(rgb,tuple) and rgb and isinstance(rgb[0], Sway):
            sway, colours = rgb
            eye = getattr(render_faces, "eye", (0,0,25))
            draw_sway(sway, colours, poly, water_time, eye, getattr(render_faces, "sway", False))
            last = None
            continue
        a,b,c,d = poly
        if len(rgb)==4:
            if rgb[0] is not last:
                glColor3f(*rgb[0])
            glVertex3f(*a)
            glColor3f(*rgb[1])
            glVertex3f(*b)
            glColor3f(*rgb[2])
            glVertex3f(*c)
            if rgb[3] is not rgb[2]:
                glColor3f(*rgb[3])
            last = rgb[3]
        else:
            if rgb is not last:
                glColor3f(*rgb)
            last = rgb
            glVertex3f(*a)
            glVertex3f(*b)
            glVertex3f(*c)
        glVertex3f(*d)


def skyline(campus):
    # Hazy overlapping ridges. Higher-frequency ripples break up straight edges.
    for layer in range(2):
        radius = 3920-1110*layer
        def ridge(t):
            z = (325-142*layer+84*sin(7*t+layer)+54*cos(13*t)
                 +18*sin(29*t+layer)+11*cos(43*t))
            return radius*cos(t),radius*sin(t),z
        def haze(x,y,z,base=(0xa4bbc0,0x79968a)[layer]):
            return tint(base,.95+.00022*z+.025*cos(x*.007+y*.003))
        for i in range(128):
            l,r = ridge(i*tau/128),ridge((i+1)*tau/128)
            face(campus, haze,(*l[:2],-100),(*r[:2],-100),r,l)
    # The cloud banks sit on tangent planes with rounded, irregular outlines.
    def mist(x,y,z):
        return tint(0xfffdf8,min(1,.90+.00011*z))
    for i in range(11):
        a = i*tau/11
        x,y,z = 2970*cos(a),2970*sin(a),765+220*sin(7*a)
        def rim(j):
            t = tau*j/28
            u = 378*cos(t)
            v = (117+32*cos(7*t+i)+24*sin(5*t))*sin(t)
            return x-u*sin(a),y+u*cos(a),z+max(v,v*.36)
        for j in range(28):
            face(campus, mist,(x,y,z),rim(j),rim(j+1),(x,y,z))


scene = None


last_frame = 0.0


@lru_cache(maxsize=1)
def visible_faces(eye,a,p,aspect=1.25):
    # Stationary views only need new water vertices, not another BSP traversal.
    planes = visibility.frustum(eye,a,p,aspect)
    ordered = []
    visibility.paint(horizon,eye,ordered,planes)
    # The two solid stretches of wall hide much of the campus from the porch.
    walls = ()
    if eye[1]<GATE_Y-8:
        walls = ((685*side,GATE_Y,1210,16,29) for side in (-1,1))
    visibility.paint_cells(scene,eye,ordered,planes,BUILDINGS.values(),walls=walls)
    return ordered


def display(camera, creator, viewport,play=None):
    global water_time,last_frame,water_visible
    water_visible = False
    last_frame = perf_counter()
    water_time = last_frame
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0,0,viewport.width,viewport.height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    if creator.active and not creator.landing:
        creator.draw(HALL_BY_GENDER[creator.student.gender], viewport)
        if play and play.rows():
            gameplay.overlay(viewport)
            gameplay.panel(play.rows())
            glEnd()
        glutSwapBuffers()
        return
    if creator.prefs.fov != visibility.VERTICAL_FOV:
        visibility.VERTICAL_FOV = creator.prefs.fov
        visible_faces.cache_clear()
    gluPerspective(visibility.VERTICAL_FOV,viewport.aspect,0.5,6000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    eye = camera.x,camera.y,camera.player.eye_height
    a,p = radians(camera.heading),radians(camera.pitch)
    if creator.landing:
        wide=min(1,viewport.padding[0]/230)
        eye=(-125+43*wide,-410-60*wide,75+21*wide)
        a,p=radians(-3-7*wide),radians(-4-6*wide)
    glBegin(GL_QUADS)
    # Fill the viewport before applying the world camera.
    for j in range(16):
        low,high = (j-8)*.1,(j-7)*.1
        for u,v in ((-1,low),(1,low),(1,high),(-1,high)):
            elevation = max(0,sin(p)+v*cos(p))
            t = 1-exp(-2.4*elevation)
            glColor3f(1-.59*t,.87-.21*t,.79+.12*t)
            glVertex3f(u*viewport.aspect,v,-1)
    glEnd()
    gluLookAt(*eye,eye[0]+sin(a)*cos(p),eye[1]+cos(a)*cos(p),eye[2]+sin(p),0,0,1)
    glBegin(GL_QUADS)
    room = None if creator.landing else camera.player.room
    render_faces.eye = eye
    render_faces.sway = bool(play and play.view) and not creator.landing
    if room is None:
        render_faces(visible_faces(eye,a,p,viewport.aspect))
    else:
        render_faces(indoor_faces(room,eye,a,p,viewport.aspect))
    glEnd()
    if creator.landing:
        from graphics.landing import draw
        draw(viewport,creator)
        glutSwapBuffers()
        return
    if play and play.view:
        gameplay.actors(camera,play.view,last_frame)
    draw_body(camera)
    if play and play.view:
        gameplay.hud(viewport,play.view,camera.heading)
        if play.briefing:
            gameplay.briefing(viewport,play.view)
        elif play.view.get("overlay"):
            gameplay.dashboard(viewport,play.view)
    else:
        navigation(camera.player,viewport)
    glutSwapBuffers()


def can_face_camera(item):
    # A level walking camera can never see the back of an opaque floor or roof.
    # Animated water can cross eye height and must keep all its resting geometry.
    (a,b,c,d),material,_ = item
    # Retain horizontal faces visible from either deck or ground during a step.
    eye = EYE_HEIGHT + (DECK_HEIGHT+.12 if c>0 else -.12)
    sway = isinstance(material, Sway) or (isinstance(material, tuple) and material and type(material[0]).__name__=="Sway")
    return a!=0 or b!=0 or c*eye+d>=0 or isinstance(material,Water) or sway


def prepare_map(campus):
    draw_campus(campus)
    ground, objects = [], []
    for item in campus.geometry:
        if all(v[2]==0 for v in item[2]):
            if item[0][2] > 0:
                ground.append(item)
        elif can_face_camera(item):
            objects.append(item)
    campus.geometry.clear()
    campus.distant = True
    draw_campus(campus)
    campus.distant = False
    simple = [item for item in campus.geometry if can_face_camera(item) and any(v[2]!=0 for v in item[2])]
    far_ground = [item for item in campus.geometry if item[0][2]>0 and all(v[2]==0 for v in item[2])]
    campus.geometry.clear()
    return ((visibility.cells(ground,ground=True),visibility.cells(far_ground,ground=True)),
            (visibility.cells(objects),visibility.cells(simple)))


def prepare(campus):
    global horizon, scene
    skyline(campus)
    horizon = visibility.build(campus.geometry)
    campus.geometry.clear()
    scene = prepare_map(campus)
    visible_faces.cache_clear()
    visibility.packed.cache_clear()
