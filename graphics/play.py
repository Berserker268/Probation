"""In-world students plus a resolution-independent classroom HUD."""
from math import atan2, degrees, dist, sin, radians, cos
from OpenGL.GL import (GL_MODELVIEW, GL_PROJECTION, GL_QUADS, glBegin, glEnd,
    glLoadIdentity, glMatrixMode, glPushMatrix, glPopMatrix, glTranslatef,
    glRotatef, glScalef)
from OpenGL.GLU import gluOrtho2D
from graphics.body import SOLE
from graphics.character import model
from graphics.creator import rect, NAVY, GOLD, RED
from graphics.palette import PAPER, GREEN
from graphics.first_person import loft
from graphics.lettering import text, LETTERS
from entities.student import Student

# Numeric glyphs for the subset font bundled with the creator.
DIGITS=("75557","26227","71747","71717","55711","74717","74757","71111",
        "75757","75717","00002")


def label(x,y,s,colour=PAPER,size=16,center=False,max_width=710):
    s=s.upper()
    width=sum(LETTERS[ch][0] if ch in LETTERS else 440 for ch in s)/680
    size=min(size,max_width/max(1,width))
    if center:
        x-=size*width/2
    start=x
    run=""
    for ch in s+" ":
        if ch in LETTERS:
            run+=ch
            x+=LETTERS[ch][0]*size/680
            continue
        if run:
            text(start,y,run,colour,size)
        unit=size*.15
        if ch in "0123456789.":
            for row,mask in enumerate(DIGITS[10 if ch=="." else int(ch)]):
                for col in range(3):
                    if int(mask)&(4>>col):
                        rect(x+col*unit,y+(row-5)*unit,unit+.1,unit+.1,colour)
        x+=440*size/680
        start,run=x,""
    if run:
        text(start,y,run,colour,size)


def overlay(viewport):
    dx,dy=viewport.padding
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-dx,1000+dx,800+dy,-dy)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glBegin(GL_QUADS)


def panel(rows):
    h=60+len(rows)*43
    top=400-h/2
    rect(116,top+7,768,h,0x132139)
    rect(116,top,768,h,NAVY)
    rect(116,top,768,5,GOLD)
    for i,row in enumerate(rows):
        label(500,top+50+43*i,row,GOLD if i==0 else PAPER,24 if i==0 else 18,True)


def hud(viewport,v,heading):
    overlay(viewport)
    rect(15,16,335,84,NAVY)
    rect(15,16,5,84,GOLD)
    label(32,47,v["status"],GOLD,20)
    label(32,80,v["title"],size=16,max_width=300)
    rect(370,16,614,84,NAVY)
    label(389,45,"OBJECTIVE     /     T   JOURNAL     /     TEAM "+str(v["team"]),GOLD,15)
    label(389,80,v["target"],size=18,max_width=490)
    if v["bearing"] is not None:
        angle=(v["bearing"]-heading+180)%360-180
        label(928,77,"GO" if abs(angle)<10 else ">>" if angle>0 else "<<",GOLD,21,True)
    rect(16,693,245,91,NAVY)
    for y,title,value,colour in ((719,"SPRINT",v["stamina"],0x6de0b0),(747,"RISK",v["risk"],RED)):
        label(29,y,title,size=14)
        rect(105,y-10,135,8,0x475776)
        rect(105,y-10,1.35*value,8,colour)
    label(29,772,"HAND / "+(v["item"] or "EMPTY"),GOLD,14)
    if v["aim"]:
        rect(491,399,18,2,PAPER)
        rect(499,391,2,18,PAPER)
    if v["rows"]:
        panel(v["rows"])
    if v["prompt"] and not v["finished"]:
        rect(298,705,404,54,NAVY)
        rect(309,714,38,36,GOLD)
        label(328,740,"E",NAVY,20,True)
        label(521,739,v["prompt"],PAPER,18,True,328)
    if v["note"]:
        rect(277,636,446,42,RED)
        label(500,665,v["note"],PAPER,16,True,425)
    glEnd()


def actors(camera,v,seconds):
    eye=(camera.x,camera.y)
    for point,role,heading,phase,look,height in sorted(v["actors"],key=lambda a:-dist(eye,a[0])):
        x,y=point
        bearing=degrees(atan2(camera.x-x,camera.y-y))
        if dist(point,eye)<(12 if role in ("teacher","student","peer","dummy") else 8) or cos(radians(bearing-camera.heading))>.1:
            continue
        glPushMatrix()
        glTranslatef(x,y,height)
        if role in ("FOOD","PAPER","ASSIGNMENT"):
            rgb={"FOOD":RED,"PAPER":PAPER,"ASSIGNMENT":GOLD}[role]
            glScalef(.52,.52,.52)
            glBegin(GL_QUADS)
            loft([(0,0,0,2,2,rgb),(3,0,0,3,3,rgb),(5,0,0,.2,.2,rgb)])
            glEnd()
        else:
            teacher=role=="teacher"
            s=Student(**look) if look else Student("male" if teacher else "female",
                                                  1,0 if teacher else 2,4 if teacher else 3,0)
            scale=.335 if teacher else .302
            glRotatef(180-heading,0,0,1)
            glRotatef(90,1,0,0)
            glScalef(scale,scale,scale)
            glTranslatef(0,-SOLE+abs(sin(phase))*2,0)
            model(s.gender,s.skin,s.jacket,s.hair,True,s.hair_color).draw(
                bearing-heading,seconds,phase)
            if teacher:
                glBegin(GL_QUADS)
                rect(-6,198,12,4,RED)
                glEnd()
        glPopMatrix()
