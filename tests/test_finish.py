"""Intro snapshot fields, ranking, harder teachers and idle acts."""
import unittest

from entities.student import Student
from systems.doors import interior
from systems.patrol import population
from systems.session import Session, Participant
from systems.view import snapshot, standings
from world.state import Campus


class FinishTests(unittest.TestCase):
    def setUp(self):
        self.game = Session(Campus())
        self.user = self.game.players[0] = Participant(0, Student())

    def test_snapshot_marks_the_next_checkpoint(self):
        data = snapshot(self.game, self.user)
        self.assertEqual(data["checkpoint"], "academic")
        self.assertEqual(data["mark"], (0, 35 - 236 / 2))
        self.assertIsNone(data["floor"])
        self.user.camera.player.place(-46, 79, room=interior("academic", 0))
        indoor = snapshot(self.game, self.user)
        self.assertEqual(indoor["floor"][0], "academic")
        self.assertEqual(indoor["mark"], (-118, 120))

    def test_ranking_uses_cgpa_without_sabotage(self):
        other = self.game.players[1] = Participant(1, Student())
        self.user.records[0].scores = [20, 20, 20, 20]
        other.records[0].scores = [10, 10, 10, 10]
        table = standings(self.game)
        self.assertEqual(table[0][1], 0)
        self.game.finished = True
        rows = snapshot(self.game, other)["rows"]
        self.assertTrue(any(row.startswith("RANK 2 OF 2") for row in rows))

    def test_teachers_see_farther_and_wider(self):
        room = interior("academic", 0)
        teacher = next(actor for actor in population(room) if actor.role == "teacher")
        teacher.pos = (-118, 90)
        teacher.heading = 0
        teacher.distracted = 0
        self.assertTrue(teacher.sees(room, (-118, 250)))
        self.assertTrue(teacher.sees(room, (-48, 180)))
        self.assertFalse(teacher.sees(room, (-118, 50)))

    def test_waiting_students_cycle_idle_acts(self):
        student = next(actor for actor in population(None) if actor.role == "student")
        seen = set()
        for _ in range(40):
            student.path = []
            student.wait = 20
            student.tick(Campus(), 0.2)
            seen.add(student.act)
        self.assertTrue({"talk", "wave", "look", "sit"} <= seen)
