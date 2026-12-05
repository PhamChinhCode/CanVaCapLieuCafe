"""Global layout dimensions and mating datums for the Coffee Weighing & Auger Feeder System.

Global coordinate convention:
- Origin (0, 0, 0): Center of the rotary indexing turntable on the tabletop bottom plane.
- XY plane: Machine footprint (+X right, -X left toward auger stand, +Y entry, -Y exit/collection).
- +Z: Vertically upward.

Weighing architecture (Loss-in-Weight):
- A 1 kg YZC-131 parallel-beam load cell (80 x 12.7 x 12.7 mm) is mounted between the
  elevated fixed support stand ("giá đỡ") and the floating upper cradle ("auger_cradle")
  that carries the 1st NEMA 17 motor, auger feeder, and coffee hopper ("bồn chứa").
"""

# --- Base platform & rotary track ("băng tròn") ---
BASE_THICKNESS = 8.0
BASE_X_MIN = -245.0
BASE_X_MAX = 115.0
BASE_Y_MIN = -215.0
BASE_Y_MAX = 175.0

# Rotary indexing geometry
CUP_PITCH_RADIUS = 65.0  # cups index at (+Y entry, -X fill, -Y exit, +X idle)
TRACK_INNER_R = 38.0
TRACK_OUTER_R = 92.0
TRACK_FLOOR_Z = 54.0  # top surface where cups slide
TRACK_FLOOR_THICKNESS = 6.0  # floor spans Z = 48..54
TRACK_WALL_HEIGHT = 20.0  # outer retaining wall rises Z = 54..74
TRACK_WALL_THICKNESS = 4.0

# Rotary NEMA 17 motor at (0, 0) upright (+Z shaft)
# Imported stepper_motor_nema17_l0040_single_shaft:
#   body Z=0..40, pilot Z=40..43 (R=8.883), shaft Z=43..54.805 (D=5.0)
ROTARY_MOTOR_Z_REAR = 6.0  # 2 mm pocket floor in base
ROTARY_MOTOR_FACE_Z = ROTARY_MOTOR_Z_REAR + 40.0  # 46.0 mm
ROTARY_MOTOR_FLANGE_TOP_Z = ROTARY_MOTOR_FACE_Z + 2.5  # 48.5 mm (0.5 mm clear under starwheel)
ROTARY_SHAFT_TIP_Z = ROTARY_MOTOR_Z_REAR + 54.805  # 60.805 mm
NEMA17_FRAME = 42.3
NEMA17_BOLT_SPACING = 31.0  # +/-15.5 mm
NEMA17_PILOT_DIA = 22.0
NEMA17_SHAFT_DIA = 5.0

# Rotary 4-pocket starwheel (clears 49.0 pilot boss & 48.5 flange & 54.0 track floor)
STARWHEEL_Z_BOT = TRACK_FLOOR_Z + 1.5  # 55.5 mm
STARWHEEL_ARM_THICKNESS = 10.0  # Z = 55.5..65.5 mm
STARWHEEL_OUTER_R = 82.0  # 10 mm clear inside 92 mm outer wall & entry/exit chutes
STARWHEEL_HUB_R = 12.0  # clears M3 screws at R=21.9 mm
STARWHEEL_HUB_Z_BOT = 49.5  # 0.5 mm clear above 49.0 pilot boss, 1.0 mm clear above flange

# Cup ("hộp đựng")
CUP_OD = 46.0
CUP_ID = 41.0
CUP_HEIGHT = 40.0
CUP_WALL = 2.5
CUP_BOTTOM_THICKNESS = 3.0

# Entry & Exit Guide Rails ("thanh dẫn hướng") & Product Collection Zone ("vùng chứa sản phẩm")
CHUTE_CHANNEL_WIDTH = CUP_OD + 4.0  # 50.0 mm
RAIL_THICKNESS = 4.0
RAIL_HEIGHT = 20.0
ENTRY_Y_START = 89.0  # outside 92 mm track outer wall opening (sqrt(92^2 - 25^2) = 88.5)
ENTRY_Y_END = 165.0
EXIT_Y_START = -89.0
EXIT_Y_END = -134.0
TRAY_X_CENTER = 0.0
TRAY_Y_CENTER = -170.0
TRAY_WIDTH = 110.0
TRAY_DEPTH = 76.0
TRAY_WALL_H = 18.0

