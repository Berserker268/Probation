"""Animate the pre-sorted lake and fountain vertices."""
from OpenGL.GL import glColor3f, glVertex3f
from config import FOUNTAIN_Y
from math import cos, sin, tau
from world.lake import lake_wave


def draw_water(material,poly,seconds):
    """Animate only the water vertices after the static scene has been sorted."""
    phase = material.phase
    if material.kind in ("lake","glint"):
        glint = material.kind == "glint"
        drift = 4*sin(1.55*seconds+phase) if glint else 0
        shine = (.5+.5*cos(2.1*seconds+phase))**2 if glint else 0
        for x,y,_ in poly:
            x += drift
            y += .53*drift
            z,rgb = lake_wave(x,y,seconds)
            if glint:
                rgb = tuple(c+(.94-c)*shine for c in rgb)
            glColor3f(*rgb)
            glVertex3f(x,y,z)
    elif material.kind in ("ripple","foam","spray"):
        # Each stream has its own impact patch, inside the 60-unit pool.
        u,v = 51*cos(phase),FOUNTAIN_Y+51*sin(phase)
        cycle = (seconds*1.46+phase*2.73)%1
        if material.kind == "spray":
            # Stagger tiny ballistic splashes around the impact point.
            angle = material.direction
            t = (seconds*(2.7+.35*sin(angle))+phase+angle*.63)%1
            reach = 4.8*t
            dx,dy = reach*cos(angle),reach*sin(angle)
            dz = (3.8+1.6*cos(3*angle))*4*t*(1-t)
            size = min(1,10*t,10*(1-t))
            glColor3f(.82,.97,1)
            for x,y,z in poly:
                glVertex3f(x+dx,y+dy,14+(z-14)*size+dz)
            return
        if material.kind == "foam":
            scale = 1+.13*sin(seconds*12+phase)+.08*cos(seconds*17-phase)
            glColor3f(.74,.94,.96)
        else:
            scale = (2+6*cycle)/6
            brightness = sin(cycle*tau/2)**2
            glColor3f(.28+.43*brightness,.61+.31*brightness,.65+.31*brightness)
        for x,y,z in poly:
            glVertex3f(u+(x-u)*scale,v+(y-v)*scale,z)
    elif material.kind == "column":
        scale = 1+.16*sin(seconds*3.3)+.08*sin(seconds*6.6)
        for x,y,z in poly:
            gleam = .5+.5*sin(seconds*7-z*.3)
            glColor3f(.45+.35*gleam,.83+.15*gleam,.97)
            glVertex3f(x,y,52+(z-52)*scale)
    else:
        for x,y,z in poly:
            rgb,position = jet_sample(x,y,z,phase,seconds)
            glColor3f(*rgb)
            glVertex3f(*position)


def jet_sample(x,y,z,angle,seconds):
    """Sample pressure at launch time so waves travel with the stream."""
    dx,dy = cos(angle),sin(angle)
    t = max(0,min(1,(x*dx+(y-FOUNTAIN_Y)*dy)/51))
    launch = seconds-1.45*t
    pressure = 2.3*sin(3.1*launch+angle)+.9*sin(5.7*launch-angle)
    lift = pressure*4*t*(1-t)
    gleam = (.5+.5*cos(13*launch+angle+.6*sin(7*launch)))**3
    froth = t**6
    light = .32*gleam+.21*froth
    return (.36+light,.74+.47*light,.92+.15*light),(x,y,z+lift)
