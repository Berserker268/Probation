"""Spatial interactions on the current floor."""
from math import dist
from systems.doors import doorway
from systems.term import COURSES


def zone(p):
    return (p.room.name,p.room.level) if p.room else ("campus",0)


def pos(p):
    return p.x,p.y


def seat(pid):
    return (-94,-44,44,94)[pid],49


def action(game,user):
    p=user.camera.player
    if user.paper and user.paper.seated:
        return "LEAVE SEAT","stand"
    door=doorway(p)
    if door:
        return door[0],"door"
    point=pos(p)
    area=zone(p)
    if not user.item:
        for item in game.items:
            if item[0]==area and dist(item[1],point)<16:
                return "TAKE "+item[2],"pickup"
    if area==("cafe",0):
        if p.y>107 and abs(p.x)<117:
            return "SNACK AND TAKE FOOD","snack"
        if abs(p.x)>29:
            return "TAKE FOOD","food"
    if area==("library",0) and dist(point,(0,140))<29:
        return "TAKE A PAPER BALL","ball"
    if area==("faculty",0) and 81<p.y<152:
        if abs(p.x+80)<42:
            return "TAKE ASSIGNMENT","heist"
        if abs(p.x-80)<42:
            return "EDIT ATTENDANCE","edit"
    if area==("academic",0) and p.y>72:
        side=int(p.x>0)
        if user.item=="ASSIGNMENT" and p.y>=172 and abs(abs(p.x)-118)<62:
            return "SUBMIT ASSIGNMENT","submit"
        if game.kind=="CLASS" and game.course==side and not user.present:
            if any(dist((abs(p.x),p.y),(x,y))<=24 for x in (46,94,142,190)
                   for y in (95,136)):
                return "ATTEND "+COURSES[side],"attend"
    paper=user.paper
    if area==("exam",0) and paper and paper.open and not paper.done:
        if dist(point,seat(user.id))<24:
            return "SIT FOR EXAM","sit"
        side=1 if p.x>0 else -1
        if dist(point,(side*137,188))<35 and side not in paper.books:
            return "READ HIDDEN BOOK","book"
    return "",""


def interact(game,user):
    from systems.doors import use_door
    p=user.camera.player
    label,op=action(game,user)
    if op=="door":
        use_door(user.camera)
    elif op=="snack":
        user.stamina=100
        if not user.item:
            user.item="FOOD"
    elif op in ("heist","food","ball","pickup"):
        if user.item:
            return user.tell("DROP YOUR ITEM FIRST")
        if op=="pickup":
            item=next(i for i in game.items if i[0]==zone(p) and dist(i[1],pos(p))<16)
            game.items.remove(item)
            user.item=item[2]
        else:
            if op=="heist" and game.risky(user):
                return
            user.item={"heist":"ASSIGNMENT","food":"FOOD","ball":"PAPER"}[op]
    elif op=="edit" and not game.risky(user):
        for record in user.records:
            record.official=record.total
        user.tell("RECORDS UPDATED / KNOWLEDGE UNCHANGED")
    elif op=="submit":
        user.item=""
        for peer in game.players.values():
            peer.records[int(p.x>0)].submitted=True
            peer.tell("TEAM ASSIGNMENT FILED")
    elif op=="attend":
        game.proxies.pop(user.id,None)
        user.present=True
        user.tell("CHECKED IN")
    elif op=="book" and not game.risky(user):
        user.paper.reveal(1 if p.x>0 else -1)
        user.tell("BOOK INSIGHTS ADDED")
    elif op=="sit":
        user.aisle=pos(p)
        p.x,p.y=seat(user.id)
        p.seated=user.paper.seated=True
        user.camera.heading=user.camera.pitch=0
        p.stop()
    elif op=="stand":
        user.stand()
