import unittest
from time import sleep
from entities.student import Student
from systems.actions import action, seat
from systems.doors import interior
from systems.lan import Host,join
from systems.patrol import visible,route
from systems.session import Session, Participant
from systems.term import Record, Paper
from systems.view import snapshot
from world.state import Campus


class TermTests(unittest.TestCase):
    def setUp(self):
        self.g=Session(Campus())
        self.u=self.g.players[0]=Participant(0,Student())
        self.p=self.u.camera.player

    def place(self,room,x,y):
        self.p.place(x,y,room=interior(room,0))

    def test_attendance(self):
        for n,bans in ((0,4),(29,4),(30,2),(49,2),(50,1),(69,1),(70,0)):
            r=Record(100,n,n)
            self.assertEqual(sum(not r.eligible() for _ in range(4)),bans)
        self.place("academic",-46,79)
        self.g.key(self.u,"e")
        self.g.advance()
        self.assertEqual(self.u.records[0].learned,1)
        self.g.advance()
        self.place("faculty",80,105)
        self.g.key(self.u,"v")
        self.g.key(self.u,"e")
        r=self.u.records[1]
        self.assertEqual((r.official,r.learned),(1,0))
        r.attend(False)
        self.assertEqual((r.official,r.total),(1,2))

    def test_distribution(self):
        papers=[Paper(Record(1,1,1),i,0,0) for i in range(4)]
        self.assertTrue(all(len(p.known)==10 for p in papers))
        self.assertEqual(set.union(*(p.known for p in papers)),set(range(16)))
        p=Paper(Record(1,1,0),0,0,0)
        p.reveal(-1)
        p.reveal(1)
        self.assertEqual(p.known,set(range(11,20)))

    def test_proxy_and_inspection(self):
        self.place("academic",-46,79)
        self.g.key(self.u,"v")
        self.g.key(self.u,"p")
        self.assertIn(0,self.g.proxies)
        teacher=self.g.teachers(self.p)[0]
        teacher.distracted=0
        teacher.path=[]
        teacher.wait=1
        teacher.pos=(-46,80)
        self.g.tick(.1)
        self.assertFalse(self.g.proxies)
        teacher.distracted=3
        self.g.key(self.u,"p")
        self.g.advance()
        self.assertEqual(self.u.records[0].learned,1)

    def test_patrol(self):
        r=interior("academic",0)
        self.assertFalse(visible(r,(-80,130),(80,130)))
        path=route(r,(-77,182),(-77,40))
        self.assertLess(path[0][1],50)

    def test_heist_and_suspicion(self):
        self.place("faculty",-80,105)
        t=self.g.teachers(self.p)[0]
        t.pos=(-80,90)
        for _ in range(2):
            self.g.key(self.u,"e")
        self.assertTrue(self.u.detention)
        self.u.detention=0
        self.g.key(self.u,"v")
        self.g.key(self.u,"e")
        self.assertEqual(self.u.item,"ASSIGNMENT")
        self.place("academic",-118,180)
        self.g.key(self.u,"e")
        self.assertTrue(self.u.records[0].submitted)

    def test_throw_and_stamina(self):
        self.place("cafe",0,119)
        self.u.stamina=10
        self.g.key(self.u,"e")
        self.assertEqual(self.u.stamina,100)
        self.g.key(self.u,"throw")
        self.assertTrue(self.g.flights)
        self.g.projectiles(.6)
        self.assertTrue(self.g.items)
        self.u.motion=(-1,0,True)
        self.g.tick(.1)
        self.assertLess(self.u.stamina,100)

    def test_four_seats_and_share(self):
        for i in range(4):
            u=self.g.players[i]=Participant(i,Student())
            u.records[0].attend(True)
            x,y=seat(i)
            u.camera.player.place(x,y-18,room=interior("exam",0))
        self.g.slot=3
        self.g.begin()
        for u in self.g.players.values():
            self.assertEqual(action(self.g,u)[1],"sit")
            self.g.key(u,"e")
        a,b=self.g.players[0],self.g.players[1]
        self.g.key(a,"v")
        self.g.key(a,"g")
        self.assertIn(0,b.paper.known)
        self.g.key(a,str(a.paper.questions[0][2]+1))
        self.g.key(a,"x")
        self.g.advance()
        self.assertEqual(a.records[0].scores,[1])

    def test_timeout_restores_aisle(self):
        self.place("exam",-94,31)
        self.u.records[0].attend(True)
        self.g.slot=3
        self.g.begin()
        for _ in range(2):
            self.g.key(self.u,"e")
            self.assertEqual((self.p.x,self.p.y),seat(0))
            self.assertEqual(self.p.eye_height,21)
            if _==0:
                self.g.key(self.u,"e")
            else:
                self.g.remaining=.01
                self.g.tick(.03)
            self.assertEqual((self.p.x,self.p.y),(-94,31))
            self.assertFalse(self.p.seated)

    def test_shared_lan_progress(self):
        h=Host(self.g,0)
        self.addCleanup(h.close)
        guest=join("127.0.0.1",Student(),h.listener.getsockname()[1])
        self.addCleanup(guest.sock.close)
        def pump():
            frames=[]
            for _ in range(10):
                h.poll(True)
                sleep(.003)
                frames.extend(guest.read())
            return frames[-1]
        self.assertEqual(pump()["lobby"],[0,1])
        h.started=True
        p=self.g.players[1].camera.player
        p.place(-46,79,room=interior("academic",0))
        guest.send({"key":"e"})
        data=pump()
        self.assertEqual(data["target"],"CHECKED IN")
        self.assertTrue(any(a[1]=="teacher" for a in data["actors"]))
        self.g.advance()
        self.assertEqual(self.g.players[1].records[0].learned,1)
        self.g.players[1].item="ASSIGNMENT"
        p.place(-118,180,room=p.room)
        guest.send({"key":"e"})
        self.assertEqual(pump()["item"],"")
        self.assertTrue(self.u.records[0].submitted)
        self.g.advance()
        self.g.advance()
        p.place(-44,31,room=interior("exam",0))
        guest.send({"key":"e"})
        self.assertTrue(pump()["seated"])
        guest.send({"key":"1"})
        pump()
        self.assertEqual(self.g.players[1].paper.answers,{0:0})
        self.g.advance()
        self.g.advance()
        self.assertIn("DAY 2",pump()["status"])

    def test_whole_term(self):
        for _ in range(20):
            self.u.present=True
            if self.u.paper:
                self.u.paper.answers={i:q[2] for i,q in enumerate(self.u.paper.questions)}
            self.g.advance()
        self.assertTrue(self.g.finished)
        self.assertEqual(self.u.records[0].grade(),85)
        self.assertEqual(snapshot(self.g,self.u)["rows"][0],"GRADUATED")

    def test_lan(self):
        for n in (2,3,4):
            with self.subTest(players=n):
                h=Host(self.g,0)
                clients=[]
                try:
                    for _ in range(n-1):
                        clients.append(join("127.0.0.1",Student(),h.listener.getsockname()[1]))
                    for _ in range(10):
                        h.poll(True)
                        sleep(.003)
                    self.assertEqual(len(self.g.players),n)
                    h.started=True
                    for client in clients:
                        list(client.read())
                        client.send({"motion":[1,0,True,90,0,False]})
                    x=self.g.players[1].camera.x
                    for _ in range(5):
                        h.poll(True)
                        self.g.tick(.04)
                        sleep(.004)
                    self.assertGreater(self.g.players[1].camera.x,x)
                    self.assertEqual(list(clients[0].read())[-1]["team"],n)
                    clients[0].sock.close()
                    for _ in range(4):
                        h.poll(False)
                        sleep(.004)
                    self.assertEqual(len(self.g.players),n-1)
                finally:
                    for c in clients:
                        c.sock.close()
                    h.close()
