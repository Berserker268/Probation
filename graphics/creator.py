"""Launch menu and appearance selection."""
from OpenGL.GL import (
    GL_MODELVIEW, GL_QUADS, glBegin, glEnd,
    glLoadIdentity, glMatrixMode, glTranslatef, glVertex3f,
)
from OpenGL.GLU import gluOrtho2D
from graphics.lettering import text
from config import BUILDING_NAMES
from entities.student import Student
from systems.preferences import Preferences
from graphics.character import portrait
from graphics.palette import (
    INK, JACKETS, PAPER,
    HAIR_COLORS, SKIN, STYLES, color,
)
from math import cos, sin, tau, exp
from time import perf_counter


NAVY, GOLD, RED = 0x202e48, 0xffc54b, 0xd8543d


class Creator:
    def __init__(self,landing=False):
        self.page="title"
        self.prefs=Preferences.load()
        self.save_failed=False
        self.landing=landing
        self.hover=None
        self.choice="solo"
        self.student = Student()
        self.turn = 0
        self.shown = 0
        self.last_tick = perf_counter()
        self.started = self.last_draw = None
        self.drag = None
        self.full = False
        self.active = True

    def options(self):
        for name,values,y,width in (("gender",("female","male"),206,174),
                                    ("skin",SKIN,290,66),("hair",STYLES,374,114),
                                    ("hair_color",HAIR_COLORS,458,84),
                                    ("jacket",JACKETS,542,66)):
            for i,value in enumerate(values):
                yield name, value if name=="gender" else i, value, 582+i*(width+6), y, width

    def tick(self):
        """Smooth small pointer jumps on the shortest arc, including 359 to 0."""
        now = perf_counter()
        dt = min(.04,now-self.last_tick)
        self.last_tick = now
        delta = (self.turn-self.shown+180)%360-180
        if abs(delta)<.04:
            self.shown = self.turn
            return self.last_draw is not None and now-self.last_draw >= 1/30
        self.shown = (self.shown + delta*(1-exp(-35*dt)))%360
        return True

    def rotate(self, x):
        if self.drag is None:
            return False
        start, angle = self.drag
        updated = (angle + (x-start)*.75) % 360
        changed = updated != self.turn
        self.turn = updated
        return changed

    def click(self,x,y):
        self.drag = None
        if 0 <= x < 524 and 75 <= y < 651:
            self.drag = x, self.turn
            return
        for name,index,value,left,top,width in self.options():
            if left<=x<left+width and top<=y<top+50:
                setattr(self.student,name,index)
                return
        if 674<=y<730:
            if 582<=x<936:
                self.active = False
            elif 93<=x<159:
                self.turn = (self.turn-15)%360
            elif 365<=x<431:
                self.turn = (self.turn+15)%360
            elif 169<=x<355:
                self.full = not self.full

    def draw(self, hall, viewport):
        dx, dy = viewport.padding
        gluOrtho2D(-dx,1000+dx,800+dy,-dy)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        offset=viewport.pane_offset
        glTranslatef(-offset,0,0)
        glBegin(GL_QUADS)
        backdrop(offset,dy)
        if self.full:
            oval(262,639,102,10,0x283952)
        glEnd()
        self.last_draw = perf_counter()
        if self.started is None:
            self.started = self.last_draw
        portrait(self.student,self.shown,self.full,self.last_draw-self.started)
        glBegin(GL_QUADS)
        rect(-offset,651,524+dx,149+dy,NAVY)
        for x,w in ((93,66),(169,186),(365,66)):
            rect(x,674,w,56,0x344968)
        text(126,712,"<",PAPER,22,True)
        text(398,712,">",PAPER,22,True)
        text(262,712,"Portrait" if self.full else "Full body",PAPER,19,True)
        text(262,770,"Hold left click + drag to turn",GOLD,14,True)
        glEnd()
        glLoadIdentity()
        glTranslatef(offset,0,0)
        glBegin(GL_QUADS)
        rect(524-offset,-dy,476+dx,800+2*dy,NAVY)
        rect(545,98,428,548,0x111925)
        rect(540,92,428,548,0xfff1d4)
        rect(540,92,428,10,GOLD)
        rect(559,118,5,41,RED)
        rect(582,680,354,56,0x9b592c)
        rect(582,674,354,56,GOLD)
        for i in range(3):
            rect(884+i*18,129,10,22,RED)
        for name,index,value,x,y,w in self.options():
            selected = getattr(self.student,name)==index
            rect(x,y,w,50,NAVY if selected else 0xe5d6b9)
            if isinstance(value,int):
                rect(x+3,y+3,w-6,44,PAPER)
                rect(x+6,y+6,w-12,38,value)
                if selected:
                    oval(x+w/2,y+25,8,8,PAPER)
                    oval(x+w/2,y+25,4,4,NAVY)
        text(761,76,"PROBATION",RED,43,True)
        text(758,72,"PROBATION",GOLD,43,True)
        text(582,149,"Choose your look",NAVY,21)
        text(582,624,"Home hall   /   "+BUILDING_NAMES[hall],NAVY,16)
        for y,label in ((196,"Gender"),(280,"Skin tone"),(364,"Hair style"),
                        (448,"Hair color"),(532,"Jacket")):
            text(582,y,label,NAVY,15)
        for name,index,value,x,y,w in self.options():
            if isinstance(value,str):
                selected = getattr(self.student,name)==index
                text(x+w/2,y+34,value,PAPER if selected else NAVY,17,True)
        text(759,770,"ESC   /   BACK TO TITLE",PAPER,15,True)
        text(759,713,{"solo":"Enter campus","host":"Host LAN","join":"Join LAN"}[self.choice]+"  >>",NAVY,22,True)
        glEnd()


