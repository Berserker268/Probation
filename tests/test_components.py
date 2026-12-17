"""State isolation checks for the campus and camera."""
import unittest

from config import START
from graphics.camera import Camera
from world.state import Campus, solid_circle


class ComponentTests(unittest.TestCase):
    def test_two_campuses_do_not_share_solids(self):
        first, second = Campus(), Campus()
        solid_circle(first, 10, 20, 30)
        self.assertEqual(first.prop_circles, [(10, 20, 30)])
        self.assertEqual(second.prop_circles, [])

    def test_camera_replay(self):
        campus = Campus()
        moving, stationary = Camera(), Camera()
        for _ in range(200):
            moving.advance(campus, .02, 2, -1, 1, .5)
        self.assertEqual((moving.x, moving.y), (91, -1067))
        self.assertAlmostEqual(moving.heading, 52)
        self.assertAlmostEqual(moving.pitch, 26)
        self.assertEqual((stationary.x, stationary.y, stationary.heading, stationary.pitch), START)
