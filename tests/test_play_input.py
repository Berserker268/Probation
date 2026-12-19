"""Arrow look, keyboard play without capture, intro E, and Onnesha entry."""
import unittest
from unittest.mock import Mock, patch

from entities.student import Student
from graphics.camera import Camera
from graphics.renderer import prepare_map
from systems.controls import pressed_once
from systems.doors import doorway
from systems.play import Play
from systems.session import Session, Participant
from world.layout import BUILDINGS, hall_spawn
from world.state import Campus


class PlayInputTests(unittest.TestCase):
    def setUp(self):
        self.campus = Campus()
        prepare_map(self.campus)
        self.play = Play(self.campus)
        self.play.local(Student("female"))
        self.play.briefing = False
        self.camera = self.play.user.camera
        self.creator = Mock()
        self.creator.prefs.look.side_effect = lambda camera, dx, dy: None
        self.creator.prefs.invert = False
        self.controls = Mock()
        self.controls.center = None
        self.controls.shift.return_value = False

    def test_arrows_turn_and_pitch_without_mouse_capture(self):
        self.camera.heading = self.camera.pitch = 0
        self.play.update(self.camera, self.creator, self.controls, (.05, 0, 0, 0, 0, 1, 1))
        self.assertGreater(self.camera.heading, 0)
        self.assertGreater(self.camera.pitch, 0)
        heading, pitch = self.camera.heading, self.camera.pitch
        self.play.update(self.camera, self.creator, self.controls, (.05, 0, 0, 0, 0, -1, -1))
        self.assertLess(self.camera.heading, heading)
        self.assertLess(self.camera.pitch, pitch)

    def test_wasd_moves_without_mouse_capture(self):
        start = self.camera.player.x, self.camera.player.y
        self.play.update(self.camera, self.creator, self.controls, (.08, 0, 0, 1, 0, 0, 0))
        self.assertNotEqual((self.camera.player.x, self.camera.player.y), start)

    def test_action_keys_fire_once_per_press(self):
        held = {"e"}
        pressed, down = pressed_once(held.__contains__, set())
        self.assertEqual(pressed, ("e",))
        pressed, down = pressed_once(held.__contains__, down)
        self.assertEqual(pressed, ())
        pressed, down = pressed_once(set().__contains__, down)
        self.assertEqual(pressed, ())
        pressed, _ = pressed_once(held.__contains__, down)
        self.assertEqual(pressed, ("e",))

    def test_e_dismisses_intro_and_can_use_a_nearby_door(self):
        import main
        play = Play(self.campus)
        play.local(Student("female"))
        camera = play.user.camera
        x, y = BUILDINGS["academic"].entrance
        camera.player.place(x, y - 40)
        with patch.object(main, "play", play), patch.object(main, "creator") as creator, \
                patch.object(main, "camera", camera), patch.object(main, "controls"), \
                patch.object(main, "glutPostRedisplay"):
            creator.landing = False
            creator.active = False
            self.assertTrue(play.briefing)
            main.keyboard(b"e", 0, 0)
            self.assertFalse(play.briefing)
            self.assertEqual(camera.player.room.name, "academic")

    def test_walk_from_plaza_and_enter_onnesha(self):
        game = Session(self.campus)
        user = game.players[0] = Participant(0, Student("female"))
        player = user.camera.player
        player.place(0, -160)
        user.camera.heading = 0
        user.motion = (1, 0, False)
        for _ in range(80):
            game.tick(.05)
        self.assertEqual(doorway(player)[1], "academic")
        game.key(user, "e")
        self.assertEqual(player.room.name, "academic")

    def test_off_centre_door_approach_still_prompts(self):
        player = self.play.user.camera.player
        x, y = BUILDINGS["academic"].entrance
        player.place(x + 38, y - 40)
        self.assertEqual(doorway(player)[1], "academic")
        self.play.key("e")
        self.assertEqual(player.room.name, "academic")

    def test_every_building_accepts_e_at_the_door(self):
        player = self.play.user.camera.player
        for name, spec in BUILDINGS.items():
            x, y = spec.entrance
            player.place(x, y - 40)
            self.assertEqual(doorway(player)[1], name)
            self.play.key("e")
            self.assertEqual(player.room.name, name)
            player.place(0, 16, room=player.room)
            self.play.key("e")
            self.assertIsNone(player.room)

    def test_polled_e_enters_onnesha_without_glut_keyboard(self):
        import main
        play = Play(self.campus)
        play.local(Student("female"))
        play.briefing = False
        camera = play.user.camera
        x, y = BUILDINGS["academic"].entrance
        camera.player.place(x, y - 40)
        controls = Mock()
        controls.alive.return_value = True
        controls.taps.return_value = ("e",)
        controls.poll.return_value = None
        controls.center = None
        controls._down = set()
        with patch.object(main, "play", play), patch.object(main, "creator") as creator, \
                patch.object(main, "camera", camera), patch.object(main, "controls", controls), \
                patch.object(main, "music", None), patch.object(main, "glutPostRedisplay"):
            creator.landing = False
            creator.active = False
            main.idle()
        self.assertEqual(camera.player.room.name, "academic")

    def test_hall_spawn_is_outside_the_onnesha_door(self):
        player = self.play.user.camera.player
        self.assertEqual((player.x, player.y), hall_spawn("female")[:2])
        self.assertIsNone(doorway(player))
        self.play.key("e")
        self.assertIsNone(player.room)
