"""Thresholds for switching between campus and local floor coordinates."""
from functools import lru_cache
from world.layout import BUILDINGS
from config import BUILDING_NAMES
from world.rooms import Floor, FLOORS, LIFT_X
from world.teaching import academic, faculty, exam
from world.commons import library, cafe, residence

FURNISH = dict(academic=academic, faculty=faculty, exam=exam, library=library,
               cafe=cafe, cedar=residence, maple=residence)


@lru_cache(maxsize=4)
def interior(name,level):
    if not 0 <= level < BUILDINGS[name].floors:
        raise ValueError("Unknown floor")
    room = Floor(name,level)
    FURNISH[name](room)
    return room


def doorway(player):
    """Return the prompt and destination only within the relevant threshold."""
    room = player.room
    if room is None:
        for name,spec in BUILDINGS.items():
            x,y = spec.entrance
            if abs(player.x-x)<=42 and 0<y-player.y<=56:
                return "ENTER "+BUILDING_NAMES[name],name,0
    elif player.y<=29:
        if abs(player.x)<=21:
            if room.level:
                return "RETURN TO LOBBY",room.name,0
            return "EXIT TO CAMPUS",None,0
        if abs(player.x-LIFT_X)<=20 and BUILDINGS[room.name].floors>1:
            level = (room.level+1)%BUILDINGS[room.name].floors
            return "LIFT TO "+FLOORS[level]+" FLOOR",room.name,level
    return None


def use_door(camera):
    player = camera.player
    action = doorway(player)
    if not action:
        return False
    _,name,level = action
    if name is None:
        x,y = BUILDINGS[player.room.name].entrance
        player.place(x,y-58)
        camera.heading = 180
    else:
        room = interior(name,level)
        player.place(*room.targets["entrance"],room=room)
        camera.heading = 0
    camera.pitch = 0
    return True
