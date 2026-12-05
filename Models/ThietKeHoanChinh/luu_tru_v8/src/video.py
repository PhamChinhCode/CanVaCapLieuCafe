import numpy as np, imageio
from PIL import Image, ImageDraw, ImageFont
F = lambda n, b=False: ImageFont.truetype(f"C:/Windows/Fonts/{'segoeuib' if b else 'segoeui'}.ttf", n)
class Video:
    def __init__(s, path, fps, target):
        s.w = imageio.get_writer(path, fps=fps, codec="libx264", quality=8, macro_block_size=8); s.h = []; s.T = target
        s.f1, s.f2, s.f3 = F(26, True), F(17), F(34, True)
    def add(s, im1, im2, t, gross, dosed, mode, nd, res, tq):
        s.h.append((t, gross))
        im = Image.fromarray(im1); ins = Image.fromarray(im2).crop((290, 60, 990, 660)).resize((420, 360), Image.LANCZOS)
        im.paste(ins, (848, 12)); d = ImageDraw.Draw(im, "RGBA"); d.rectangle((848, 12, 1268, 372), outline=(60, 70, 80, 255), width=2)
        d.text((858, 16), "Bộ cấp liệu (nhìn xuyên)", font=s.f2, fill=(30, 40, 50))
        d.rounded_rectangle((12, 12, 400, 150), 8, fill=(255, 255, 255, 215))
        d.text((24, 16), mode, font=s.f1, fill=(25, 60, 110)); d.text((24, 52), f"{max(0, dosed):5.1f} / {s.T:.0f} g", font=s.f3, fill=(150, 70, 10))
        d.text((24, 98), f"t = {t:4.1f} s    Số cốc đã rót: {nd}", font=s.f2, fill=(40, 40, 40)); d.text((24, 120), f"Mô-men trục vít: {abs(tq):.2f} N·m", font=s.f2, fill=(40, 40, 40))
        x0, y0, x1, y1 = 848, 384, 1268, 560; d.rounded_rectangle((x0, y0, x1, y1), 8, fill=(255, 255, 255, 225))
        d.text((x0 + 10, y0 + 4), f"Khối lượng bột trên loadcell: {gross:.1f} g", font=s.f2, fill=(30, 40, 50))
        h = np.array(s.h[-1200:]); g0, g1 = min(h[:, 1].min(), gross - 1) - 1, h[:, 1].max() + 1; tx = max(h[-1, 0], 10)
        p = [(x0 + 12 + (x1 - x0 - 24) * q[0] / tx, y1 - 10 - (y1 - y0 - 42) * (q[1] - g0) / (g1 - g0)) for q in h]
        if len(p) > 1: d.line(p, fill=(200, 80, 20, 255), width=3)
        for k, r in enumerate(res): d.text((24, 160 + 24 * k), f"Cốc {r['coc']}: {r['trong_coc_g']:.1f} g  ({r['thoi_gian_s']} s)", font=s.f2, fill=(20, 90, 40))
        s.w.append_data(np.asarray(im))
    def close(s): s.w.close()
