"""Regression checks for visibility, cached rendering and campus silhouettes."""
from graphics import renderer
from config import INK
from graphics.renderer import render_faces, visible_faces
from world.buildings import building, roofline
from world.geometry import Water, roof, tile, tint
from world.layout import BUILDINGS, PALETTES
from world.plants import bed
from world.state import Campus
from graphics import water as water_renderer
import unittest
from unittest.mock import patch


from graphics import visibility as vis


campus = Campus()


class RenderingTests(unittest.TestCase):
    def test_ground_layers_preserve_paint_order(self):
        with patch.object(campus,"geometry",[]):
            for i in range(28):
                tile(campus, 100,100,20,20,i)
            layer = vis.cells(campus.geometry,ground=True)
        ordered = []
        vis.paint_cells(((layer,layer),),(0,0,25),ordered,())
        self.assertEqual([round(color[2].value*255) for color,_ in ordered],list(range(28)))

    def test_gate_only_hides_geometry_behind_the_wall(self):
        eye = (0,-1200,25)
        walls = [(685*s,-1040,1210,16,29) for s in (-1,1)]
        volumes = vis.occluders(eye,[],walls)
        self.assertTrue(vis.hidden(((222,240),(-930,-910),(0,12)),eye,volumes))
        self.assertFalse(vis.hidden(((-10,10),(-930,-910),(0,12)),eye,volumes))
        self.assertFalse(vis.hidden(((222,240),(-930,-910),(0,65)),eye,volumes))

    def test_stationary_cache_still_animates_water(self):
        water = Water("lake")
        vertices = ((777,-46,0),(780,-46,0),(780,-43,0),(777,-43,0))
        eye = (660,-39,25)
        def add_water(scene,position,result,*args,**options):
            result.append((water,vertices))
        visible_faces.cache_clear()
        self.addCleanup(visible_faces.cache_clear)
        with patch.object(renderer,"horizon",None,create=True), patch.object(renderer,"water_visible",False), \
             patch.object(vis,"paint_cells",side_effect=add_water) as gather, \
             patch.object(water_renderer,"glVertex3f") as vertex, patch.object(water_renderer,"glColor3f"):
            for time in (0,.4):
                with patch.object(renderer,"water_time",time):
                    render_faces(visible_faces(eye,0,0))
            self.assertEqual(gather.call_count,1)
            self.assertNotEqual(vertex.call_args_list[0],vertex.call_args_list[4])
            visible_faces(eye,.2,0)
            visible_faces((665,-39,25),.2,0)
            self.assertEqual(gather.call_count,3)

    def test_roof_profiles_are_distinct_at_both_distances(self):
        for distant in (True,False):
            profiles = set()
            for name,b in BUILDINGS.items():
                with patch.object(campus,"geometry",[]), patch.object(campus,"distant",distant):
                    roofline(campus, name,b,0,*PALETTES[name])
                    heights = {round(point[2],2) for _,_,poly in campus.geometry for point in poly}
                    self.assertGreater(max(heights),20)
                    profiles.add(tuple(sorted(heights)))
            self.assertEqual(len(profiles),7)

    def test_bed_keeps_its_collision_footprint(self):
        with patch.object(campus,"geometry",[]), patch.object(campus,"prop_boxes",[]):
            bed(campus, 0,0)
            self.assertEqual(campus.prop_boxes,[(-32,32,-11.5,11.5)])
            self.assertTrue(all(abs(x)<=32 and abs(y)<=11.5
                                for _,_,poly in campus.geometry for x,y,_ in poly))

    def test_landmarks_keep_doors_and_glazing(self):
        for name,b in BUILDINGS.items():
            for far in (False,True):
                with self.subTest(name=name,far=far), patch.object(campus,"geometry",[]), patch.object(campus,"distant",far):
                    building(campus, name,b)
                    _,front = b.entrance
                    handles = [poly for _,rgb,poly in campus.geometry if rgb==tint(0xf6b449,.87)]
                    self.assertEqual(len(handles),2)
                    windows = [poly for _,rgb,poly in campus.geometry if callable(rgb)
                               and all(y==front for x,y,z in poly) and len(poly)==4
                               and max(v[2] for v in poly)-min(v[2] for v in poly)<=24]
                    self.assertGreaterEqual(len(windows),b.floors*6)

    def test_roof_has_visible_underside(self):
        with patch.object(campus,"geometry",[]):
            roof(campus, 0,0,100,72,76,INK,31)
            self.assertTrue(any(n[2]<0 and all(z==100 for x,y,z in poly)
                                for n,_,poly in campus.geometry))

    def test_vertical_frustum_matches_projection(self):
        self.assertEqual(vis.VERTICAL_FOV,70)
        planes = vis.frustum((0,0,0),0,0)
        self.assertFalse(vis.outside(((0,0),(100,100),(69,69)),planes))
        self.assertTrue(vis.outside(((0,0),(100,100),(71,71)),planes))
