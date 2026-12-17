from OpenGL.GL import glColor3f


SKIN = (0xffd5b7, 0xe9ae85, 0xc38661, 0x925537, 0x633d30)
JACKETS = (0x296957, 0x38588a, 0x983d4e, 0xb46529, 0x384155)
HAIR_COLORS = (0x231f22, 0x563226, 0xe6b866, 0x884731)  # Black, brunette, blonde, auburn
STYLES = {"female": ("Bun", "Waves", "Bob"), "male": ("Crop", "Quiff", "Curls")}
INK, PAPER, GREEN = 0x173334, 0xfffbf1, 0x146654


def color(rgb,light=1):
    glColor3f(*(min(1,((rgb>>shift)&255)*light/255) for shift in (16,8,0)))
