"""Assemble all campus landmarks and place scenery."""
from config import BUILDING_NAMES, CREAM, FIELD, FOUNTAIN_Y
from math import cos, sin, sqrt
from world.buildings import building
from world.fountain import fountain
from world.furniture import (
    bench, cafe_terrace, lamp, notice_board,
    path_bench, sign,
)
from world.geometry import box, tile
from world.grounds import boundary, fence, grounds, rear_court, sports_ground
from world.lake import park
from world.layout import BUILDINGS
from world.plants import bed, tree, tree_shadow
from world.state import solid_box


def draw_campus(campus):
    if not campus.distant:
        campus.tree_sites.clear()
        campus.prop_boxes.clear()
        campus.prop_circles.clear()
        campus.seat_arcs.clear()
    shadow_layer = grounds(campus)
    cafe_terrace(campus)
    park(campus)
    sports_ground(campus)
    for name,spec in BUILDINGS.items():
        building(campus, name,spec)
        x,y = spec.entrance
        label = BUILDING_NAMES[name].upper()
        sign(campus, x,y-36,44,label,min(2.45,100/(4*len(label)+3)))
        for side in (-1,1):
            bed(campus, x+side*min(112,spec.width/2-39),y-43,76)
            lamp(campus, x+side*76,y-82)
            if name!="cafe":
                box(campus, x+side*30,y-27,8,6,7,36,CREAM)
    fountain(campus)
    for side in (-1,1):
        for y in (-936,-744,-607,-472):
            lamp(campus, side*65,y,True)
            tree(campus, side*121,y+24,False,1.35)
            if y in (-744,-607):
                bed(campus, side*105,y-32)
        for direction in (-1,1):
            nx,ny = side*.72,direction*sqrt(1-.72**2)
            bench(campus, 140*nx,FOUNTAIN_Y+140*ny,nx,ny,140,54)
            bed(campus, side*189,FOUNTAIN_Y+direction*158)
        for i in range(10):
            tree(campus, side*(1210+22*sin(i*3)),-858+i*189,i%3,1.3+.3*cos(i))
        for i in range(7):
            tree(campus, side*(115+164*i),968+18*sin(i),True,1.45)
        for x,y in ((275,-438),(300,-193),(301,105),(180,387),(67,732)):
            tree(campus, side*x,y,False,1.45)
        for y in (-77,69):
            lamp(campus, side*420,y,True)

    for x,y in ((-1000,244),(-791,271),(-610,82),(-702,-334),
                (-926,-330),(-629,714),(-895,630),(568,-642),
                (953,-698),(748,-836),(365,750),(572,317)):
        tree(campus, x,y,True,1.7)
        tree(campus, x+57,y-34,False,1.36)
    for x,y in ((-606,322),(-469,408),(-233,449),(174,559),
                (441,367),(300,-379),(-454,-620),(-599,-517),(489,-723)):
        lamp(campus, x,y,True)
    for route,sample,side in (
        (6,7,1),(6,11,1),(8,6,-1),(6,44,1),
        (7,32,-1),(7,36,-1),(7,42,-1),(9,9,1),
        (8,10,1),(4,33,-1),(5,6,-1),(5,12,1),(1,41,1),
    ):
        path_bench(campus, route,sample,side)
    x,y = FIELD
    fence(campus, x,y-205,520)
    for i in range(4):
        solid_box(campus, x,y-243-19*i,356,20)
        box(campus, x,y-243-19*i,0,356,20,9*(i+1),0x58607e)
        tile(campus, x,y-243-19*i,356,16,CREAM if i%2 else 0xe97143,9*(i+1))
    rear_court(campus)
    notice_board(campus, -123,-838,"CAMPUS")
    notice_board(campus, 209,-412,BUILDING_NAMES["library"].upper())
    notice_board(campus, -217,210,"EXAM HALL")
    boundary(campus)
    if not campus.distant:
        first = len(campus.geometry)
        for site in campus.tree_sites:
            tree_shadow(campus, *site)
        shadows = campus.geometry[first:]
        del campus.geometry[first:]
        campus.geometry[shadow_layer:shadow_layer] = shadows
