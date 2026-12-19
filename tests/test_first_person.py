"""Headless first-person movement, selection and gait checks."""
import unittest
from unittest.mock import patch

from config import EYE_HEIGHT
from entities.student import Student
from graphics.camera import Camera
from graphics.first_person import draw_body, hand_pose, step_pose
from world.layout import DECK_HEIGHT, DECK_START, DECK_Y
from world.state import Campus, solid_box


class FirstPersonTests(unittest.TestCase):
    def setUp(self):
        self.camera = Camera()
        self.player = self.camera.player
        self.campus = Campus()

    def test_blocked_motion_stops_gait(self):
        solid_box(self.campus,0,-1100,100,20)
        for _ in range(100):
            self.camera.advance(self.campus,.02,0,0,1,0)
        self.assertEqual(self.player.y,-1110-self.player.radius)
        phase = self.player.phase
        self.camera.advance(self.campus,.02,0,0,1,0)
        self.assertEqual(self.player.phase,phase)
        self.assertFalse(self.player.moving)

    def test_view_and_body_share_position(self):
        self.player.place(DECK_START+50,DECK_Y)
        self.assertEqual(self.player.eye_height,DECK_HEIGHT+EYE_HEIGHT)
        self.camera.advance(self.campus,.01,100,2000,0,0)
        self.assertEqual(self.camera.pitch,-89)
        self.assertEqual(self.player.phase,0)
        self.assertEqual((self.camera.x,self.camera.y),(self.player.x,self.player.y))

    def test_walking_and_stopping(self):
        self.camera.advance(self.campus,.08,0,0,1,0)
        self.assertNotEqual(step_pose(self.player,-1)[1],step_pose(self.player,1)[1])
        self.assertNotEqual(hand_pose(self.player,-1)[1],hand_pose(self.player,1)[1])
        walking = hand_pose(self.player,1)
        self.player.stop()
        for side in (-1,1):
            self.assertEqual(step_pose(self.player,side)[2],0)
        self.assertEqual(self.player.eye_height,EYE_HEIGHT)
        self.assertNotEqual(hand_pose(self.player,1),walking)

    def test_selection_survives_reset_without_head_in_view(self):
        student = Student(skin=4,jacket=2)
        self.player.place(0,-1000,student)
        self.camera.reset()
        self.assertEqual(self.player.student,student)
        self.assertIsNot(self.player.student,student)
        with patch("graphics.first_person.glBegin") as begin, \
                patch("graphics.first_person.glEnd"), \
                patch("graphics.first_person.glPushMatrix"), \
                patch("graphics.first_person.glPopMatrix"), \
                patch("graphics.first_person.glTranslatef"), \
                patch("graphics.first_person.glRotatef"), \
                patch("graphics.first_person.glVertex3f"), \
                patch("graphics.first_person.color"):
            draw_body(self.camera)
            begin.assert_called()
