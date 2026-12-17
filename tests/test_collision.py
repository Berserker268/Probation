"""Headless movement checks against the same footprints used by the preview."""
import unittest
from math import hypot

import campus as c


class CampusCollisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_map()

    def test_fountain_stops_fast_and_diagonal_approaches(self):
        for dx,dy in [(0,1),(0,-1),(1,0),(-1,0),(.6,.8)]:
            with self.subTest(direction=(dx,dy)):
                x,y = c.bounded_step(-100*dx,c.FOUNTAIN_Y-100*dy,200*dx,200*dy)
                self.assertAlmostEqual(hypot(x,y-c.FOUNTAIN_Y),76+c.CLEARANCE)
                self.assertLess(x*dx+(y-c.FOUNTAIN_Y)*dy,0)

    def test_slide_and_move_away(self):
        x,y = c.bounded_step(0,-387,30,30)
        self.assertGreater(x,0)
        self.assertGreaterEqual(hypot(x,y-c.FOUNTAIN_Y),82-1e-6)
        self.assertLess(c.bounded_step(x,y,0,-10)[1],y)
        x,y = c.bounded_step(0,-944,90,18)
        self.assertAlmostEqual(x,53.5)
        self.assertAlmostEqual(y,-926)

    def test_curved_bench_fronts_and_ends(self):
        # Move out from the fountain along the radius of each curved seat.
        for sx in (-1,1):
            for sy in (-1,1):
                nx,ny = sx*.72,sy*(1-.72**2)**.5
                x,y = c.bounded_step(100*nx,c.FOUNTAIN_Y+100*ny,60*nx,60*ny)
                self.assertAlmostEqual(hypot(x,y-c.FOUNTAIN_Y),126.5)
        self.assertEqual(len(c.seat_arcs),33)
        for arc in c.seat_arcs:
            for end in (-arc.length/2,arc.length/2):
                u,v,_ = arc.point(end,.5,0)
                a,b = arc.nearest(u,v)
                self.assertAlmostEqual(hypot(u-a,v-b),0)
        _,stop = c.bounded_step(-900,-804,0,45)
        self.assertAlmostEqual(stop,-796.5)

    def test_solid_props(self):
        # Start in a free space and move far enough to cross each object.
        for name,start,motion,stop in [
            ("lamp",(0,-744),(130,0),(53.5,-744)),
            ("planter",(0,-776),(150,0),(67,-776)),
            ("board",(0,-838),(-200,0),(-70,-838)),
            ("table",(-825,-746),(-120,0),(-872,-746)),
            ("deck rail",(586,-39),(0,80),(586,-18.5)),
            ("rock",(657,115),(0,-80),(657,86)),
            ("goal support",(600,665),(-80,0),(570,665)),
            ("fence",(825,470),(0,-100),(825,428.5)),
            ("bleachers",(825,270),(0,130),(825,309)),
            ("pergola post",(343,267),(0,75),(343,291)),
        ]:
            with self.subTest(name=name):
                x,y = c.bounded_step(*start,*motion)
                self.assertAlmostEqual(x,stop[0])
                self.assertAlmostEqual(y,stop[1])

    def test_lake_perimeter(self):
        # Test the full drawn outline, including the lobes of the lake.
        cx,cy = c.LAKE_CENTER
        for i,(ax,ay,_) in enumerate(c.WATER_EDGE):
            bx,by,_ = c.WATER_EDGE[i-1]
            x,y = (ax+bx)/2,(ay+by)/2
            if abs(y-c.DECK_Y)<=31 and x<c.DECK_END:
                continue
            start = cx+1.22*(x-cx), cy+1.22*(y-cy)
            self.assertIsNone(c.lake_contact(*start))
            stop = c.bounded_step(*start,cx-start[0],cy-start[1])
            self.assertIsNone(c.lake_contact(*stop))
            self.assertGreater(hypot(stop[0]-cx,stop[1]-cy),90)

    def test_deck_access_end_and_return(self):
        end = c.bounded_step(490,-39,500,0)
        self.assertEqual(end,(663.5,-39))
        self.assertIsNotNone(c.lake_contact(670,-39))
        self.assertAlmostEqual(c.bounded_step(*end,-170,0)[0],493.5)
        for side in (-1,1):
            x,y = c.bounded_step(580,-39,100,side*90)
            self.assertEqual(x,663.5)
            self.assertAlmostEqual(y,-39+side*20.5)

    def test_shoreline_slide(self):
        # Both endpoints are dry, but the straight route cuts through the lake.
        self.assertIsNotNone(c.lake_contact(965,5))
        x,y = 1010,-45
        for _ in range(25):
            x,y = c.bounded_step(x,y,-3.6,4)
            self.assertIsNone(c.lake_contact(x,y))
        self.assertGreater(y,0)
        self.assertGreater(x,1010-90)

    def test_open_passages(self):
        for start,delta in [((0,-1200),(0,300)),((500,625),(135,0)),
                            ((515,-39),(140,0)),((-825,-810),(0,100))]:
            with self.subTest(start=start):
                x,y = c.bounded_step(*start,*delta)
                self.assertAlmostEqual(x,start[0]+delta[0])
                self.assertAlmostEqual(y,start[1]+delta[1])

    def test_clear_of_lamp_after_sliding_past_corner(self):
        x,y = c.bounded_step(0,-935,90,18)
        self.assertGreater(x,76.5)
        self.assertAlmostEqual(y,-917)

    def test_buildings_and_trees(self):
        for building in c.BUILDINGS.values():
            x,y = building.entrance
            self.assertLess(c.bounded_step(x,y-60,0,180)[1],y)
        for x,y,_ in c.tree_sites:
            self.assertLessEqual(c.bounded_step(x-22,y,55,0)[0],x-12)


if __name__ == "__main__":
    unittest.main()
