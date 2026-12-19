import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from systems.preferences import Preferences
from unittest.mock import patch

import main
from graphics.creator import Creator
from graphics.viewport import Viewport
from systems.play import Play


class LandingTests(unittest.TestCase):
    def setUp(self):
        for name,value in (("creator",Creator(landing=True)),("play",Play(main.campus)),
                           ("viewport",Viewport()),("camera",main.Camera())):
            self.enterContext(patch.object(main,name,value))
        self.enterContext(patch.object(main,"glutPostRedisplay"))

    def test_shortcuts_and_back(self):
        for k,mode in ((b"h","host"),(b"J","join"),(b"\r","solo")):
            main.keyboard(k,0,0)
            self.assertEqual(main.creator.choice,mode)
            self.assertFalse(main.creator.landing)
            self.assertIsNone(main.play.game)
            main.keyboard(b"\x1b",0,0)
            self.assertTrue(main.creator.landing)

    def test_scaled_buttons(self):
        for size in ((1000,800),(1920,1057),(800,900)):
            v=main.viewport=Viewport(*size)
            dx,dy=v.padding
            for i,choice in enumerate(("solo","host","join")):
                main.mouse(0,0,int((180+dx)*v.scale),int((390+i*86+dy)*v.scale))
                self.assertEqual(main.creator.choice,choice)
                main.keyboard(b"\x1b",0,0)

    def test_join_confirmation(self):
        main.keyboard(b"j",0,0)
        main.mouse(0,0,720,710)
        self.assertEqual(main.play.mode,"join")
        self.assertTrue(main.creator.active)
        main.keyboard(b"\x1b",0,0)
        self.assertEqual(main.play.mode,"creator")

    def test_solo(self):
        main.mouse(0,0,850,310)
        self.assertTrue(main.creator.landing)
        main.keyboard(b"\r",0,0)
        main.keyboard(b"\r",0,0)
        self.assertFalse(main.creator.active)
        self.assertEqual(main.play.mode,"play")
        self.assertTrue(main.play.briefing)
        main.keyboard(b"\r",0,0)
        self.assertFalse(main.play.briefing)

    def test_settings_and_defaults(self):
        with patch.object(Preferences,"save",return_value=True):
            main.creator.prefs=Preferences()
            main.mouse(0,0,140,610)
            self.assertEqual(main.creator.page,"settings")
            main.mouse(0,0,370,370)
            main.mouse(0,0,70,440)
            main.mouse(0,0,180,520)
            self.assertEqual(main.creator.prefs,Preferences(105,65,True))
            main.keyboard(b"r",0,0)
            self.assertEqual(main.creator.prefs,Preferences())
            main.keyboard(b"\x1b",0,0)
            self.assertEqual(main.creator.page,"title")

    def test_local_preferences(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/"settings.json"
            prefs=Preferences(200,85,True)
            self.assertTrue(prefs.save(path))
            self.assertEqual(Preferences.load(path),prefs)
            path.write_text("bad file")
            self.assertEqual(Preferences.load(path),Preferences())
            for _ in range(40):
                prefs.adjust("speed>")
                prefs.adjust("fov<")
            self.assertEqual(prefs,Preferences(200,55,True))

    def test_camera_input_for_solo_and_guest(self):
        from unittest.mock import Mock
        main.creator.prefs=Preferences(200,75,True)
        main.keyboard(b"\r",0,0)
        main.keyboard(b"\r",0,0)
        main.keyboard(b"\r",0,0)
        guest=Mock()
        guest.read.return_value=[]
        for link in (None,guest):
            main.play.link=link
            main.camera.pitch=main.camera.heading=0
            main.play.update(main.camera,main.creator,Mock(),(.01,10,10,0,0))
            self.assertAlmostEqual(main.camera.heading,2.6)
            self.assertAlmostEqual(main.camera.pitch,2.6)
        main.play.update(main.camera,main.creator,Mock(center=None,shift=Mock(return_value=False)),
                         (.05,0,0,0,0,1,0))
        self.assertGreater(main.camera.heading,2.6)

    def test_confirm_or_cancel_exit(self):
        with patch.object(main,"controls") as controls:
            main.mouse(0,0,180,680)
            main.keyboard(b"\x1b",0,0)
            controls.request_close.assert_not_called()
            main.keyboard(b"\x1b",0,0)
            main.keyboard(b"y",0,0)
            controls.request_close.assert_called_once()
