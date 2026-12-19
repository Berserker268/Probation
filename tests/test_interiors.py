"""Exercise indoor walking routes with the same collision resolver as WASD."""
import unittest
from collections import deque
from math import dist

from graphics.camera import Camera
from systems.collision import bounded_step
from systems.doors import doorway, interior, use_door
from world.layout import BUILDINGS
from world.rooms import LIFT_X


def paths(room):
    """Explore walkable six-unit steps and keep a path back to the lobby."""
    start = room.targets["entrance"]
    parents = {start: None}
    queue = deque([start])
    while queue:
        x,y = queue.popleft()
        for dx,dy in ((6,0),(-6,0),(0,6),(0,-6)):
            neighbor = x+dx,y+dy
            if neighbor in parents:
                continue
            if bounded_step(room,x,y,dx,dy)==neighbor:
                parents[neighbor] = (x,y)
                queue.append(neighbor)
    return parents


class InteriorTests(unittest.TestCase):
    def test_routes_to_every_room_and_back(self):
        for name,spec in BUILDINGS.items():
            for level in range(spec.floors):
                room = interior(name,level)
                parents = paths(room)
                for label,target in room.targets.items():
                    with self.subTest(building=name,level=level,target=label):
                        node = min(parents,key=lambda p:dist(p,target))
                        self.assertLessEqual(dist(node,target),5)
                        while parents[node] is not None:
                            x,y = node
                            u,v = parents[node]
                            self.assertEqual(bounded_step(room,x,y,u-x,v-y),(u,v))
                            node = u,v

    def test_entry_lift_exit(self):
        camera = Camera()
        p = camera.player
        for name,spec in BUILDINGS.items():
            x,y = spec.entrance
            p.place(x,y-40)
            student = p.student
            self.assertTrue(use_door(camera))
            self.assertEqual(p.room.name,name)
            self.assertIsNone(doorway(p))
            for level in range(1,spec.floors):
                p.x,p.y = LIFT_X,18
                self.assertTrue(use_door(camera))
                self.assertEqual(p.room.level,level)
                self.assertIsNone(doorway(p))
            if spec.floors>1:
                p.x,p.y = 0,16
                self.assertTrue(use_door(camera))
                self.assertEqual(p.room.level,0)
            p.x,p.y = 0,16
            self.assertTrue(use_door(camera))
            self.assertIsNone(p.room)
            self.assertEqual((p.x,p.y),(x,y-58))
            self.assertFalse(use_door(camera))
            self.assertIs(student,p.student)

    def test_wall_and_table_block_fast_motion(self):
        room = interior("academic",0)
        self.assertEqual(bounded_step(room,0,36,0,-200),(0,6))
        self.assertLess(bounded_step(room,0,36,0,200)[1],62)
        self.assertGreater(bounded_step(room,77,36,0,50)[1],62)
        self.assertLess(bounded_step(room,94,77,0,100)[1],95)

    def test_reset_leaves_room(self):
        camera = Camera()
        camera.player.place(0,36,room=interior("cafe",0))
        camera.reset()
        self.assertIsNone(camera.player.room)
