"""Indoor visibility and contextual door hints."""
from functools import lru_cache
from OpenGL.GL import (GL_MODELVIEW, GL_PROJECTION, GL_QUADS, glBegin, glEnd,
                       glLoadIdentity, glMatrixMode)
from OpenGL.GLU import gluOrtho2D
from graphics import visibility
from graphics.creator import rect, NAVY, GOLD
from graphics.lettering import text
from systems.doors import doorway
from config import BUILDING_NAMES
from world.rooms import FLOORS


@lru_cache(maxsize=3)
def floor_tree(room):
    return visibility.build(room.geometry)


def indoor_faces(room,eye,yaw,pitch,aspect):
    faces = []
    planes = visibility.frustum(eye,yaw,pitch,aspect)
    visibility.paint(floor_tree(room),eye,faces,planes)
    return faces


def navigation(player,viewport):
    action = doorway(player)
    room = player.room
    if not action and not room:
        return
    dx,dy = viewport.padding
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-dx,1000+dx,800+dy,-dy)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glBegin(GL_QUADS)
    if room:
        label = BUILDING_NAMES[room.name]+" / "+FLOORS[room.level]+" FLOOR"
        rect(18-dx,18-dy,370,38,NAVY)
        text(32-dx,44-dy,label,GOLD,15)
    if action:
        rect(320,708,360,52,NAVY)
        rect(330,716,38,36,GOLD)
        text(349,744,"E",NAVY,19,True)
        text(530,742,action[0],GOLD,17,True)
    glEnd()
