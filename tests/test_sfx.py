"""SFX cue files, event mapping, fountain overlay and shutdown."""
import unittest
from pathlib import Path
from unittest.mock import Mock

from entities.student import Student
from systems.doors import interior
from systems.play import Play
from systems.sfx import CUES, Sfx, cues_for
from config import FOUNTAIN_Y
from world.state import Campus


class SfxTests(unittest.TestCase):
    def test_every_named_cue_exists(self):
        missing = [name for name, path in CUES.items() if not Path(path).is_file()]
        self.assertEqual(missing, [])
        self.assertEqual(len(CUES), 30)

    def test_matching_events_select_the_pack_cues(self):
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        player = play.user.camera.player
        previous = cues_for(play, None)
        player.place(0, 36, room=interior("academic", 0))
        opened = cues_for(play, previous)
        self.assertIn("door-open", opened["oneshots"])
        play.user.item = "FOOD"
        picked = cues_for(play, opened)
        self.assertIn("item-pickup", picked["oneshots"])
        play.user.detention = 5
        caught = cues_for(play, picked)
        self.assertIn("teacher-alert-whistle", caught["oneshots"])
        self.assertIn("detention-bell", caught["oneshots"])
        play.overlay = "dash"
        clicked = cues_for(play, caught)
        self.assertIn("ui-click", clicked["oneshots"])

    def test_fountain_loop_overlays_near_the_fountain(self):
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        play.user.camera.player.place(0, FOUNTAIN_Y)
        near = cues_for(play, None)
        self.assertTrue(near["fountain"])
        play.user.camera.player.place(0, -900)
        far = cues_for(play, near)
        self.assertFalse(far["fountain"])

    def test_close_stops_sfx_and_does_not_restart(self):
        sfx = Sfx(play_oneshot=Mock(), play_loop=Mock(), stop=Mock())
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        creator = Mock(landing=False, active=False)
        sfx.update(play, creator)
        sfx.close()
        sfx.update(play, creator)
        self.assertTrue(sfx.closed)
        sfx.play_oneshot.assert_not_called()
