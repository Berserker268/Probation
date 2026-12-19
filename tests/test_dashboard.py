"""Esc dashboard, solo pause, Leave confirm, and title return."""
import unittest
from unittest.mock import Mock, patch

from entities.student import Student
from graphics.play import dash_pick
from systems.play import Play
from systems.view import snapshot
from world.state import Campus


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.play = Play(Campus())
        self.play.local(Student("female"))
        self.play.briefing = False
        self.camera = self.play.user.camera
        self.creator = Mock()
        self.creator.prefs.look.side_effect = lambda camera, dx, dy: None
        self.creator.prefs.invert = False
        self.controls = Mock()
        self.controls.center = None
        self.controls.shift.return_value = False

    def test_esc_opens_dashboard_and_esc_or_resume_closes_it(self):
        self.assertIsNone(self.play.overlay)
        self.assertEqual(self.play.overlay_key("\x1b"), None)
        self.assertEqual(self.play.overlay, "dash")
        self.assertEqual(self.play.overlay_key("\x1b"), None)
        self.assertIsNone(self.play.overlay)
        self.play.overlay_key("\x1b")
        self.assertEqual(self.play.overlay_key("resume"), None)
        self.assertIsNone(self.play.overlay)

    def test_leave_needs_confirm_and_cancel_returns_to_dashboard(self):
        self.play.overlay_key("\x1b")
        self.assertEqual(self.play.overlay_key("l"), None)
        self.assertEqual(self.play.overlay, "confirm")
        self.assertEqual(self.play.overlay_key("\x1b"), None)
        self.assertEqual(self.play.overlay, "dash")
        self.play.overlay_key("l")
        self.assertEqual(self.play.overlay_key("cancel"), None)
        self.assertEqual(self.play.overlay, "dash")
        self.play.overlay_key("l")
        self.assertEqual(self.play.overlay_key("\r"), "leave")

    def test_dashboard_snapshot_lists_cgpa_grades_attendance_and_objective(self):
        board = snapshot(self.play.game, self.play.user)["board"]
        self.assertIn("cgpa", board)
        self.assertEqual(len(board["grades"]), 2)
        self.assertEqual(len(board["attendance"]), 2)
        self.assertTrue(board["objective"])
        self.assertTrue(board["status"])
        self.assertTrue(board["controls"])

    def test_solo_dashboard_pauses_the_timer(self):
        self.play.overlay_key("\x1b")
        remaining = self.play.game.remaining
        self.play.update(self.camera, self.creator, self.controls, (.08, 0, 0, 1, 0, 0, 0))
        self.assertEqual(self.play.game.remaining, remaining)

    def test_lan_dashboard_does_not_pause_the_timer(self):
        host = Play(Campus())
        host.local(Student("female"), True)
        host.mode = "play"
        host.briefing = False
        host.view = snapshot(host.game, host.user)
        try:
            host.overlay_key("\x1b")
            remaining = host.game.remaining
            host.update(host.user.camera, self.creator, self.controls, (.08, 0, 0, 0, 0, 0, 0))
            self.assertLess(host.game.remaining, remaining)
        finally:
            host.close()

    def test_dashboard_buttons_hit_resume_leave_confirm_and_cancel(self):
        self.assertEqual(dash_pick(500, 640, "dash"), "resume")
        self.assertEqual(dash_pick(500, 700, "dash"), "leave")
        self.assertEqual(dash_pick(400, 470, "confirm"), "confirm")
        self.assertEqual(dash_pick(600, 470, "confirm"), "cancel")

    def test_confirmed_leave_returns_to_the_title_screen(self):
        import main
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        play.overlay_key("\x1b")
        play.overlay_key("l")
        creator = Mock()
        creator.landing = False
        creator.active = False
        with patch.object(main, "play", play), patch.object(main, "creator", creator), \
                patch.object(main, "camera", play.user.camera), patch.object(main, "controls"), \
                patch.object(main, "glutPostRedisplay"):
            main.keyboard_action("\r")
        self.assertTrue(creator.landing)
        self.assertTrue(creator.active)
        self.assertIsNone(play.game)
