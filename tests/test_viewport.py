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

    def test_wide_creator_panes(self):
        for w,h in ((1920,1080),(1914,1044),(1920,1052),(1000,800)):
            view=Viewport(w,h)
            split=w/2+24*view.scale
            self.assertAlmostEqual(view.creator_point(split/2,h/2)[0],262)
            self.assertAlmostEqual(view.creator_point((split+w)/2,h/2)[0],762)
            self.assertGreaterEqual(view.creator_point(split+1,h/2)[0],524)
            self.assertAlmostEqual(view.creator_point(split+1,h/2,True)[0]-
                                   view.creator_point(split-1,h/2,True)[0],2/view.scale)

    def test_title_settings_hit_areas(self):
        from graphics.landing import pick
        for w,h in ((1920,1080),(1914,1044),(1000,800)):
            view=Viewport(w,h)
            offset,width=view.title_layout
            self.assertEqual(pick(offset+72,355,"settings",view),"speed<")
            self.assertEqual(pick(offset+width+48,430,"settings",view),"fov>")
            self.assertIsNone(pick(offset+width+64,355,"title",view))
