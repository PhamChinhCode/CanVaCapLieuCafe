"""Dung toan bo: STEP tung chi tiet (toa do may), STL (tu the in), STEP lap rap, kiem tra va cham.
   python build.py [--quick]"""
import sys, os, json, itertools, time
from math import cos, sin, radians
from build123d import *
import parts as P
from params import *

OUT = os.path.join(P.HERE, "..")
PLA = 1.24e-3  # g/mm3

# ten -> (ham, mau, xoay dua ve tu the in, so luong, vat lieu/ghi chu)
L_E = P.chute_loc("entry").inverse()
PRINT = {
    "01_de_trai": (P.base_left, "#39424e", Rot(0, 0, 0), 1),
    "02_de_phai": (P.base_right, "#39424e", Rot(180, 0, 0), 1),
    "03_chan_do_khay": (P.leg, "#39424e", Rot(0, 0, 0), 4),
    "04_khay_tron": (P.track, "#566573", Rot(0, 0, 0), 1),
    "05_dia_quay": (P.wheel, "#f2f3f4", Rot(0, 0, 0), 1),
    "06_thanh_gat": (P.diverter, "#e74c3c", Rot(180, 0, 0), 1),
    "07a_mang_vao": (P.chute_entry, "#7f8c8d", L_E, 1),
    "07b_mang_ra": (P.chute_exit, "#7f8c8d", P.chute_loc("exit").inverse(), 1),
    "09_gia_do_mang_vao": (P.entry_bracket, "#39424e", Rot(0, 90, 0), 1),
    "08_con_day_coc": (P.pusher, "#e74c3c", L_E, 1),
    "10_khay_chua": (P.tray, "#566573", Rot(0, 0, 0), 1),
    "11_coc": (P.cup, "#b9770e", Rot(0, 0, 0), 4),
    "12_thap_do": (P.tower, "#39424e", Rot(0, 90, 0), 1),
    "13_dem_loadcell": (P.lc_spacer, "#95a5a6", Rot(0, 0, 0), 1),
    "14_than_cap_lieu": (P.feeder_body, "#1f77d0", Rot(0, 0, 0), 1),
    "15_nap_cap_lieu": (P.feeder_cover, "#5dade2", Rot(180, 0, 0), 1),
    "16_pheu": (P.hopper, "#d6dbdf", Rot(180, 0, 0), 1),
    "17_khop_noi": (P.coupler, "#2c3e50", Rot(0, -90, 0), 1),
    "18_then_keo": (P.drive_key, "#e74c3c", Rot(90, 0, 0), 2),
    "19_truc_vit": (P.auger, "#f5b301", Rot(0, 90, 0), 1),
    "20_gia_hong_ngoai_dia": (P.ir_disc_bracket, "#27ae60", Rot(0, 90, 0) * Rot(0, 0, -IR_DA), 1),
    "21_gia_hong_ngoai_coc": (P.ir_cup_bracket, "#27ae60", Rot(0, -90, 0), 1),
}

def screw(sz, x, y, z, rot=Rot(0, 0, 0)):
    return Pos(x, y, z) * rot * P._imp(f"iso4762_socket_head_cap_screw_{sz}.step")

def assembly():
    """dict ten -> (shape, mau)"""
    A = {}
    for n, (f, col, _, q) in PRINT.items():
        s = f()
        if len(s.solids()) != 1: print("!! nhieu solid", n, [round(x.volume, 2) for x in s.solids()])
        A[n] = (s if isinstance(s, Solid) else s.solids()[0], col)
    leg = A.pop("03_chan_do_khay")[0]
    for k in range(4): A[f"03_chan_do_khay_{k+1}"] = (Rot(0, 0, 90 * k) * leg, "#39424e")
    cup = A.pop("11_coc")[0]
    A["11_coc_cho_1"] = (Pos(0, 66.5, FLOOR_TOP) * cup, "#b9770e")
    A["11_coc_cho_2"] = (P.chute_loc("entry") * Pos(P.U_WAIT, 0, CHUTE_T + .1) * cup, "#b9770e")
    A["08_con_day_coc"] = (P.pusher(P.PUSH_U0), "#e74c3c")
    A["11_coc_dang_rot"] = (Pos(-R_PITCH, 0, FLOOR_TOP) * cup, "#b9770e")
    steel, alu = "#aab0b6", "#c8ccd0"
    A["M1_dong_co_dia_quay"] = (P.motor_wheel(), "#222222")
    A["M2_dong_co_truc_vit"] = (P.motor_auger(), "#222222")
    A["LC_loadcell_1kg"] = (P.load_cell(), alu)
    for n, (x, y, z) in P.sensors().items():
        A["S_" + n] = (Pos(x, y, z) * Rot(180, 0, 0) * P._imp("inductive_sensor_M12_FreeCAD-library.step"), "#d35400")
    A["S_hong_ngoai_coc"] = (Pos(IR_CUP_X, 0, IR_CUP_Z) * P.ir_sensor(4), "#f39c12")
    A["S_hong_ngoai_dia"] = (Rot(0, 0, IR_DA) * Pos(0, -IR_DR, IR_DZ) * Rot(0, 90, 0) * P.ir_sensor(5), "#f39c12")
    dn, up = Rot(0, 0, 0), Rot(180, 0, 0)
    B = []
    for x in (-15.5, 15.5):
        for y in (-15.5, 15.5):
            B.append(("m3x8", x, y, FLOOR_TOP - 2, dn))
            B.append(("m3x10", MOTOR_X + MWALL_T, x, AX_Z + y, Rot(0, 90, 0)))
    for x in P.LC_SENSE: B.append(("m4x16", x, 0, BODY_BOT + 7, dn))
    for x in P.LC_FIXED: B.append(("m5x20", x, 0, TOWER_TOP - 8, up))
    for x, y in P.COVER_SCREWS:
        for s in (-1, 1): B.append(("m3x16", x, s * y, AX_Z + 6, dn))
    for a in P.DIV_FEET:
        B.append(("m3x16", (R_OUT + 1) * cos(radians(a)), (R_OUT + 1) * sin(radians(a)), FLOOR_TOP + WALL_H + 6, dn))
    for x, y in P.TOWER_SCREWS: B.append(("m4x12", x, y, 4.2, up))
    for x, y in P.BRACKET_SCREWS: B.append(("m4x16", x, y, 4.2, up))
    for x, y in P.LEGS: B.append(("m4x16", x, y, 3.4, up))
    for q in (-IR_DSA, IR_DSA): B.append(("m3x10", IR_DSR * sin(radians(IR_DA + q)), -IR_DSR * cos(radians(IR_DA + q)), FLOOR_TOP + WALL_H + 10, dn))
    for x, z in P.IR_CUP_SCR:
        for s in (-1, 1): B.append(("m3x10", x, s * 23, z, Rot(-90 * s, 0, 0)))
    for i, (sz, x, y, z, r) in enumerate(B): A[f"V{i+1:02d}_{sz}"] = (screw(sz, x, y, z, r), steel)
    return A

