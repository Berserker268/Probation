"""Per-player wire view. Never send the answer key or another player's paper."""
from math import atan2, degrees, dist
from config import BUILDING_NAMES
from systems.actions import zone,pos,seat,action
from systems.patrol import visible
from systems.term import COURSES,EXAMS,PASS,GRADE_SCALE
from world.layout import BUILDINGS
from world.rooms import FLOORS


def objective(game,u):
    if game.finished:
        return "FINAL RESULTS",None
    course=COURSES[game.course]
    if game.kind=="CLASS":
        if u.present or u.id in game.proxies:
            return "CHECKED IN" if u.present else "PROTECT YOUR PROXY",None
        return "ONNESHA / "+course+" / E BY A CHAIR","academic"
    if game.kind=="BREAK":
        if u.item=="ASSIGNMENT":
            return "ONNESHA / SUBMIT AT TEACHER DESK","academic"
        if not all(r.submitted for r in u.records):
            return "SURJODOY / DEAN DESK / TAKE FILE","faculty"
        return "PREPARE FOR EXAMS","exam"
    paper=u.paper
    if not paper.open:
        return "BARRED / "+course,None
    if paper.done:
        return "PAPER SUBMITTED",None
    return f"EXAM HALL / {course} / FIRST ROW / SEAT {u.id+2} FROM LEFT","exam"


def snapshot(game,u):
    c=u.camera
    p=c.player
    area=zone(p)
    room=p.room
    title=BUILDING_NAMES[room.name]+" / "+FLOORS[room.level] if room else "CAMPUS"
    target,building=objective(game,u)
    bearing=None
    if building and not room:
        x,y=BUILDINGS[building].entrance
        bearing=degrees(atan2(x-p.x,y-p.y))
    actors=[]
    def add(point,role,heading=0,phase=0,look=None,height=0):
        if dist(point,pos(p))<380 and visible(room,pos(p),point):
            actors.append((point,role,heading,phase,look,height))
    for actor in game.people(p):
        add(actor.pos,actor.role,actor.heading,actor.phase if actor.path else 0)
    for peer in game.players.values():
        other=peer.camera.player
        if peer!=u and zone(other)==area:
            add(pos(other),"peer",peer.camera.heading,other.phase if other.moving else 0,vars(other.student))
    if area==("academic",0):
        for point in game.proxies.values():
            add(point,"dummy")
    for place,point,item in game.items:
        if place==area:
            add(point,item)
    for place,start,end,item,elapsed,owner in game.flights:
        if place==area:
            t=elapsed/.55
            add(tuple(a+t*(b-a) for a,b in zip(start,end)),item,height=(1-t)*(15+32*t))
    rows=[]
    paper=u.paper
    if game.finished:
        grades=[r.grade() for r in u.records]
        rows=["GRADUATED" if min(grades)>=PASS else "TERM COMPLETE / PROBATION",
              f"CGPA {sum(grades)/len(grades)*GRADE_SCALE/100:.2f} / {GRADE_SCALE}"]
        for name,r in zip(COURSES,u.records):
            rows.extend([f"{name} / {r.grade():.1f} OF 100",
                         "PAPERS   "+"   ".join(f"{s}/20" for s in r.scores)])
    elif u.journal:
        rows=["DAILY PLAN / T TO CLOSE","ART > MATH > BREAK > ART EXAM > MATH EXAM",
              "ONNESHA / ART LEFT / MATH RIGHT / P FOR PROXY",
              "SURJODOY / DEAN FILE LEFT / RECORDS RIGHT",
              "DELIVER FILES TO EACH CLASS TEACHER DESK",
              "TRIPTI / FOOD AT COUNTER / F DROP / RIGHT CLICK THROW",
              "V WHISTLE / SHIFT SPRINT / E INTERACT"]
        for name,r in zip(COURSES,u.records):
            rows.append(f"{name}   PRESENT {r.official}/{r.total}   LEARNED {r.learned}   GRADE {r.grade():.1f}"+
                        ("   FILED" if r.submitted else ""))
    elif paper and paper.seated:
        i=paper.index
        prompt,choices,key=paper.questions[i]
        rows=[f"{EXAMS[game.day]} / {COURSES[game.course]}    {i+1} OF 20",prompt,
              "     ".join(f"{j+1}  {s}" for j,s in enumerate(choices)),
              "INSIGHT  "+(choices[key] if i in paper.known else "UNKNOWN"),
              "MARKED  "+(choices[paper.answers[i]] if i in paper.answers else "BLANK"),
              "Q / R BROWSE     G PASS INSIGHT     X SUBMIT",
              "E STAND / LOOK FOR BOOKS AT REAR DESKS"]
    return dict(seated=p.seated,area=area,pose=(p.x,p.y,c.heading,c.pitch,p.phase,p.stride,p.strafe),
                actors=actors,title=title,target=target,bearing=bearing,rows=rows,
                status="TERM ENDED" if game.finished else f"DAY {game.day+1} / {game.kind} / {int(game.remaining+.99)} S",
                item=u.item,stamina=u.stamina,risk=u.suspicion,aim=u.aim,
                prompt=action(game,u)[0],finished=game.finished,
                note="DETENTION "+str(int(u.detention+1)) if u.detention else
                     u.message if u.notice else "",team=len(game.players))
