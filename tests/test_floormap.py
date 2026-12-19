"""Indoor floor plans list rooms, the player floor and the objective marker."""
import unittest

from entities.student import Student
from systems.doors import interior
from systems.session import Participant, Session
from systems.view import snapshot
from world.layout import BUILDINGS
from world.rooms import floor_plan
from world.state import Campus


class FloorMapTests(unittest.TestCase):
    def test_every_building_floor_has_named_rooms(self):
        for name, spec in BUILDINGS.items():
            for level in range(spec.floors):
                rooms = floor_plan(interior(name, level))
                self.assertTrue(rooms, name)
                self.assertTrue(all(room[0] and room[3] > 0 and room[4] > 0 for room in rooms))

    def test_indoor_snapshot_carries_rooms_player_floor_and_mark(self):
        game = Session(Campus())
        user = game.players[0] = Participant(0, Student("female"))
        user.camera.player.place(-46, 79, room=interior("academic", 0))
        data = snapshot(game, user)
        self.assertEqual(data["floor"][0], "academic")
        self.assertEqual(data["title"], "Onnesha / GROUND")
        self.assertTrue(data["rooms"])
        self.assertEqual(data["mark"], (-118, 120))
        labels = {room[0] for room in data["rooms"]}
        self.assertTrue({"ART", "MATH"} <= labels or {"ART", "MATH"} <= {label.split()[0] for label in labels})