# --- Elevated Auger Feeder + Stepper + Hopper + 1kg Load Cell ---
# Auger assembly points along +X: closed motor end at X = -163.0, open discharge mouth at X = -58.0
AUGER_AXIS_Y = 0.0
AUGER_AXIS_Z = 128.0  # bottom of 38.5 mm barrel is 108.75 mm (> 94.0 mm cup top)
AUGER_OPEN_END_X = -58.0  # overhangs cup centered at X = -65.0
AUGER_CLOSED_END_X = AUGER_OPEN_END_X - 105.0  # -163.0 mm
AUGER_SPOUT_X = AUGER_CLOSED_END_X + 10.5  # -152.5 mm (17 mm spout pointing +Z)
AUGER_EAR_X = AUGER_CLOSED_END_X + 6.0  # -157.0 mm (ear Z_local=2..10 -> center X=-157)
AUGER_EAR_SPAN = 58.5  # ear centers at +/-23.405 mm

# 1st NEMA 17 Stepper driving the auger along +X
AUGER_MOTOR_FACE_X = -190.0  # leaves 27 mm coupling bay (-190 to -163)
AUGER_MOTOR_REAR_X = AUGER_MOTOR_FACE_X - 40.0  # -230.0 mm
AUGER_COUPLER_X_START = -186.5  # 3.5 mm from motor face (0.5 mm clear of 3 mm pilot boss)
AUGER_COUPLER_LEN = 20.5  # ends at -166.0 (0.5 mm clear of yellow_auger collar at -165.5)

# Floating upper cradle ("auger_cradle") carrying NEMA 17 + blue_housing + hopper
CRADLE_Z_BOT = 101.5
CRADLE_Z_TOP = 106.5  # 0.35 mm clear below NEMA 17 motor body bottom (128 - 21.15 = 106.85)
CRADLE_X_MIN = -196.0
CRADLE_X_MAX = -112.0

# 1 kg YZC-131 Load Cell (80 x 12.7 x 12.7 mm) mounted along X under cradle
LOADCELL_LENGTH = 80.0
LOADCELL_WIDTH = 12.7
LOADCELL_HEIGHT = 12.7
LOADCELL_X_MIN = -195.0  # fixed end (-195..-170) bolted to stand
LOADCELL_X_MAX = LOADCELL_X_MIN + LOADCELL_LENGTH  # -115.0 (sensing end -140..-115 bolted to cradle)
LOADCELL_SPACER_H = 2.5
LOADCELL_Z_TOP = CRADLE_Z_BOT - LOADCELL_SPACER_H  # 99.0 mm
LOADCELL_Z_BOT = LOADCELL_Z_TOP - LOADCELL_HEIGHT  # 86.3 mm

# Elevated fixed support stand ("giá đỡ") supporting fixed end of load cell
STAND_SPACER_H = 4.0
STAND_TOP_Z = LOADCELL_Z_BOT - STAND_SPACER_H  # 82.3 mm
STAND_BEAM_THICKNESS = 8.0  # Z = 74.3..82.3 mm
STAND_LEG_X_LEFT = -205.0
STAND_LEG_X_RIGHT = -130.0  # 38 mm clear of rotary track (X=-92)
STAND_LEG_Y_OFFSET = 42.0

# Hopper ("bồn chứa") seated over 17 mm spout (top at Z = 128 + 33 = 161.0 mm)
HOPPER_NECK_Z_BOT = AUGER_AXIS_Z + 22.0  # 150.0 mm (slips over upper 11 mm of 17 mm spout)
HOPPER_CONE_Z_BOT = AUGER_AXIS_Z + 35.0  # 163.0 mm
HOPPER_CONE_Z_TOP = AUGER_AXIS_Z + 86.0  # 214.0 mm
HOPPER_TOP_Z = AUGER_AXIS_Z + 112.0  # 240.0 mm
HOPPER_TOP_OD = 84.0
HOPPER_WALL = 2.5

# --- Linear RGB Colors ---
COLOR_BASE = (0.18, 0.20, 0.23)
COLOR_STAND = (0.24, 0.27, 0.31)
COLOR_CRADLE = (0.30, 0.34, 0.39)
COLOR_TRACK = (0.22, 0.25, 0.29)
COLOR_CHUTE = (0.26, 0.30, 0.35)
COLOR_STARWHEEL = (0.86, 0.88, 0.91)
COLOR_HOPPER = (0.90, 0.92, 0.94)
COLOR_CUP = (0.76, 0.56, 0.36)
COLOR_COUPLER = (0.35, 0.38, 0.42)
COLOR_LOADCELL = (0.75, 0.78, 0.82)