# giao nhau co chu dich: ren vit an vao lo moi (tu tao ren) / ren loadcell / ren dong co
def interferences(A):
    res = []
    bbs = {n: s.bounding_box() for n, (s, _) in A.items()}
    for a, b in itertools.combinations(A, 2):
        p, q = bbs[a], bbs[b]
        if any(getattr(p.max, k) < getattr(q.min, k) or getattr(q.max, k) < getattr(p.min, k) for k in "XYZ"): continue
        try:
            i = A[a][0] & A[b][0]
            v = sum(x.volume for x in i.solids()) if i else 0
        except Exception as e:
            v = -1
        if v > .05 or v < 0: res.append((a, b, round(v, 2)))
    return res

def main():
    quick = "--quick" in sys.argv
    t = time.time(); A = assembly(); print("dung hinh", round(time.time() - t, 1), "s")
    info = {}
    for n, (f, col, rot, q) in PRINT.items():
        s = A.get(n, A.get(n + "_1", A.get(n + "_dang_rot")))[0]
        pr = rot * s; b = pr.bounding_box(); pr = Pos(-b.center().X, -b.center().Y, -b.min.Z) * pr
        b = pr.bounding_box()
        info[n] = dict(so_luong=q, V_cm3=round(s.volume / 1000, 1), in_mm=[round(v, 1) for v in (b.size.X, b.size.Y, b.size.Z)], valid=s.is_valid)
        print(n, info[n])
        if n != "19_truc_vit": export_stl(pr, f"{OUT}/STL/{n}.stl", tolerance=.03, angular_tolerance=.15)
        else:                                                            # luoi truc vit goc co vai tam giac suy bien -> don cho kin
            import trimesh
            export_stl(pr, f"{OUT}/STL/{n}.stl", tolerance=.05, angular_tolerance=.2)
            m = trimesh.load(f"{OUT}/STL/{n}.stl"); m.merge_vertices(digits_vertex=3); m.update_faces(m.nondegenerate_faces()); m.update_faces(m.unique_faces()); m.fill_holes()
            print("truc vit kin:", m.is_watertight); m.export(f"{OUT}/STL/{n}.stl")
        export_step(s, f"{OUT}/STEP/{n}.step")
    json.dump(info, open(f"{OUT}/docs/parts.json", "w"), indent=1)
    ch = []
    for n, (s, c) in A.items():
        s.label = n; s.color = Color(c); ch.append(s)
    asm = Compound(label="may_can_cap_lieu_ca_phe", children=ch)
    export_step(asm, f"{OUT}/STEP/00_LAP_RAP_TONG.step")
    vis = f"{OUT}/sim/visual"; os.makedirs(vis, exist_ok=True)
    for n, (s, c) in A.items():
        if n[0] != "V" and "11_coc" not in n: export_stl(s, f"{vis}/{n}.stl", tolerance=.08, angular_tolerance=.25)
    export_stl(P.cup(), f"{vis}/coc.stl", tolerance=.05, angular_tolerance=.2)
    vit = Compound(children=[s for n, (s, c) in A.items() if n[0] == "V"]); export_stl(vit, f"{vis}/vit.stl", tolerance=.1, angular_tolerance=.4)
    json.dump({n: c for n, (s, c) in A.items() if n[0] != "V"}, open(f"{vis}/colors.json", "w"))
    if not quick:
        for r in interferences(A): print("GIAO", r)
    print("xong", round(time.time() - t, 1), "s")

if __name__ == "__main__":
    main()
