"""Dimensional parameters for the auger feeder housing, screw, and assembly.

Coordinate convention:
- Origin (0, 0, 0): center of the outer flat end face of the blue housing.
- XY plane: radial cross-section (+Y points toward the top spout, +/-X along the two side ears).
- +Z axis: along the barrel from the closed motor end (Z=0) toward the open end (Z=BARREL_LENGTH).
"""

# --- User-specified dimensions (mm) ---
BARREL_OD = 38.5
SPOUT_OD = 17.0
EAR_OUTER_SPAN = 58.5

# --- Blue housing inferred dimensions (mm) ---
BARREL_WALL = 1.5
BARREL_ID = BARREL_OD - 2.0 * BARREL_WALL  # 35.5 mm
BARREL_LENGTH = 105.0
END_WALL_THICKNESS = 2.5

# Top radial spout
SPOUT_WALL = 1.5
SPOUT_ID = SPOUT_OD - 2.0 * SPOUT_WALL  # 14.0 mm
SPOUT_Z_CENTER = 10.5
SPOUT_TOP_Y = 33.0  # protrudes ~13.75 mm above barrel OD/2 (19.25 mm)

# Central bearing boss on closed end (-Z direction)
CENTER_BOSS_OD = 13.8
CENTER_COUNTERBORE_ID = 10.2
CENTER_COUNTERBORE_DEPTH = 2.4  # from front of boss (Z=-2.2) into end wall
CENTER_BOSS_PROTRUSION = 2.2
CENTER_BEARING_ID = 7.6  # inner step guiding auger neck

# Side mounting ears (total span = 58.5 mm => X = +/-29.25 mm)
EAR_HALF_SPAN = EAR_OUTER_SPAN / 2.0  # 29.25 mm
EAR_Z_START = 2.0
EAR_Z_THICKNESS = 8.0
EAR_CENTER_X = 24.25
EAR_HEX_CIRCUM_R = 7.2
EAR_HOLE_ID = 7.0
EAR_NECK_HALF_H = 5.5

# Front 2x3 motor-mounting boss clusters (symmetric +/-X)
CLUSTER_CENTER_X = 12.6
CLUSTER_DX = 4.2
CLUSTER_DY = 4.2
CLUSTER_BOSS_OD = 3.8
CLUSTER_HOLE_ID = 2.0
CLUSTER_PROTRUSION = 1.8
CLUSTER_WEB_THICKNESS = 1.8

# --- Yellow auger inferred dimensions (mm) ---
AUGER_OD = 34.0  # 0.75 mm radial clearance inside 35.5 mm barrel ID
AUGER_PITCH = 20.5
AUGER_TURNS = 3.73
AUGER_FLIGHT_Z_START = 15.0
AUGER_FLIGHT_HEIGHT = AUGER_PITCH * AUGER_TURNS  # ~76.5 mm
AUGER_FLIGHT_THICKNESS = 2.2

# Cruciform (+) shaft
AUGER_CORE_OD = 5.2
AUGER_RIB_OD = 9.0
AUGER_RIB_THICKNESS = 2.4
AUGER_TOTAL_LENGTH = 100.0
AUGER_Z_FRONT = -2.5  # protrudes 2.5 mm out past Z=0 end face
AUGER_Z_TIP = AUGER_Z_FRONT + AUGER_TOTAL_LENGTH  # 97.5 mm (7.5 mm recessed inside 105 mm barrel)

# Drive hub & TT motor Double-D socket
HUB_COLLAR_OD = 9.2
HUB_COLLAR_Z_END = 0.0
HUB_NECK_OD = 7.2
HUB_NECK_Z_END = 13.5
TT_SHAFT_OD = 5.4
TT_SHAFT_FLATS = 3.8
TT_SOCKET_DEPTH = 11.5

# --- Linear RGB colors for CAD Viewer & STEP ---
COLOR_BLUE_HOUSING = (0.04, 0.42, 0.85)
COLOR_YELLOW_AUGER = (0.95, 0.58, 0.02)
