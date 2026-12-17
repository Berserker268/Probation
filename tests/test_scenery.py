"""Checks for animated lake geometry and repeatable scenery, without a window."""
import unittest
from unittest.mock import patch

import campus as c


class SceneryTests(unittest.TestCase):
    def test_waves_stay_inside_bank_and_below_deck(self):
        for t in (0, .45, 1.75):
            for i,(x,y,z) in enumerate(c.WATER_EDGE):
                a,b,_ = c.WATER_EDGE[i-1]
                self.assertAlmostEqual(c.lake_wave(x,y,t)[0],0)
                self.assertAlmostEqual(c.lake_wave((x+a)/2,(y+b)/2,t)[0],0)
            for x in range(535,666,10):
                self.assertLess(c.lake_wave(x,c.DECK_Y,t)[0],4)

    def test_surface_changes_while_camera_is_stationary(self):
        with patch.object(c,"geometry",[]):
            c.lake_surface()
            surfaces = [(m,p) for _,m,p in c.geometry if isinstance(m,c.Water)]
        self.assertEqual({m.kind for m,_ in surfaces},{"lake","glint"})
        for kind in ("lake","glint"):
            material,poly = next((m,p) for m,p in surfaces if m.kind==kind)
            with patch.object(c,"glVertex3f") as vertex, patch.object(c,"glColor3f") as color:
                c.draw_water(material,poly,0)
                before = vertex.call_args_list[:],color.call_args_list[:]
                vertex.reset_mock()
                color.reset_mock()
                c.draw_water(material,poly,.7)
                self.assertNotEqual(before[0],vertex.call_args_list)
                self.assertNotEqual(before[1],color.call_args_list)

    def test_tree_profiles_keep_trunk_positions(self):
        with patch.object(c,"geometry",[]), patch.object(c,"tree_sites",[]):
            for pine in (False,True):
                c.geometry.clear()
                c.tree(100,200,pine,1.5)
                self.assertEqual(c.tree_sites[-1],(100,200,34.5))
                points = [pt for _,_,poly in c.geometry for pt in poly]
                self.assertTrue(all((x-100)**2+(y-200)**2 <= c.TRUNK_RADIUS**2+1e-6
                                    for x,y,z in points if z<=25))
                c.geometry.clear()
                c.tree(100,200,pine,1.5)
                self.assertEqual(points,[pt for _,_,poly in c.geometry for pt in poly])

    def test_jets_anchor_endpoints_and_move_midstream(self):
        for i in range(8):
            a = c.tau*i/8
            for t in (0,.5,1):
                point = (51*t*c.cos(a),c.FOUNTAIN_Y+51*t*c.sin(a),65+88*t-139*t*t)
                heights = [c.jet_sample(*point,a,j/10)[1][2] for j in range(15)]
                if t == .5:
                    self.assertGreater(max(heights)-min(heights),1)
                else:
                    for h in heights:
                        self.assertAlmostEqual(h,point[2])

    def test_impacts_stay_in_pool(self):
        with patch.object(c,"geometry",[]), patch.object(c,"glColor3f"):
            for i in range(8):
                c.impact(c.tau*i/8)
            self.assertEqual({m.kind for _,m,_ in c.geometry},{"foam","spray","ripple"})
            def check(x,y,z):
                self.assertLess(c.hypot(x,y-c.FOUNTAIN_Y),60)
                self.assertTrue(14<=z<=21)
            with patch.object(c,"glVertex3f",check):
                for j in range(20):
                    for _,m,poly in c.geometry:
                        c.draw_water(m,poly,j*.071)
