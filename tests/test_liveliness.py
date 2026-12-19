"""Campus liveliness: unsynced NPCs, crowds, solid bodies and tree sway."""
import unittest
from math import hypot
from unittest.mock import patch

from entities.student import Student
from graphics.camera import Camera
from systems.doors import interior
from systems.lan import appearance
from systems.crowd import near_door
from systems.patrol import population
from systems.session import Session, Participant
from systems.view import snapshot
from world.geometry import Sway
from world.plants import tree
from world.state import Campus


class LivelinessTests(unittest.TestCase):
    def setUp(self):
        self.campus = Campus()
        self.game = Session(self.campus)
        self.user = self.game.players[0] = Participant(0, Student())

    def outdoor(self):
        self.user.camera.player.place(0, -900)
        return self.game.people(self.user.camera.player)

    def test_npcs_do_not_share_timing(self):
        crowd = self.outdoor()
        self.assertGreaterEqual(len(crowd), 2)
        a, b = crowd[0], crowd[1]
        self.assertNotEqual((a.idle, a.speed, a.pause), (b.idle, b.speed, b.pause))
        a.tick(self.campus, 0.2)
        b.tick(self.campus, 0.2)
        self.assertNotEqual(a.idle, b.idle)

    def test_outdoor_and_indoor_counts(self):
        outdoor = population(None)
        self.assertEqual(sum(actor.role == "student" for actor in outdoor), 10)
        self.assertEqual(sum(actor.role == "teacher" for actor in outdoor), 0)
        for actor in outdoor:
            for point in actor.points:
                self.assertFalse(near_door(None, point), point)
        for name, floors in (("academic", 3), ("faculty", 3), ("library", 2),
                             ("cafe", 1), ("cedar", 3), ("maple", 3)):
            for level in range(floors):
                crowd = population(interior(name, level))
                self.assertEqual(sum(actor.role == "student" for actor in crowd), 2, name)
                for actor in crowd:
                    if actor.role=="student":
                        for point in actor.points:
                            self.assertFalse(near_door(interior(name,level), point), (name, point))
        for level in range(2):
            crowd = population(interior("exam", level))
            self.assertEqual(sum(actor.role == "student" for actor in crowd), 0)
            self.assertTrue(any(actor.role == "teacher" for actor in crowd))

    def test_snapshot_looks_are_stable_and_valid(self):
        crowd = self.outdoor()
        first = snapshot(self.game, self.user)
        looks = [actor[4] for actor in first["actors"] if actor[1] in ("student", "teacher")]
        self.assertTrue(looks)
        for look in looks:
            appearance(look)
        second = snapshot(self.game, self.user)
        self.assertEqual([actor[4] for actor in first["actors"]],
                         [actor[4] for actor in second["actors"]])
        self.assertGreater(len({tuple(sorted(look.items())) for look in looks}), 1)
        self.assertTrue(all(len(actor) >= 7 for actor in first["actors"]
                            if actor[1] in ("student", "teacher")))
        self.assertGreater(len({actor.look.gender for actor in crowd}), 1)

    def test_player_cannot_walk_through_npc(self):
        crowd = self.outdoor()
        npc = crowd[0]
        npc.pos = (0, -880)
        player = self.user.camera.player
        player.place(0, -900)
        for _ in range(40):
            player.move(self.campus, 0.05, 0, 1, 0, blockers=(npc.pos,))
        self.assertLess(player.y, npc.pos[1] - 10)
        self.assertGreater(hypot(player.x - npc.pos[0], player.y - npc.pos[1]), 11)

    def test_students_sidestep_or_wait_and_yield_to_teachers(self):
        room = interior("academic", 0)
        students = [actor for actor in population(room) if actor.role == "student"]
        teacher = next(actor for actor in population(room) if actor.role == "teacher")
        a, b = students
        a.pos, b.pos = (-8, 40), (8, 40)
        a.path, b.path = [(8, 40)], [(-8, 40)]
        a.wait = b.wait = 0
        start = a.pos, b.pos
        for _ in range(8):
            a.tick(room, 0.1, others=(a, b, teacher), players=())
            b.tick(room, 0.1, others=(a, b, teacher), players=())
        self.assertTrue(a.pos != start[0] or b.pos != start[1] or a.wait or b.wait)
        self.assertGreater(hypot(a.pos[0] - b.pos[0], a.pos[1] - b.pos[1]), 8)
        student = a
        student.pos = (0, 50)
        teacher.pos = (0, 58)
        student.path = [(0, 70)]
        teacher.path = [(0, 40)]
        before = teacher.pos
        student.tick(room, 0.2, others=(student, teacher), players=())
        teacher.tick(room, 0.2, others=(student, teacher), players=())
        self.assertNotEqual(teacher.pos, before)

    def test_doorway_wait_does_not_shove_player(self):
        player = self.user.camera.player
        player.place(0, -90)
        npc = self.outdoor()[0]
        npc.pos = (0, -100)
        npc.path = [(0, -80)]
        held = player.x, player.y
        npc.tick(self.campus, 0.3, others=(npc,), players=(player,))
        self.assertEqual((player.x, player.y), held)

    def test_nearby_crowns_sway_and_trunks_stay(self):
        campus = Campus()
        with patch.object(campus, "geometry", []), patch.object(campus, "tree_sites", []):
            tree(campus, 100, 200, False, 1.5)
            crowns = [poly for _, material, poly in campus.geometry if isinstance(material, Sway)
                      or (isinstance(material, tuple) and material and isinstance(material[0], Sway))]
            trunks = [pt for _, material, poly in campus.geometry for pt in poly if pt[2] <= 25]
            self.assertTrue(crowns)
            self.assertTrue(all((x - 100) ** 2 + (y - 200) ** 2 <= 6.5 ** 2 + 1e-6
                                for x, y, z in trunks))
            from graphics.trees import sway_point
            sample = crowns[0][0]
            sway = next(material if isinstance(material, Sway) else material[0]
                        for _, material, poly in campus.geometry if poly is crowns[0] or poly == crowns[0])
            moved = sway_point(sway, sample, 0.8, (100, 180, 25), True)
            still = sway_point(sway, sample, 0.8, (100, 180, 25), False)
            far = sway_point(sway, sample, 0.8, (100, 900, 25), True)
            self.assertNotEqual(moved, sample)
            self.assertEqual(still, sample)
            self.assertEqual(far, sample)
            trunk = next(pt for pt in trunks)
            self.assertEqual(sway_point(sway, trunk, 0.8, (100, 180, 25), True), trunk)
