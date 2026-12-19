"""GLUT entry point and input routing for Probation."""
from OpenGL.GLUT import (
    GLUT_DEPTH, GLUT_DOUBLE, GLUT_RGB, GLUT_KEY_F11, glutSpecialFunc, glutCreateWindow,
    glutDisplayFunc, glutIdleFunc, glutInit, glutInitDisplayMode,
    glutInitWindowSize, glutKeyboardFunc, glutMainLoop, glutMouseFunc,
    glutPostRedisplay,
)
from graphics import renderer
from graphics.camera import Camera
from graphics.viewport import Viewport
from graphics.creator import Creator
from systems.controls import Controls
from systems.play import Play
from time import sleep, perf_counter
from graphics.landing import pick
from world.layout import hall_spawn

from world.state import Campus


controls = None
viewport = Viewport()
campus = Campus()
camera = Camera()
creator = Creator(landing=True)
play = Play(campus)


def enter_campus():
    creator.drag = None
    creator.active = False
    play.local(creator.student)
    camera.player=play.user.camera.player
    camera.heading=play.user.camera.heading
    camera.pitch=0
    play.user.camera=camera
    glutPostRedisplay()


def choose(mode):
    if not mode:
        return
    creator.hover=None
    if mode=="quit":
        controls.request_close()
        return
    if mode in ("settings","exit"):
        creator.page=mode
    elif mode=="back":
        creator.page="title"
    elif mode in ("solo","host","join"):
        creator.choice=mode
        creator.landing=False
    else:
        creator.prefs.adjust(mode)
        creator.save_failed=not creator.prefs.save()
    glutPostRedisplay()


def confirm():
    creator.active=True
    creator.drag=None
    if creator.choice=="join":
        play.mode="join"
    elif creator.choice=="host":
        try:
            play.local(creator.student,True)
            camera.player=play.user.camera.player
            camera.heading=play.user.camera.heading
            camera.pitch=0
            play.user.camera=camera
        except OSError:
            play.close()
            play.error="HOST PORT BUSY"
    else:
        enter_campus()
    glutPostRedisplay()


def special_key(key,x,y):
    if key==GLUT_KEY_F11:
        controls.toggle_fullscreen()
        glutPostRedisplay()


def keyboard(key,x,y):
    k=key.decode("ascii","ignore").lower()
    if creator.landing:
        shortcuts={
            "title":{"h":"host","j":"join","\r":"solo","s":"settings","\x1b":"exit"},
            "settings":{"r":"reset","\x1b":"back"},
            "exit":{"y":"quit","\x1b":"back"},
        }
        choose(shortcuts[creator.page].get(k))
        return
    if creator.active:
        if play.mode!="creator" or play.error:
            play.menu(k,creator,camera)
        elif k=="\x1b":
            creator.landing=True
            creator.drag=None
        elif k=="\r":
            confirm()
    elif k=="\x1b":
        controls.release()
    else:
        play.key(k)
    glutPostRedisplay()


def mouse(button, state, x, y):
    if creator.landing:
        if button==0 and state==0:
            choose(pick(*viewport.menu_point(x,y),creator.page,viewport))
        return
    if creator.active and (play.mode!="creator" or play.error):
        return
    if not creator.active and isinstance(controls.center,tuple):
        if button==0:
            play.aim=state==0
        elif button==2 and state==0:
            play.key("throw")
        return
    if button == 0 and state != 0:
        creator.drag = None
    if button == 0 and state == 0:
        if creator.active:
            creator.click(*viewport.creator_point(x,y))
            if creator.active:
                glutPostRedisplay()
            else:
                confirm()
            return
        controls.capture()


def idle():
    if creator.landing:
        point=controls.pointer()
        hover=pick(*viewport.menu_point(*point),creator.page,viewport) if point else None
        if hover!=creator.hover or perf_counter()-renderer.last_frame>=1/24:
            creator.hover=hover
            glutPostRedisplay()
        else:
            sleep(.004)
        return
    if creator.active and play.mode!="creator":
        if play.update(camera,creator,controls,None):
            glutPostRedisplay()
        sleep(.003)
        return
    if creator.active:
        if creator.drag is not None:
            point = controls.drag_position()
            if point is None:
                creator.drag = None
            else:
                creator.rotate(viewport.creator_point(*point,dragging=True)[0])
        if creator.tick():
            glutPostRedisplay()
        else:
            sleep(.001 if creator.drag is not None else .008)
        return
    sample=controls.poll()
    if play.update(camera,creator,controls,sample):
        glutPostRedisplay()


def display():
    global viewport
    size = controls.client_size()
    if not size:
        return
    if size != (viewport.width, viewport.height):
        creator.drag = None
        viewport = Viewport(*size)
        if isinstance(controls.center,tuple):
            controls.capture()
    renderer.display(camera, creator, viewport,play)


def main():
    global controls
    renderer.prepare(campus)
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(viewport.width, viewport.height)
    glutCreateWindow(b"Probation | Click to look | Esc to release")
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    controls = Controls()
    glutSpecialFunc(special_key)
    controls.toggle_fullscreen()
    glutMouseFunc(mouse)
    glutIdleFunc(idle)
    try:
        glutMainLoop()
    finally:
        play.close()
        controls.release()


if __name__ == "__main__":
    main()
