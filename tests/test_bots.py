"""Solo teammate bots follow, attend class and attempt the current objective."""
import unittest

from entities.student import Student
from systems.doors import interior
from systems.play import Play
from world.layout import BUILDINGS
from world.state import Campus


class BotTests(unittest.TestCase):
    def test_solo_starts_a_four_student_team_and_host_does_not_add_bots(self):
        campus = Campus()
        solo = Play(campus)
        solo.local(Student("female"))
        self.assertEqual(len(solo.game.players), 4)
        self.assertFalse(getattr(solo.user, "bot", False))
        self.assertTrue(all(getattr(solo.game.players[i], "bot", False) for i in (1, 2, 3)))
        host = Play(campus)
        host.local(Student("female"), True)
        self.assertEqual(len(host.game.players), 1)
        host.close()

    def test_bots_follow_the_player_between_tasks(self):
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        play.game.kind = "BREAK"
        play.game.course = 0
        for record in play.user.records:
            record.submitted = True
        for bot in play.game.players.values():
            if bot is play.user:
                continue
            for record in bot.records:
                record.submitted = True
        player = play.user.camera.player
        player.place(0, -200)
        bot = play.game.players[1]
        start = abs(bot.camera.player.x - player.x) + abs(bot.camera.player.y - player.y)
        for _ in range(80):
            play.game.tick(.05)
        end = abs(bot.camera.player.x - player.x) + abs(bot.camera.player.y - player.y)
        self.assertLess(end, start)

    def test_bots_attend_class_under_the_same_rules(self):
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        play.game.kind = "CLASS"
        play.game.course = 0
        play.game.remaining = 80
        room = interior("academic", 0)
        bot = play.game.players[1]
        bot.camera.player.place(-118, 110, room=room)
        play.user.camera.player.place(-118, 90, room=room)
        for _ in range(40):
            play.game.tick(.05)
        self.assertTrue(bot.present)

    def test_bots_take_the_break_assignment(self):
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        play.game.kind = "BREAK"
        play.game.course = 0
        play.game.remaining = 100
        room = interior("faculty", 0)
        bot = play.game.players[1]
        bot.camera.player.place(-80, 105, room=room)
        play.user.camera.player.place(-80, 90, room=room)
        for _ in range(30):
            play.game.tick(.05)
        self.assertEqual(bot.item, "ASSIGNMENT")

    def test_bots_walk_toward_onnesha_during_class(self):
        play = Play(Campus())
        play.local(Student("female"))
        play.briefing = False
        play.game.kind = "CLASS"
        play.game.course = 0
        entrance = BUILDINGS["academic"].entrance
        bot = play.game.players[1]
        start = abs(bot.camera.player.x - entrance[0]) + abs(bot.camera.player.y - entrance[1])
        for _ in range(120):
            play.game.tick(.05)
        player = bot.camera.player
        if player.room and player.room.name == "academic":
            return
        end = abs(player.x - entrance[0]) + abs(player.y - entrance[1])
        self.assertLess(end, start)
