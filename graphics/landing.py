"""Title artwork over the live campus. All positions are in menu space."""
from OpenGL.GL import (GL_QUADS, glBegin, glEnd, glPushMatrix, glPopMatrix,
                       glTranslatef, glRotatef, glVertex3f)
from graphics.creator import NAVY, GOLD, RED, rect
from graphics.palette import PAPER, color
from graphics.lettering import text
from graphics.play import overlay, label

OPTIONS=(("solo","PLAY SOLO","ENTER"),("host","HOST LAN","H"),("join","JOIN LAN","J"),
         ("settings","SETTINGS","S"),("exit","EXIT","ESC"))
LEFT,TOP,WIDTH,HEIGHT,STEP=63,339,324,64,81


def pick(x,y,page="title",viewport=None):
    offset,width=viewport.title_layout if viewport else (0,WIDTH)
    x-=offset
    if page=="settings":
        for i,field in enumerate(("speed","fov","invert","reset","back")):
            if LEFT<=x<LEFT+width and TOP+i*STEP<=y<TOP+i*STEP+HEIGHT:
                if i<2:
                    if x<LEFT+45:
                        return field+"<"
                    if x>=LEFT+width-45:
                        return field+">"
                    return None
                return field
        return None
    if page=="exit":
        if LEFT<=x<LEFT+width and TOP+STEP<=y<TOP+STEP+HEIGHT:
            return "quit"
        if LEFT<=x<LEFT+width and TOP+2*STEP<=y<TOP+2*STEP+HEIGHT:
            return "back"
        return None
    for i,(mode,_,_) in enumerate(OPTIONS):
        if LEFT<=x<LEFT+width and TOP+i*STEP<=y<TOP+i*STEP+HEIGHT:
            return mode
    return None


def patch(rgb,a,b,c,d=None):
    color(rgb)
    for x,y in (a,b,c,d or c):
        glVertex3f(x,y,0)


def draw(viewport,creator):
    hover=creator.hover
    overlay(viewport)
    dx,dy=viewport.padding
    offset,width=viewport.title_layout
    edge=offset+width-WIDTH
    for shift,shade in ((8,GOLD),(0,NAVY)):
        patch(shade,(-dx,-dy),(532+edge+shift+dy*.15,-dy),
              (412+edge+shift-dy*.15,800+dy),(-dx,800+dy))
    # Faint notebook ruling and a stitched margin.
    for i in range(-int(dy//32),26+int(dy//32)):
        y=i*32
        rect(-dx,y,531+edge+dx-y*.15,1,0x263651)
    rect(32+offset,-dy,2,800+2*dy,0x743e4c)
    glEnd()
    glPushMatrix()
    glTranslatef(58+offset+(width-WIDTH)/2,248,0)
    glRotatef(-6,0,0,1)
    glBegin(GL_QUADS)
    text(5,8,"PROBATION",0x0e192e,61)
    text(3,5,"PROBATION",RED,61)
    text(0,0,"PROBATION",GOLD,61)
    patch(RED,(0,19),(400,12),(280,22),(8,26))
    # Folded paper plane and broken contrail.
    for i in range(6):
        rect(177+i*21,-93-i*i*.65,12,3,GOLD)
    patch(PAPER,(305,-114),(407,-156),(341,-109))
    patch(0x7592b0,(341,-109),(407,-156),(350,-85))
    patch(0xffe3a2,(346,-103),(407,-156),(380,-80))
    glEnd()
    glPopMatrix()
    glPushMatrix()
    glTranslatef(offset,0,0)
    glBegin(GL_QUADS)
    page=creator.page
    if page=="settings":
        prefs=creator.prefs
        text(LEFT,315,"CAMERA SETTINGS",GOLD,19)
        for i,(field,name,value) in enumerate((
            ("speed","MOUSE SPEED",f"{prefs.sensitivity/100:.2f} X"),
            ("fov","VERTICAL FOV",str(prefs.fov)+" DEG"))):
            y=TOP+i*STEP
            rect(LEFT,y,width,HEIGHT,0x354968)
            for x,arrow in ((LEFT,"<"),(LEFT+width-45,">")):
                hot=hover==field+arrow
                rect(x,y,45,HEIGHT,GOLD if hot else 0x465e83)
                text(x+22,y+41,arrow,NAVY if hot else PAPER,22,True)
            text(LEFT+width/2,y+23,name,PAPER,14,True)
            label(LEFT+width/2,y+50,value,GOLD,19,True)
        options=(("invert","INVERT Y","ON" if prefs.invert else "OFF"),
                 ("reset","DEFAULTS","R"),("back","BACK","ESC"))
        start=2
        if creator.save_failed:
            text(LEFT,759,"SESSION ONLY / SAVE FAILED",GOLD,14)
    elif page=="exit":
        text(LEFT,TOP+39,"EXIT PROBATION",GOLD,26)
        options=(("quit","YES / EXIT","Y"),("back","GO BACK","ESC"))
        start=1
    else:
        options=OPTIONS
        start=0
    for i,(mode,name,key) in enumerate(options,start):
        hot=hover==mode or (not hover and not i)
        x,y=LEFT,TOP+i*STEP
        rect(x,y+5,width,HEIGHT,0x101d33)
        rect(x,y,width,HEIGHT,GOLD if hot else 0x354968)
        if hot:
            rect(x,y,6,HEIGHT,RED)
        text(x+22,y+42,name,NAVY if hot else PAPER,23)
        text(x+width-52,y+39,key,NAVY if hot else GOLD,14,True)
    glEnd()
    glPopMatrix()
