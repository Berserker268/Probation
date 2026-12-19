"""Per-player wire view. Never send the answer key or another player's paper."""
from math import atan2, degrees, dist
from config import BUILDING_NAMES
from systems.actions import zone,pos,seat,action
from systems.patrol import visible
from systems.term import COURSES,EXAMS,PASS,GRADE_SCALE
from world.layout import BUILDINGS
from world.rooms import FLOORS, floor_plan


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


def standings(game):
    rows=[]
    for peer in game.players.values():
        grades=[record.grade() for record in peer.records]
        cgpa=sum(grades)/len(grades)*GRADE_SCALE/100
        rows.append((cgpa,peer.id))
    rows.sort(key=lambda item:(-item[0],item[1]))
    return rows


def checkpoint(game,u):
    target,building=objective(game,u)
    p=u.camera.player
    if not building:
        return target,None,None
    if p.room:
        if p.room.name!=building:
            return target,building,p.room.targets.get("lift",(0,20))
        if game.kind=="CLASS":
            return target,building,((-118 if game.course==0 else 118),120)
        if game.kind=="BREAK" and u.item=="ASSIGNMENT":
            return target,building,(-118,180)
        if game.kind=="BREAK":
            return target,building,(-80,105)
        return target,building,seat(u.id)
    return target,building,BUILDINGS[building].entrance


def snapshot(game,u):
    c=u.camera
    p=c.player
    area=zone(p)
    room=p.room
    title=BUILDING_NAMES[room.name]+" / "+FLOORS[room.level] if room else "CAMPUS"
    target,building,mark=checkpoint(game,u)
    bearing=None
    if building and not room:
        x,y=BUILDINGS[building].entrance
        bearing=degrees(atan2(x-p.x,y-p.y))
    actors=[]
    def add(point,role,heading=0,phase=0,look=None,height=0,idle=0,act=""):
        if dist(point,pos(p))<380 and visible(room,pos(p),point):
            actors.append((point,role,heading,phase,look,height,idle,act))
    for actor in game.people(p):
        add(actor.pos,actor.role,actor.heading,actor.phase if actor.path else 0,
            vars(actor.look), idle=actor.idle, act=getattr(actor,"act",""))
    for peer in game.players.values():
        other=peer.camera.player
        if peer!=u and zone(other)==area:
            add(pos(other),"peer",peer.camera.heading,other.phase if other.moving else 0,vars(other.student),idle=0)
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
        table=standings(game)
        place=next(i+1 for i,(_,pid) in enumerate(table) if pid==u.id)
        rows=["GRADUATED" if min(grades)>=PASS else "TERM COMPLETE / PROBATION",
              f"CGPA {sum(grades)/len(grades)*GRADE_SCALE/100:.2f} / {GRADE_SCALE}",
              f"RANK {place} OF {len(table)}"]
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
        table=standings(game)
        place=next(i+1 for i,(_,pid) in enumerate(table) if pid==u.id)
        rows.append(f"RANK {place} OF {len(table)} BY CGPA")
    elif paper and paper.seated:
        i=paper.index
        prompt,choices,key=paper.questions[i]
        rows=[f"{EXAMS[game.day]} / {COURSES[game.course]}    {i+1} OF 20",prompt,
              "     ".join(f"{j+1}  {s}" for j,s in enumerate(choices)),
              "INSIGHT  "+(choices[key] if i in paper.known else "UNKNOWN"),
              "MARKED  "+(choices[paper.answers[i]] if i in paper.answers else "BLANK"),
              "Q / R BROWSE     G PASS INSIGHT     X SUBMIT",
              "E STAND / LOOK FOR BOOKS AT REAR DESKS"]
    table=standings(game)
    place=next(i+1 for i,(_,pid) in enumerate(table) if pid==u.id)
    floor=None if not room else (room.name,room.level,room.width,room.depth)
    grades=[record.grade() for record in u.records]
    board=dict(cgpa=sum(grades)/len(grades)*GRADE_SCALE/100,
               grades=[(name,record.grade()) for name,record in zip(COURSES,u.records)],
               attendance=[(name,record.official,record.total) for name,record in zip(COURSES,u.records)],
               objective=target,
               status="TERM ENDED" if game.finished else f"DAY {game.day+1} / {game.kind} / {int(game.remaining+.99)} S",
               controls=("WASD MOVE","ARROWS LOOK","E USE","T JOURNAL","ESC DASHBOARD","L LEAVE"))
    return dict(seated=p.seated,area=area,pose=(p.x,p.y,c.heading,c.pitch,p.phase,p.stride,p.strafe),
                actors=actors,title=title,target=target,bearing=bearing,rows=rows,
                checkpoint=building,mark=mark,floor=floor,rank=place,field=len(table),
                rooms=floor_plan(room) if room else [],
                board=board,
                status=board["status"],
                item=u.item,stamina=u.stamina,risk=u.suspicion,aim=u.aim,
                prompt=action(game,u)[0],finished=game.finished,
                note="DETENTION "+str(int(u.detention+1)) if u.detention else
                     u.message if u.notice else "",team=len(game.players))
