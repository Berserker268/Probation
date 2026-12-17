"""Regression checks for visibility, cached rendering and campus silhouettes."""
import unittest
from unittest.mock import patch

import campus as c
import visibility as vis


class RenderingTests(unittest.TestCase):
    def test_ground_layers_preserve_paint_order(self):
        with patch.object(c,"geometry",[]):
            for i in range(28):
                c.tile(100,100,20,20,i)
            layer = vis.cells(c.geometry,ground=True)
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
        water = c.Water("lake")
        vertices = ((777,-46,0),(780,-46,0),(780,-43,0),(777,-43,0))
        eye = (660,-39,25)
        def add_water(scene,position,result,*args,**options):
            result.append((water,vertices))
        c.visible_faces.cache_clear()
        self.addCleanup(c.visible_faces.cache_clear)
        with patch.object(c,"horizon",None,create=True), patch.object(c,"water_visible",False), \
             patch.object(vis,"paint_cells",side_effect=add_water) as gather, \
             patch.object(c,"glVertex3f") as vertex, patch.object(c,"glColor3f"):
            for time in (0,.4):
                with patch.object(c,"water_time",time):
                    c.render_faces(c.visible_faces(eye,0,0))
            self.assertEqual(gather.call_count,1)
            self.assertNotEqual(vertex.call_args_list[0],vertex.call_args_list[4])
            c.visible_faces(eye,.2,0)
            c.visible_faces((665,-39,25),.2,0)
            self.assertEqual(gather.call_count,3)

    def test_roof_profiles_are_distinct_at_both_distances(self):
        for distant in (True,False):
            profiles = set()
            for name,b in c.BUILDINGS.items():
                with patch.object(c,"geometry",[]), patch.object(c,"distant",distant):
                    c.roofline(name,b,0,*c.PALETTES[name])
                    heights = {round(point[2],2) for _,_,poly in c.geometry for point in poly}
                    self.assertGreater(max(heights),20)
                    profiles.add(tuple(sorted(heights)))
            self.assertEqual(len(profiles),7)

    def test_bed_keeps_its_collision_footprint(self):
        with patch.object(c,"geometry",[]), patch.object(c,"prop_boxes",[]):
            c.bed(0,0)
            self.assertEqual(c.prop_boxes,[(-32,32,-11.5,11.5)])
            self.assertTrue(all(abs(x)<=32 and abs(y)<=11.5
                                for _,_,poly in c.geometry for x,y,_ in poly))

    def test_landmarks_keep_doors_and_glazing(self):
        for name,b in c.BUILDINGS.items():
            for far in (False,True):
                with self.subTest(name=name,far=far), patch.object(c,"geometry",[]), patch.object(c,"distant",far):
                    c.building(name,b)
                    _,front = b.entrance
                    handles = [poly for _,rgb,poly in c.geometry if rgb==c.tint(0xf6b449,.87)]
                    self.assertEqual(len(handles),2)
                    windows = [poly for _,rgb,poly in c.geometry if callable(rgb)
                               and all(y==front for x,y,z in poly) and len(poly)==4
                               and max(v[2] for v in poly)-min(v[2] for v in poly)<=24]
                    self.assertGreaterEqual(len(windows),b.floors*6)

    def test_roof_has_visible_underside(self):
        with patch.object(c,"geometry",[]):
            c.roof(0,0,100,72,76,c.INK,31)
            self.assertTrue(any(n[2]<0 and all(z==100 for x,y,z in poly)
                                for n,_,poly in c.geometry))

    def test_vertical_frustum_matches_projection(self):
        self.assertEqual(vis.VERTICAL_FOV,70)
        planes = vis.frustum((0,0,0),0,0)
        self.assertFalse(vis.outside(((0,0),(100,100),(69,69)),planes))
        self.assertTrue(vis.outside(((0,0),(100,100),(71,71)),planes))
