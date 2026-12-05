"""Thong so chung (mm). Goc toa do: tam dia quay, mat ban. Z huong len.
Tram nap coc = +Y, tram rot/can = -X, cua ra = -Y. Dia quay nguoc chieu kim dong ho (nhin tu tren)."""
from math import tan, sin, cos, acos, radians, degrees

# --- Coc ---
CUP_OD, CUP_WALL, CUP_H, CUP_FLOOR = 50.0, 1.6, 55.0, 3.0

# --- Khay tron (track) ---
BASE_T = 8.0
FLOOR_TOP, FLOOR_T = 80.0, 6.0
MOTOR_FACE_Z = FLOOR_TOP - FLOOR_T      # 74: dong co treo duoi san
R_PITCH, R_IN, WALL = 68.0, 95.0, 4.0
R_OUT = R_IN + WALL
WALL_H = 20.0
LAND_Y = 99.0                           # mep san o cua vao/ra
LUG_Y = 109.5                           # tai bat mang
XE = -24.0                              # tam mang ra lech ve phia coc den
CH_W, CH_WALL = 54.0, 3.0               # be rong long mang
LEG_XY = 60.0                           # 4 chan tai (+-60, +-60)

# --- Dia quay ---
WHEEL_Z0, WHEEL_T, WHEEL_R = FLOOR_TOP + 2.0, 8.0, 85.0
POCKET_R, POCKET_C = 26.0, 67.0
HUB_TOP = WHEEL_Z0 + 17.5

# --- cam bien hong ngoai E18-D80NK bao coc (ren M18, kich thuoc tu file 3D cua cam bien) ---
IR_D, IR_NUT_D, IR_NUT_T = 18.0, 23.3, 8.1          # ren, dai oc (duong kinh ngoai, day)
IR_GAP = 50.0                                       # mat cam bien -> vat (cam bien doc duoc tu 5 cm)
IR_OUT = 5.0                                        # mat cam bien nho khoi dai oc truoc
IR_CUP_Z, IR_CUP_X = 95.5, -93.0 - IR_GAP           # bao coc: nam ngang trong thap
IR_CUP_ADJ = 8.0                                    # truot +-8 mm

# --- cong tac hanh trinh KW12-3 co banh xe, ti vao cam 4 dinh tren moay o dia ---
CAM_HI, CAM_LO = 17.0, 13.5                         # ban kinh dinh / chan cam: hanh trinh con lan 3.5 mm
CAM_A1, CAM_A2 = 6.0, 28.0                          # nua goc dinh phang / nua goc chan doc
SW_DA, SW_Z = 22.2, WHEEL_Z0 + 15.25                # goc con lan lech khoi -Y (ve phia +X), cao do giua con lan
SW_OP = 13.5                                        # tam lo bat -> dinh con lan khi dang bi nhan (diem tac dong danh dinh 14.5)
SW_ADJ = 1.5                                        # chinh xa/gan tam dia
SW_DADJ, SW_DSA, SW_DSR = 5.0, 4.0, 89.3            # xoay +-5 do quanh tam dia; 2 vit M3 o +-4 do, ban kinh 89.3

# --- Mang nghieng ---
SLOPE = {'entry': 24.0, 'exit': 26.0}   # coc tu troi; vao: co con day truot theo trong luong phia sau
DROP, RAMP_Y = 7.0, 94.5                # bac roi o ngo vao (cao hon san, thap hon mat dia de vanh dia chan coc) va vi tri mep bac
CHUTE_L, CHUTE_T, CHUTE_H = 165.0, 4.0, 18.0
CHUTE_LX, TRAY_L = 62.0, 108.0          # mang ra ngan + khay chua cung mat doc