def rect(x,y,w,h,rgb):
    color(rgb)
    for u,v in ((x,y),(x+w,y),(x+w,y+h),(x,y+h)):
        glVertex3f(u,v,0)


def oval(x,y,w,h,rgb):
    color(rgb)
    for i in range(32):
        for j in (i,i+1):
            glVertex3f(x+w*cos(tau*j/32),y+h*sin(tau*j/32),0)
        glVertex3f(x,y,0)
        glVertex3f(x,y,0)


def backdrop(dx,dy):
    """Evening light behind a silhouette of the campus clock tower."""
    for light,y in ((0x537994,-dy),(0xffbd80,460)):
        color(light)
        for x in ((-dx,524+dx) if y<460 else (524+dx,-dx)):
            glVertex3f(x,y,0)
    rect(-dx,460,524+2*dx,201,0xffbd80)
    oval(370,238,136,136,0xffdf9b)
    for x,y in ((-dx+40,167),(354,292),(42,228)):
        oval(x,y,104,6,0xffe5bb)
        oval(x+25,y-6,42,9,0xffe5bb)
    rect(-dx,413,524+2*dx,242,0x645875)
    for i in range(-int(dx/44)-1,13+int(dx/44)):
        rect(i*44,386-22*cos(i*2),46,96,0x645875)
        rect(i*44+9,422,11,23,0xffc477)
    tower = 0x384562
    rect(28,317,100,234,tower)
    rect(21,311,114,9,NAVY)
    color(NAVY)
    for x,y in ((18,311),(78,260),(78,260),(138,311)):
        glVertex3f(x,y,0)
    oval(78,366,31,31,NAVY)
    oval(78,366,26,26,0xffdaa1)
    rect(76,348,4,20,NAVY)
    rect(78,364,14,4,NAVY)
    rect(-dx,504,524+2*dx,150,tower)
    for i in range(-int(dx/60)-1,11+int(dx/60)):
        oval(i*60,501+42*sin(i*3.4),55,72,tower)
