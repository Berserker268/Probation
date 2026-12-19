"""Solo teammate steering. Bots follow, attend class and attempt the current objective."""
from math import atan2, degrees, dist

from systems.actions import action, pos, seat
from systems.doors import doorway
from systems.patrol import route
from systems.view import checkpoint
from world.layout import BUILDINGS


def class_seat(game, user):
    seats = [((-x if game.course == 0 else x), y)
             for x in (46, 94, 142, 190) for y in (95, 136)]
    return seats[user.id % len(seats)]


def busy(game, user):
    if game.finished:
        return False
    if game.kind == "CLASS":
        return not (user.present or user.id in game.proxies)
    if game.kind == "BREAK":
        return user.item == "ASSIGNMENT" or not all(record.submitted for record in user.records)
    paper = user.paper
    return bool(paper and paper.open and not paper.done)


def walk(user, goal):
    player = user.camera.player
    here = pos(player)
    if dist(here, goal) < 10:
        user.motion = (0, 0, False)
        user.path = []
        return
    room = player.room
    if user.goal != goal or not user.path:
        user.goal = goal
        user.path = route(room, here, goal) if room else [goal]
    while user.path and dist(here, user.path[-1]) < 8:
        user.path.pop()
    target = user.path[-1] if user.path else goal
    user.camera.heading = degrees(atan2(target[0] - player.x, target[1] - player.y))
    user.motion = (1, 0, False)


def campus_goal(player, dest):
    if abs(player.x - dest[0]) > 50:
        return dest[0], player.y
    return dest


def use_if_ready(game, user, want):
    door = doorway(user.camera.player)
    if not door:
        return False
    _, name, level = door
    if want == "exit" and name is None:
        game.key(user, "e")
        user.path = []
        return True
    if want == "enter" and name:
        game.key(user, "e")
        user.path = []
        return True
    if want == "lift" and name and level != getattr(user.camera.player.room, "level", None):
        game.key(user, "e")
        user.path = []
        return True
    return False


def pursue(game, user, building, mark):
    player = user.camera.player
    if player.room is None:
        if not building:
            user.motion = (0, 0, False)
            return
        entrance = BUILDINGS[building].entrance
        if use_if_ready(game, user, "enter"):
            return
        walk(user, campus_goal(player, (entrance[0], entrance[1] - 40)))
        return
    if building and player.room.name != building:
        if use_if_ready(game, user, "exit"):
            return
        walk(user, (0, 16))
        return
    if building and player.room.level and mark and player.room.name == building:
        # Ground-floor objectives stay on the lobby floor.
        if use_if_ready(game, user, "lift"):
            return
        walk(user, (55, 16))
        return
    label, op = action(game, user)
    if op in ("heist", "book") and any(teacher.sees(player.room, pos(player))
                                       for teacher in game.teachers(player)):
        game.key(user, "v")
        user.motion = (0, 0, False)
        return
    if op in ("attend", "heist", "submit", "sit", "book", "food", "snack"):
        game.key(user, "e")
        user.motion = (0, 0, False)
        return
    if game.kind == "CLASS":
        walk(user, class_seat(game, user))
        return
    if game.kind == "BREAK" and user.item == "ASSIGNMENT":
        walk(user, (-118, 180) if player.room.name == "academic" else (0, 16))
        return
    if game.kind == "BREAK":
        walk(user, (-80, 105) if player.room.name == "faculty" else (0, 16))
        return
    if game.kind == "EXAM":
        walk(user, seat(user.id))
        return
    if mark:
        walk(user, mark)
        return
    user.motion = (0, 0, False)


def follow(game, user):
    leader = game.players.get(0)
    if not leader:
        user.motion = (0, 0, False)
        return
    player = user.camera.player
    other = leader.camera.player
    if player.room is None and other.room is None:
        if dist(pos(player), pos(other)) < 40:
            user.motion = (0, 0, False)
            return
        walk(user, campus_goal(player, pos(other)))
        return
    if player.room and other.room and player.room.name == other.room.name and player.room.level == other.room.level:
        if dist(pos(player), pos(other)) < 36:
            user.motion = (0, 0, False)
            return
        walk(user, pos(other))
        return
    if player.room:
        if use_if_ready(game, user, "exit"):
            return
        walk(user, (0, 16))
        return
    if other.room:
        entrance = BUILDINGS[other.room.name].entrance
        if use_if_ready(game, user, "enter"):
            return
        walk(user, campus_goal(player, (entrance[0], entrance[1] - 40)))
        return
    walk(user, campus_goal(player, pos(other)))


def answer_exam(game, user):
    paper = user.paper
    user.motion = (0, 0, False)
    if paper.index in paper.known and paper.index not in paper.answers:
        game.key(user, str(paper.questions[paper.index][2] + 1))
        return
    if paper.index not in paper.answers:
        game.key(user, "r")
        return
    if all(i in paper.answers or i not in paper.known for i in range(len(paper.questions))):
        if paper.known and len(paper.answers) >= len(paper.known):
            game.key(user, "x")


def steer(game, user):
    if game.finished or user.detention:
        user.motion = (0, 0, False)
        return
    if user.paper and user.paper.seated and not user.paper.done:
        answer_exam(game, user)
        return
    if busy(game, user):
        _, building, mark = checkpoint(game, user)
        pursue(game, user, building, mark)
        return
    follow(game, user)
