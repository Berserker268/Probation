"""Checks for animated lake geometry and repeatable scenery, without a window."""
from config import FOUNTAIN_Y, TRUNK_RADIUS
from graphics.water import draw_water, jet_sample
from math import cos, hypot, sin, tau
from world.fountain import impact
from world.geometry import Water
from world.lake import lake_surface, lake_wave
from world.layout import DECK_Y, WATER_EDGE
from world.plants import tree
from world.state import Campus
from graphics import water as water_renderer
import unittest
from unittest.mock import patch


campus = Campus()


class SceneryTests(unittest.TestCase):
    def test_waves_stay_inside_bank_and_below_deck(self):
        for t in (0, .45, 1.75):
            for i,(x,y,z) in enumerate(WATER_EDGE):
                a,b,_ = WATER_EDGE[i-1]
                self.assertAlmostEqual(lake_wave(x,y,t)[0],0)
                self.assertAlmostEqual(lake_wave((x+a)/2,(y+b)/2,t)[0],0)
            for x in range(535,666,10):
                self.assertLess(lake_wave(x,DECK_Y,t)[0],4)

    def test_surface_changes_while_camera_is_stationary(self):
        with patch.object(campus,"geometry",[]):
            lake_surface(campus)
            surfaces = [(m,p) for _,m,p in campus.geometry if isinstance(m,Water)]
        self.assertEqual({m.kind for m,_ in surfaces},{"lake","glint"})
        for kind in ("lake","glint"):
            material,poly = next((m,p) for m,p in surfaces if m.kind==kind)
            with patch.object(water_renderer,"glVertex3f") as vertex, patch.object(water_renderer,"glColor3f") as color:
                draw_water(material,poly,0)
                before = vertex.call_args_list[:],color.call_args_list[:]
                vertex.reset_mock()
                color.reset_mock()
                draw_water(material,poly,.7)
                self.assertNotEqual(before[0],vertex.call_args_list)
                self.assertNotEqual(before[1],color.call_args_list)

    def test_tree_profiles_keep_trunk_positions(self):
        with patch.object(campus,"geometry",[]), patch.object(campus,"tree_sites",[]):
            for pine in (False,True):
                campus.geometry.clear()
                tree(campus, 100,200,pine,1.5)
                self.assertEqual(campus.tree_sites[-1],(100,200,34.5))
                points = [pt for _,_,poly in campus.geometry for pt in poly]
                self.assertTrue(all((x-100)**2+(y-200)**2 <= TRUNK_RADIUS**2+1e-6
                                    for x,y,z in points if z<=25))
                campus.geometry.clear()
                tree(campus, 100,200,pine,1.5)
                self.assertEqual(points,[pt for _,_,poly in campus.geometry for pt in poly])

    def test_jets_anchor_endpoints_and_move_midstream(self):
        for i in range(8):
            a = tau*i/8
            for t in (0,.5,1):
                point = (51*t*cos(a),FOUNTAIN_Y+51*t*sin(a),65+88*t-139*t*t)
                heights = [jet_sample(*point,a,j/10)[1][2] for j in range(15)]
                if t == .5:
                    self.assertGreater(max(heights)-min(heights),1)
                else:
                    for h in heights:
                        self.assertAlmostEqual(h,point[2])

    def test_impacts_stay_in_pool(self):
        with patch.object(campus,"geometry",[]), patch.object(water_renderer,"glColor3f"):
            for i in range(8):
                impact(campus, tau*i/8)
            self.assertEqual({m.kind for _,m,_ in campus.geometry},{"foam","spray","ripple"})
            def check(x,y,z):
                self.assertLess(hypot(x,y-FOUNTAIN_Y),60)
                self.assertTrue(14<=z<=21)
            with patch.object(water_renderer,"glVertex3f",check):
                for j in range(20):
                    for _,m,poly in campus.geometry:
                        draw_water(m,poly,j*.071)
