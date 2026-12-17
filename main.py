"""GLUT entry point and input routing for Probation."""
from OpenGL.GLUT import (
    GLUT_DEPTH, GLUT_DOUBLE, GLUT_RGB, glutCreateWindow,
    glutDisplayFunc, glutIdleFunc, glutInit, glutInitDisplayMode,
    glutInitWindowSize, glutKeyboardFunc, glutMainLoop, glutMouseFunc,
    glutPostRedisplay,
)
from config import START
from graphics import renderer
from graphics.camera import Camera
from graphics.viewport import Viewport
from graphics.creator import Creator
from math import hypot
from systems.controls import Controls
from time import perf_counter, sleep
from world.layout import hall_spawn
from world.state import Campus


controls = None
viewport = Viewport()
campus = Campus()
camera = Camera()
creator = Creator()


def enter_campus():
    creator.drag = None
    creator.active = False
    camera.x,camera.y,_ = hall_spawn(creator.student.gender)
    camera.heading = 90 if camera.x<0 else -90
    camera.pitch = camera.vx = camera.vy = 0.0
    glutPostRedisplay()


def keyboard(key, x, y):
    if creator.active:
        if key == b'\r':
            enter_campus()
        return
    if key == b'\x1b':
        controls.release()
    elif key.lower() == b'r':
        camera.x, camera.y, camera.heading, camera.pitch = START
        camera.vx = camera.vy = 0.0
        glutPostRedisplay()


def mouse(button, state, x, y):
    if button == 0 and state != 0:
        creator.drag = None
    if button == 0 and state == 0:
        if creator.active:
            creator.click(*viewport.menu_point(x,y))
            if creator.active:
                glutPostRedisplay()
            else:
                enter_campus()
            return
        controls.capture()


def idle():
    if creator.active:
        if creator.drag is not None:
            point = controls.drag_position()
            if point is None:
                creator.drag = None
            else:
                creator.rotate(viewport.menu_point(*point)[0])
        if creator.tick():
            glutPostRedisplay()
        else:
            sleep(.001 if creator.drag is not None else .008)
        return
    if renderer.water_visible and perf_counter()-renderer.last_frame >= 1/30:
        glutPostRedisplay()
    sample = controls.poll()
    if sample is None:
        if controls.center is None:
            camera.vx = camera.vy = 0.0
        return
    dt,dx,dy,forward,right = sample
    if dx or dy or forward or right or hypot(camera.vx,camera.vy) > .01:
        camera.advance(campus, *sample)
        glutPostRedisplay()


def display():
    global viewport
    size = controls.client_size()
    if not size:
        return
    if size != (viewport.width, viewport.height):
        creator.drag = None
        viewport = Viewport(*size)
        if controls.center is not None:
            controls.capture()
    renderer.display(camera, creator, viewport)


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
    glutMouseFunc(mouse)
    glutIdleFunc(idle)
    try:
        glutMainLoop()
    finally:
        controls.release()


if __name__ == "__main__":
    main()
