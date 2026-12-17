"""Resize checks for the creator and perspective camera."""
import unittest

from graphics.viewport import Viewport
from graphics.visibility import frustum, outside


class ViewportTests(unittest.TestCase):
    def test_clicks_after_maximizing_and_restoring(self):
        for w,h in ((1900,1055),(1920,1080),(800,900),(1000,800)):
            view = Viewport(w,h)
            scale = min(w/1000,h/800)
            x,y = view.menu_point(w/2+210*scale,h/2+300*scale)
            self.assertAlmostEqual(x,710)
            self.assertAlmostEqual(y,700)

    def test_wide_camera_keeps_side_scenery(self):
        point = ((110,110),(100,100),(0,0))
        self.assertTrue(outside(point,frustum((0,0,0),0,0,1.25)))
        self.assertFalse(outside(point,frustum((0,0,0),0,0,16/9)))