# --- Bo cap lieu ---
CUP_TOP = FLOOR_TOP + CUP_H             # 135
BODY_BOT = CUP_TOP + 6.0                # 141
AX_Z = BODY_BOT + 25.0                  # 166: tam truc vit
X0 = -160.0                             # goc Z=0 cua truc vit (truc vit huong +X)
# truc vit that: do bang thuoc kep (duong kinh ngoai, 3 doan dai, tong dai); con lai uoc luong tu anh +-0.3 mm
AUG_OD = 35.5
AUG_COLLAR, AUG_NECK, AUG_BODY, AUG_L = 3.0, 4.5, 103.0, 111.3     # 2 doan vat = phan du chia doi
AUG_BEV = (AUG_L - AUG_COLLAR - AUG_NECK - AUG_BODY) / 2
COLLAR_D, NECK_D, RIB_D = 10.0, 8.0, 9.8                           # (anh)
AUG_PITCH, AUG_TURNS = 23.7, 4                                      # (anh)
SOCK_D, SOCK_F, SOCK_L = 5.4, 3.8, 7.8                             # lo truyen dong 2 mat phang: CHUA DO tren chi tiet that
AUG_Z0 = X0 - 2.5                       # mat dau truc vit
AUG_SH = AUG_Z0 + AUG_L - AUG_BODY      # vai: dau doan mang canh vit
AUG_TIP = AUG_Z0 + AUG_L
BORE_R = AUG_OD / 2 + 1.0               # ho 1 mm moi ben
OUT_X0, OUT_X1 = X0 + 77.0, X0 + 104.0  # cua xa
NOSE_R, NOSE_X1 = RIB_D / 2 + .3, AUG_TIP + .8      # o do dau tron o vach truoc
FRONT_X = NOSE_X1 + 3.4
MWALL_T = 6.0
MOTOR_X = -197.0                        # mat bich dong co truc vit
BEAR_X0, BEAR_X1 = AUG_Z0 + AUG_COLLAR + AUG_BEV + .2, AUG_SH - AUG_BEV - .2  # o do co truc vit, ro doc truc ~0.3 mm moi phia
BEAR_R = NECK_D / 2 + .2
BARREL_HALF_W, EAR_HALF_W = 24.0, 31.0
COVER_H = 34.0
COVER_SCREWS = [(X0 + 6.5, 27.0), (X0 + 62.0, 27.0), (FRONT_X - 6.5, 27.0)]
IN_X0, IN_X1, IN_W = X0 + 18.5, X0 + 46.5, 28.0   # co pheu 28 x 28
MOUTH, MOUTH_Z0, MOUTH_Z1 = 20.0, BORE_R - 1, 26.0         # mieng vao truc vit 20 x 20, loe dan len co pheu (cao do so voi truc)
HOP_T, HOP_H1, HOP_H2 = 100.0, 62.0, 22.0         # pheu: mieng, cao phan con, cao phan thang
PLUG = 3.0                              # thanh co pheu

# --- Loadcell 80x12.7x12.7 ---
LC_X0, LC_X1 = -189.0, -109.0           # dau do (M4) phia -X, dau co dinh (M5) phia +X
LC_SPACER = 3.0
LC_TOP = BODY_BOT - LC_SPACER           # 138
LC_BOT = LC_TOP - 12.7                  # 125.3
LC_SENSE = (LC_X0 + 5, LC_X0 + 20)
LC_FIXED = (LC_X1 - 20, LC_X1 - 5)
TOWER_TOP = LC_BOT - 3.3                # 122
STOP_X = (LC_SENSE[0] + LC_SENSE[1]) / 2

# --- De ---
BX0, BX1, BY = -172.0, 106.0, 104.0
LAP0, LAP1 = -72.0, -48.0

# --- Duong thoat coc (tam coc) ---

EX_T0 = 230.0                                  # goc bat dau cham thanh dan trong (235 cong hon nhung ket coc khi ma sat 0.4)
EX_YE = -97.0                                  # tu day coc di thang theo -Y trong mang

def exit_path(n=60):
    """Tam coc (x,y) theo thanh dan huong trong: cung Bezier tiep tuyen voi vong tam coc roi tiep tuyen voi truc mang ra."""
    a = radians(EX_T0); p0 = (R_PITCH * cos(a), R_PITCH * sin(a)); t = (-sin(a), cos(a))
    p1 = (XE, p0[1] + t[1] * (XE - p0[0]) / t[0]); p2 = (XE, EX_YE)
    out = [tuple((1 - u) ** 2 * p0[k] + 2 * u * (1 - u) * p1[k] + u * u * p2[k] for k in (0, 1)) for u in (i / n for i in range(n + 1))]
    return out + [(XE, EX_YE - 2 * k) for k in range(1, 6)]
