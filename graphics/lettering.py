"""Bold Patrick Hand lettering using cached flat quads, without textures."""
import json
from functools import lru_cache
from pathlib import Path

from OpenGL.GL import glVertex3f
from graphics.palette import color
from graphics.visibility import packed

LETTERS = json.loads((Path(__file__).parents[1]/'fonts'/'lettering.json').read_text())


@lru_cache(maxsize=64)
def lettering(x,y,label,height,center):
    scale = height/680
    glyphs = [LETTERS[ch] for ch in label.upper()]
    if center:
        x -= sum(width for width,_ in glyphs)*scale/2
    vertices = []
    for width,triangles in glyphs:
        for ax,ay,bx,by,cx,cy in triangles:
            for u,v in ((ax,ay),(bx,by),(cx,cy),(cx,cy)):
                vertices.append(packed((x+scale*u,y-scale*v,0)))
        x += width*scale
    return vertices


def text(x,y,label,rgb,height=18,center=False):
    color(rgb)
    for vertex in lettering(x,y,label,height,center):
        glVertex3f(*vertex)
