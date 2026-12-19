"""Headless local body, drawn in the same world projection as the campus."""
from math import cos, sin, tau, hypot
from OpenGL.GL import (GL_QUADS, glBegin, glEnd, glPushMatrix, glPopMatrix,
                       glTranslatef, glRotatef, glVertex3f)

from graphics.body import GOLD, LEATHER, SHORTS
from graphics.palette import INK, JACKETS, PAPER, SKIN, color

CIRCLE = tuple((sin(tau*i/16),cos(tau*i/16)) for i in range(16))


def loft(rows):
    """Ascending sections. Draw from the floor up, nearest surfaces last."""
    previous = None
    for z,x,y,w,d,rgb in rows:
        ring = [(x+w*u,y+d*v,z) for u,v in CIRCLE]
        if previous:
            for i,(u,v) in enumerate(CIRCLE):
                color(rgb,.83+.12*v-.1*u)
                for point in (previous[i-1],previous[i],ring[i],ring[i-1]):
                    glVertex3f(*point)
        previous = ring
    # Close the section facing the eyes, including when a knee bends.
    color(rgb,.92)
    for i,point in enumerate(previous):
        glVertex3f(*previous[i-1])
        glVertex3f(*point)
        glVertex3f(x,y,z)
        glVertex3f(x,y,z)


def step_pose(player, side):
    swing = side*sin(player.phase)
    lift = max(0,side*cos(player.phase))*hypot(player.stride,player.strafe)
    return (side*2.38+.78*swing*player.strafe,
            1.05+1.48*swing*player.stride,1.06*lift)


def leg(player,side,skin):
    x,y,z = step_pose(player,side)
    toe = x+side*.22
    knee = side*2.12+(x-side*2.38)*.48
    bend = y*.52-.3+.42*z
    loft([(z,toe,y+.78,1.34,2.36,INK),
          (z+.45,toe,y+.78,1.44,2.43,INK),
          (z+1.28,toe,y+.78,1.44,2.43,LEATHER),
          (z+1.65,toe,y+.56,1.37,2.17,LEATHER),
          (z+2.2,x,y,1.25,1.47,LEATHER),
          (z+2.26,x,y,1.04,1.21,LEATHER),
          (z+3.35,x,y,1.08,1.19,PAPER),
          (z+3.62,x,y,1.08,1.19,INK),
          (z+3.98,x,y,1.09,1.22,PAPER),
          (z+4.25,x,y,1.1,1.23,INK),
          (z+4.64,x,y,1.11,1.24,PAPER),
          (z+4.66,x,y,.99,1.09,PAPER),
          (6.4+z,knee,bend,1.26,1.37,skin),
          (7.7+z,knee,bend-.26,1.34,1.44,skin),
          (8.7+z*.7,knee,bend-1.25,1.48,1.56,skin)])
    for i in range(2):
        v = y+1.85+i*.39
        color(0xe7c696)
        for dx,dy in ((-.72,0),(.72,0),(.72,.18),(-.72,.18)):
            glVertex3f(x+dx,v+dy,z+1.96-.19*i)
    loft([(8.25+z*.65,knee,bend-2.22,1.68,1.83,SHORTS),
          (9+z*.55,knee,bend-2.48,1.7,1.9,SHORTS),
          (12,side*1.46,-4.35,2.04,2.34,SHORTS)])


def arm_swing(player, side):
    """Opposite arm leads as the same-side foot steps back."""
    gait = player.stride if abs(player.stride)>.04 else .55*hypot(player.stride, player.strafe)
    return -side*sin(player.phase)*gait


def hand_pose(player, side):
    swing = arm_swing(player, side)
    bob = .18*hypot(player.stride, player.strafe)*sin(player.phase*2)
    return side*3.15, 5.4+2.2*swing, 21.6+bob+.35*swing


def arm(player,side,skin,jacket):
    # Opposite arm swings forward as the same-side foot travels back.
    swing = arm_swing(player, side)
    x,y = side*5.1,.22+2.15*swing
    for finger in (-1,0,1):
        u = x+.52*finger
        loft([(8.2+abs(finger)*.27,u,y,.08,.14,skin),
              (8.52+abs(finger)*.27,u,y,.33,.53,skin),
              (9.6,u,y,.35,.59,skin)])
    loft([(8.96,x,y,.7,.64,skin),(9.65,x,y,.99,.83,skin),
          (10.7,x,y-.15,.93,.79,skin),(11.3,x,y-.35,.75,.72,skin),
          (14.2,x,-2.3+swing,1.08,1.13,skin),
          (15.25,x,-2.9+swing*.55,1.3,1.36,jacket),
          (15.52,x,-3+swing*.55,1.32,1.36,PAPER),
          (17,side*4,-4,1.37,1.58,jacket),
          (19,side*3.35,-4.4,1.25,1.3,jacket),
          (19.4,side*3.3,-4.4,.05,.05,jacket)])
    thumb = x-side*.78
    loft([(9.35,thumb,y+.45,.13,.15,skin),(9.76,thumb,y+.45,.46,.5,skin),
          (10.6,thumb,y+.28,.4,.44,skin),(10.94,thumb,y,.08,.08,skin)])


def draw_hands(camera):
    """Keep swinging hands in the lower view while walking and looking ahead."""
    player = camera.player
    jacket = JACKETS[player.student.jacket]
    skin = SKIN[player.student.skin]
    glPushMatrix()
    glTranslatef(player.x, player.y, player.ground)
    glRotatef(-camera.heading, 0, 0, 1)
    glBegin(GL_QUADS)
    for side in (-1, 1):
        x, y, z = hand_pose(player, side)
        swing = arm_swing(player, side)
        loft([(z-1.05, x, y, .78, .68, skin),
              (z-.25, x, y, 1.02, .86, skin),
              (z+.7, x, y-.12, .96, .82, skin),
              (z+1.7, x, y-1.05+swing*.4, 1.12, 1.04, jacket),
              (z+2.35, side*2.85, 3.15, 1.22, 1.26, jacket)])
        thumb = x-side*.7
        loft([(z-.2, thumb, y+.38, .16, .18, skin),
              (z+.45, thumb, y+.38, .42, .46, skin),
              (z+1.05, thumb, y+.18, .12, .12, skin)])
    glEnd()
    glPopMatrix()


def draw_body(camera):
    player = camera.player
    if camera.pitch > -32:
        draw_hands(camera)
        return
    jacket = JACKETS[player.student.jacket]
    skin = SKIN[player.student.skin]
    glPushMatrix()
    glTranslatef(player.x,player.y,player.ground)
    glRotatef(-camera.heading,0,0,1)
    glBegin(GL_QUADS)
    for side in (-1,1):
        leg(player,side,skin)
    for side in (-1,1):
        arm(player,side,skin,jacket)
    loft([(11,0,-5.05,3.45,2.6,INK),(12,0,-5.05,3.5,2.65,INK),
          (14,0,-5.1,3.6,2.73,jacket),(17,0,-5.5,4.05,2.85,jacket),
          (19,0,-5.85,4.1,2.8,jacket),(21,0,-5.95,1.75,1.45,jacket)])
    color(GOLD)
    for x,z in ((-.64,11),(.64,11),(.64,12),(-.64,12)):
        glVertex3f(x,-2.32,z)
    color(INK)
    for point in ((0,-2.2,13),(.56,-2.35,14),(.31,-3.05,19),(-.31,-3.05,19),
                  (0,-2.2,13),(-.31,-3.05,19),(-.56,-2.35,14),(0,-2.2,13)):
        glVertex3f(*point)
    glEnd()
    glPopMatrix()
