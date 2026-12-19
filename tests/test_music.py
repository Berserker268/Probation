"""Soundtrack file map and zone selection. Playback is mocked."""
import unittest
from pathlib import Path
from unittest.mock import Mock

from entities.student import Student
from systems.doors import interior
from systems.music import TRACKS, Music, track_for
from systems.play import Play
from config import FIELD, FOUNTAIN_Y, GATE_Y
from world.layout import BUILDINGS, LAKE_CENTER
from world.state import Campus


class MusicTests(unittest.TestCase):
    def test_every_named_track_exists(self):
        missing = [name for name, path in TRACKS.items() if not Path(path).is_file()]
        self.assertEqual(missing, [])
        self.assertEqual(len(TRACKS), 16)

    def test_title_and_creator_use_the_title_loop(self):
        play = Play(Campus())
        creator = Mock(landing=True, active=True)
        self.assertEqual(track_for(play, creator), "title")
        creator.landing = False
        self.assertEqual(track_for(play, creator), "title")

    def test_outdoor_and_indoor_zones(self):
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        creator = Mock(landing=False, active=False)
        player = play.user.camera.player
        player.place(0, GATE_Y + 40)
        self.assertEqual(track_for(play, creator), "plaza")
        player.place(0, FOUNTAIN_Y)
        self.assertEqual(track_for(play, creator), "fountain")
        player.place(*LAKE_CENTER)
        self.assertEqual(track_for(play, creator), "park")
        player.place(*FIELD)
        self.assertEqual(track_for(play, creator), "sports")
        player.place(*BUILDINGS["cedar"].entrance)
        self.assertEqual(track_for(play, creator), "halls")
        player.place(0, 36, room=interior("academic", 0))
        self.assertEqual(track_for(play, creator), "academic")
        player.place(0, 36, room=interior("faculty", 0))
        self.assertEqual(track_for(play, creator), "faculty")
        player.place(0, 36, room=interior("library", 0))
        self.assertEqual(track_for(play, creator), "library")
        player.place(0, 36, room=interior("cafe", 0))
        self.assertEqual(track_for(play, creator), "cafe")
        player.place(0, 36, room=interior("exam", 0))
        play.game.kind = "EXAM"
        play.game.remaining = 90
        self.assertEqual(track_for(play, creator), "exam")
        play.game.remaining = 20
        self.assertEqual(track_for(play, creator), "exam_urgent")

    def test_detention_and_results_override_the_zone(self):
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        creator = Mock(landing=False, active=False)
        play.user.detention = 3
        self.assertEqual(track_for(play, creator), "detention")
        play.user.detention = 0
        play.game.finished = True
        play.user.records[0].scores = [20, 20, 20, 20]
        play.user.records[1].scores = [20, 20, 20, 20]
        play.user.records[0].submitted = play.user.records[1].submitted = True
        self.assertEqual(track_for(play, creator), "pass")
        play.user.records[0].failed = True
        self.assertEqual(track_for(play, creator), "fail")

    def test_close_stops_playback_and_does_not_restart(self):
        import subprocess
        import sys
        music = Music()
        play = Play(Campus())
        creator = Mock(landing=True, active=True)
        try:
            music.update(play, creator)
            self.assertIsNotNone(music.handle)
            music.close()
            music.update(play, creator)
            self.assertTrue(music.closed)
            self.assertIsNone(music.handle)
            if sys.platform == "darwin":
                leftover = subprocess.run(["pgrep", "-lf", "01-title-screen.wav"],
                                          capture_output=True, text=True)
                self.assertEqual(leftover.stdout.strip(), "")
        finally:
            music.close()

    def test_music_stops_when_game_process_is_killed(self):
        import subprocess
        import sys
        import time
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent
        script = (
            "from unittest.mock import Mock\n"
            "from systems.music import Music\n"
            "from systems.play import Play\n"
            "from world.state import Campus\n"
            "music = Music()\n"
            "music.update(Play(Campus()), Mock(landing=True, active=True))\n"
            "import time\n"
            "time.sleep(8)\n"
        )
        proc = subprocess.Popen([sys.executable, "-B", "-c", script], cwd=root)
        try:
            deadline = time.time() + 3
            playing = ""
            while time.time() < deadline:
                playing = subprocess.run(["pgrep", "-lf", "01-title-screen.wav"],
                                         capture_output=True, text=True).stdout.strip()
                if playing:
                    break
                time.sleep(0.1)
            self.assertTrue(playing)
            proc.kill()
            proc.wait(timeout=2)
            time.sleep(0.6)
            leftover = subprocess.run(["pgrep", "-lf", "01-title-screen.wav"],
                                      capture_output=True, text=True)
            self.assertEqual(leftover.stdout.strip(), "")
        finally:
            if proc.poll() is None:
                proc.kill()
            subprocess.run(["pkill", "-f", "01-title-screen.wav"],
                           capture_output=True)

    def test_caught_sting_fires_when_detention_starts(self):
        music = Music(play_loop=Mock(), play_sting=Mock(), stop=Mock())
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        creator = Mock(landing=False, active=False)
        music.update(play, creator)
        play.user.detention = 5
        music.update(play, creator)
        music.play_sting.assert_called_with("caught")
