import main as c
from graphics.camera import Camera
from graphics.creator import Creator
import unittest
from unittest.mock import patch


class CreatorTests(unittest.TestCase):
    def test_all_choices_and_turn_wrap(self):
        page = Creator()
        for field,index,_,x,y,w in page.options():
            page.click(x+w//2,y+25)
            self.assertEqual(getattr(page.student,field),index)
        page.click(220,700)
        self.assertTrue(page.full)
        for x,limit in ((120,210),(390,0)):
            for _ in range(10):
                page.click(x,700)
            self.assertEqual(page.turn,limit)
        self.assertTrue(page.active)

    def test_entry_and_cursor(self):
        for gender,x in (("female",640),("male",820)):
            with (
                patch.object(c, "play", c.Play(c.campus)), patch.object(c, "creator", Creator()),
                patch.object(c, "glutPostRedisplay"),
                patch.object(c, "controls", create=True) as controls,
                patch.object(c, "camera", Camera()),
            ):
                c.mouse(0,0,x,245)
                c.mouse(0,0,910,550)
                c.idle()
                controls.poll.assert_not_called()
                if gender=="female":
                    c.keyboard(b"\r",0,0)
                else:
                    c.mouse(0,0,710,702)
                controls.capture.assert_not_called()
                self.assertFalse(c.creator.active)
                self.assertEqual(c.creator.student.jacket,4)
                self.assertEqual((c.camera.x,c.camera.y),c.hall_spawn(gender)[:2])
                c.mouse(0,0,100,100)
                self.assertFalse(c.play.briefing)
                c.mouse(0,0,100,100)
                controls.capture.assert_called_once()

    def test_drag_wraps_and_release_stops_rotation(self):
        page = Creator()
        with patch.object(c, "play", c.Play(c.campus)), patch.object(c, "creator", page), patch.object(c, "controls") as controls, patch.object(c, "glutPostRedisplay"):
            c.mouse(0,0,200,300)
            controls.drag_position.return_value = (320,300)
            c.idle()
            self.assertEqual(page.turn,90)
            controls.drag_position.return_value = (680,300)
            c.idle()
            self.assertEqual(page.turn,0)
            c.mouse(0,1,680,300)
            self.assertIsNone(page.drag)
            self.assertFalse(page.rotate(145))
            c.mouse(0,0,820,245)
            self.assertIsNone(page.drag)
            c.mouse(0,0,220,450)
            controls.drag_position.return_value = None
            c.idle()
            self.assertIsNone(page.drag)
            controls.capture.assert_not_called()

    def test_smoothing_crosses_zero_on_short_arc(self):
        page = Creator()
        for start,target in [(359,1),(1,359)]:
            page.shown = start
            page.turn = target
            page.last_tick = 0
            with patch("graphics.creator.perf_counter", return_value=.016):
                self.assertTrue(page.tick())
            self.assertLess(abs((page.shown-target+180)%360-180),2)
            self.assertNotEqual(page.shown,target)

    def test_rotation_reuses_geometry(self):
        from graphics.character import model
        args = ("female",2,0,2,False)
        self.assertIs(model(*args), model(*args))
        self.assertIsNot(model(*args), model("female",2,0,1,False))

    def test_hair_choices_follow_gender_and_keep_the_selected_slot(self):
        page = Creator()
        page.click(880,400)
        for x in (810,640):
            page.click(x,245)
            self.assertEqual(page.student.hair,2)
            self.assertEqual([option[2] for option in page.options() if option[0]=="hair"], ["A", "B", "C"])

    def test_hair_color_is_independent_of_style_and_gender(self):
        page = Creator()
        choices = [opt for opt in page.options() if opt[0]=="hair_color"]
        self.assertEqual(len(choices),4)
        for _,index,_,x,y,w in choices:
            page.click(x+w/2,y+25)
            page.click(875,398)
            page.click(810,233)
            page.click(632,398)
            page.click(620,233)
            self.assertEqual(page.student.hair_color,index)

    def test_idle_timing(self):
        from graphics.character import idle_pose
        self.assertEqual(idle_pose(0),(0,1))
        self.assertGreater(idle_pose(2.1)[0],.95)
        for start in (2.6,6.9,10.1,15.3):
            self.assertEqual(idle_pose(start+.1)[1],0)
            self.assertEqual(idle_pose(start+.3)[1],1)
            self.assertTrue(0<idle_pose(start+.18)[1]<1)

    def test_stationary_creator_redraws_for_animation(self):
        page = Creator()
        page.last_draw = page.last_tick = 1
        with patch("graphics.creator.perf_counter",side_effect=[1.01,1.04]):
            self.assertFalse(page.tick())
            self.assertTrue(page.tick())

    def test_compact_student_proportions(self):
        from graphics.character import model
        from graphics.body import SOLE, WAIST
        for gender in ("female", "male"):
            student = model(gender, 1, 0, 0, True)
            heights = {}
            for part, faces in student.layers:
                for *_, vertices in faces:
                    heights.setdefault(part, []).extend(v[1].value for _,v in vertices)
            self.assertEqual(min(heights["legs"]), SOLE)
            self.assertGreaterEqual(max(heights["legs"]), WAIST)
            for arm in ("left_arm", "right_arm"):
                self.assertLess(min(heights[arm]), WAIST)
                self.assertGreater(max(heights[arm]), 145)
            self.assertLess(max(heights["head"])-SOLE, 100)
