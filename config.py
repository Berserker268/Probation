"""World dimensions, shared colours and camera tuning."""

CREAM, INK, GLASS = 0xffeedc, 0x323247, 0x719aae
WOOD, STONE, PATH = 0x995c47, 0xb38e81, 0xecd4bc
GRASS, SHADE = 0x8eb866, 0x527b58
EYE_HEIGHT = 25
FOUNTAIN_Y = -305
FIELD = (825,625)
GATE_Y = -1040
PORCH_END = GATE_Y - 200
PORCH_HALF = 100
GATE_HALF = 61  # Inside edges of the two pillar bases
GATE_DEPTH = 21
CLEARANCE = 6

# The residence assignments follow the left/right order in the supplied sketch.
BUILDING_NAMES = {
    "academic": "Onnesha", "faculty": "Surjodoy", "exam": "Exam Hall",
    "library": "Aysha Abed Library", "cafe": "Tripti",
    "cedar": "Malancho Hall", "maple": "Nikunjo Hall",
}
HALL_BY_GENDER = {"female": "cedar", "male": "maple"}

TRUNK_RADIUS = 6.5
BASIN_RADIUS = 76

START = (0, PORCH_END+40, 0, 0)

SPEED = 156.0
INDOOR_SPEED = 78.0
SENSITIVITY = .13
