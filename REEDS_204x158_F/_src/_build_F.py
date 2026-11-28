# -*- coding: utf-8 -*-
"""
REED'S / 姜勒比  四果混合果汁汽水 —— 方向 F「鲜果飞溅 / FRUIT SPLASH」

参考用户提供的设计提案图重做：
  * 照片级写实鲜果切片（柠檬 / 西柚 / 石榴 / 蔓越莓）+ 粉橘水彩飞溅、水珠
  * 居中超大衬线 REED'S、宋体「姜勒比」、0/0 细线圆徽章、0 糖 0 脂
  * 满版 204.2 × 158 mm，正面 / 背面两联各 102.1 mm
  * 正面联 = 品牌 + 鲜果；背面联 = 淡飞溅底 + 配料 / 营养 / 条码 / 0 糖 0 脂
  * 额外：红黄渐变瓶盖印刷、正确瓶型满版贴合、自包含 SVG、矢量文字 PDF

规格：204.2 × 158 mm，渲染 12 px/mm ≈ 305 dpi（2450 × 1896）
"""
import os, math, random, base64, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pymupdf

ROOT = r"D:/加勒比姜汁饮品/标签设计稿"
OUT = os.path.join(ROOT, "REEDS_204x158_F")
SRC = os.path.join(OUT, "_src")
os.makedirs(OUT, exist_ok=True)

W, H = 204.2, 158.0
PANEL = W / 2.0                    # 102.1 mm，一联
PX = 12
PW, PH = int(round(W * PX)), int(round(H * PX))
NAME = "F_鲜果飞溅_FRUIT_SPLASH"
FRUIT = os.path.join(SRC, "素材", "Ultra_realistic_premium_commer_2026-11-28T08-56-08.png")
CAP_PATH = os.path.join(OUT, "瓶盖印刷.png")

PAPER = (250, 245, 239)
INK   = "#1C2B24"
SUB   = "#5E6259"
LINE  = "#DBD2C4"
GOLD  = "#A8752A"
SERIF = "'Times New Roman',Georgia,serif"
SONG  = "'SimSun','STSong','Songti SC',serif"
SANS  = "'Microsoft YaHei','Noto Sans SC',sans-serif"

FONT_B = "C:/Windows/Fonts/msyhbd.ttc"
FONT_R = "C:/Windows/Fonts/msyh.ttc"
FONT_TB = "C:/Windows/Fonts/timesbd.ttf"


# ---------------------------------------------------------------- SVG 基元
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def T(x, y, s, size=2.2, fill=INK, anchor="start", ls=0.3,
      fam=SANS, w=400, op=1.0):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size:.2f}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls:.2f}" font-family="{fam}" '
            f'font-weight="{w}" opacity="{op:.2f}">{esc(s)}</text>')


def line(x1, y1, x2, y2, color=LINE, sw=0.14, op=1.0, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{sw:.2f}" opacity="{op:.2f}"{d}/>')


def circle(cx, cy, r, color=INK, sw=0.16, op=1.0, fill="none"):
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" '
            f'stroke="{color}" stroke-width="{sw:.2f}" opacity="{op:.2f}"/>')


def rect(x, y, w, h, fill="#FFFFFF", op=1.0, rx=0, stroke=None, sw=0.12):
    st = f' stroke="{stroke}" stroke-width="{sw:.2f}"' if stroke else ""
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx:.2f}" fill="{fill}" opacity="{op:.2f}"{st}/>')


def barcode(x, y, w, h, seed=11):
    rnd = random.Random(seed)
    o = [rect(x, y, w, h, "#FFFFFF", 0.95, 0)]
    cx = x + 0.9
    while cx < x + w - 1.0:
        bw = rnd.choice([0.20, 0.30, 0.42, 0.58, 0.76])
        o.append(rect(cx, y + 0.5, bw, h - 2.4, INK, 1.0, 0))
        cx += bw + rnd.choice([0.22, 0.34, 0.48])
    o.append(T(x + w / 2, y + h - 0.35, "6 971234 567890", 1.20, INK,
               anchor="middle", ls=0.45, fam=SERIF))
    return "".join(o)


# ---------------------------------------------------------------- 生图素材清理
def clean_watermark(im):
    """右下角 'AI生成 WORKBUDDY' 水印位于 x>0.865w, y>0.895h；逐行用左侧干净背景重建。"""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    x0, y0 = int(0.865 * w), int(0.895 * h)
    ref_l, ref_r = int(0.72 * w), int(0.84 * w)
    band = 22
    for y in range(y0, h):
        base = np.median(a[y, ref_l:ref_r], axis=0)   # 该行干净背景色 (3,)
        a[y, x0:w] = base
        for x in range(max(0, x0 - band), x0):       # 左侧过渡带羽化
            k = (x - (x0 - band)) / band
            a[y, x] = a[y, x] * (1 - k) + base * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


# ---------------------------------------------------------------- 背景：纸白 + 写实鲜果
def build_background():
    rng = np.random.default_rng(20261128)
    arr = np.zeros((PH, PW, 3), np.float32)
    arr[:] = np.array(PAPER, np.float32)

    fruit = clean_watermark(Image.open(FRUIT))
    fy0, fy1 = 76.0, 158.0
    th = int(round((fy1 - fy0) * PX))          # 984
    tw = int(round(PANEL * PX))                 # 1225
    # 方形素材：按宽度铺满一联，再居中裁掉上下留白（水果团块占标签下半部约 64 mm）
    fr = fruit.resize((tw, tw), Image.LANCZOS)
    top = (tw - th) // 2
    fr = fr.crop((0, top, tw, top + th))
    fa = np.asarray(fr).astype(np.float32)
    fa = np.clip(fa * 1.01 + 2.0, 0, 255)
    fa[:, :, 1] *= 0.992                       # 轻微暖调，向纸白靠拢
    fa[:, :, 2] *= 0.980

    yy = np.arange(th, dtype=np.float32) / PX
    a = np.clip((yy - 1.0) / 9.0, 0, 1)
    a = a * a * (3 - 2 * a)                    # 顶部渐隐：水果自然浮出纸白
    b = np.clip((yy - 70.0) / 9.0, 0, 1)
    b = b * b * (3 - 2 * b)                    # 底部渐隐：保证四果名清晰
    alpha = a[:, None, None] * (1 - 0.97 * b[:, None, None])

    y1, y2 = int(fy0 * PX), int(fy1 * PX)
    for i, px0 in enumerate((0, tw)):
        if i == 0:
            al = alpha                          # 正面：满版鲜果
        else:
            gate = np.clip((yy - 20.0) / 12.0, 0, 1)
            gate = gate * gate * (3 - 2 * gate)
            al = alpha * 0.22 * gate[:, None, None]   # 背面：果纹延后浮现，卡片上方保持干净
        roi = arr[y1:y2, px0:px0 + tw]
        roi[:] = roi * (1 - al) + fa * al

    # 背面联法规区：暖白托底（画在背景层，避免 SVG 半透明渲染偏色），四周 2 mm 羽化
    X0, X1 = int(6 * PX), int((PANEL - 6) * PX)
    Y0, Y1 = int(95 * PX), int(155 * PX)
    kh, kw = Y1 - Y0, X1 - X0
    kmap = np.full((kh, kw), 0.86, np.float32)
    e = int(2 * PX)
    for i in range(e):
        v = 0.86 * (i / e)
        kmap[i, :] = np.minimum(kmap[i, :], v)
        kmap[-1 - i, :] = np.minimum(kmap[-1 - i, :], v)
        kmap[:, i] = np.minimum(kmap[:, i], v)
        kmap[:, -1 - i] = np.minimum(kmap[:, -1 - i], v)
    sub = arr[Y0:Y1, tw + X0:tw + X1]
    sub[:] = sub * (1 - kmap[..., None]) + np.array(PAPER, np.float32) * kmap[..., None]

    # 极细纸纹
    arr += rng.standard_normal((PH, PW, 1), dtype=np.float32) * 0.42
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


# ---------------------------------------------------------------- 文字层
def brand_block(cx, x0, is_back=False):
    o = []
    o.append(line(cx - 46, 6.2, cx + 46, 6.2, LINE, 0.12))
    o.append(T(x0 + 4, 5.35, "REED'S  ·  EST. 1987", 1.42, SUB, ls=0.32, fam=SERIF))
    o.append(T(x0 + PANEL - 4, 5.35,
               "FOUR FRUIT SPARKLING SODA" if not is_back else "INGREDIENTS · NUTRITION",
               1.42, SUB, anchor="end", ls=0.32, fam=SERIF))

    o.append(T(cx, 25.0, "REED'S", 17.0, INK, anchor="middle", ls=1.10, fam=SERIF))
    o.append(line(cx - 19, 29.1, cx + 19, 29.1, INK, 0.14, 0.55))
    o.append(T(cx, 37.6, "姜  勒  比", 6.0, INK, anchor="middle", ls=1.0, fam=SONG))
    o.append(T(cx, 44.3, "四果混合果汁汽水", 3.0, INK, anchor="middle", ls=0.65, fam=SONG))

    o.append(circle(cx, 55.6, 7.4, INK, 0.20, 0.85))
    o.append(T(cx, 57.9, "0/0", 6.2, INK, anchor="middle", ls=0.20, fam=SERIF))
    o.append(T(cx, 60.6, "SUGAR  /  FAT", 1.12, SUB, anchor="middle", ls=0.32, fam=SERIF))

    o.append(T(cx, 68.4, "0 糖  0 脂", 5.0, INK, anchor="middle", ls=1.30, fam=SONG, w=700))
    o.append(T(cx, 72.0, "ZERO SUGAR  ·  ZERO FAT", 1.85, SUB,
               anchor="middle", ls=0.62, fam=SERIF))
    o.append(line(cx - 30, 75.2, cx + 30, 75.2, LINE, 0.12, 0.85))
    return o


def front_panel(cx, x0):
    o = []
    o.append(T(x0 + 7, 82.5, "四种果汁", 2.50, INK, ls=0.55, fam=SONG))
    o.append(T(x0 + 7, 84.8, "FOUR FRUITS", 1.18, SUB, ls=0.40, fam=SERIF))
    o.append(T(x0 + PANEL - 7, 82.5, "净含量 500 mL", 2.45, INK,
               anchor="end", ls=0.28, fam=SONG))
    o.append(T(x0 + PANEL - 7, 84.8, "NET CONTENT 500 mL", 1.12, SUB,
               anchor="end", ls=0.30, fam=SERIF))
    return o


def back_panel(cx, x0):
    o = []
    # 参考图「营养信息」淡卡片边框（暖白托底已画在背景层）
    o.append(rect(x0 + 6, 95.0, PANEL - 12, 60.0, "none", 1.0, 1.8, LINE, 0.12))
    # 0/0 徽章 + 0 糖 0 脂
    bx = x0 + 10
    o.append(circle(bx + 8.2, 104.0, 7.6, INK, 0.18, 0.80))
    o.append(T(bx + 8.2, 106.3, "0/0", 6.0, INK, anchor="middle", ls=0.20, fam=SERIF))
    o.append(T(bx + 8.2, 108.9, "SUGAR / FAT", 1.05, SUB, anchor="middle", ls=0.28, fam=SERIF))
    o.append(T(bx + 21, 103.0, "0 糖 0 脂", 4.4, INK, ls=1.0, fam=SONG, w=700))
    o.append(T(bx + 21, 106.5, "ZERO SUGAR · ZERO FAT", 1.55, SUB, ls=0.5, fam=SERIF))
    o.append(line(bx, 113.2, x0 + PANEL - 10, 113.2, LINE, 0.12))

    o.append(T(bx, 118.2, "配料  /  INGREDIENTS", 1.95, INK, ls=0.25, fam=SONG))
    ing = ["水、柠檬汁、西柚汁、石榴汁、蔓越莓汁、浓缩果汁、",
           "二氧化碳、食用香精、柠檬酸（0 糖 0 脂 配方）"]
    for i, s in enumerate(ing):
        o.append(T(bx, 121.2 + i * 2.5, s, 1.45, SUB, ls=0.05, fam=SONG))

    o.append(T(bx, 128.6, "营养成分表  /  NUTRITION", 1.95, INK, ls=0.25, fam=SONG))
    o.append(T(bx, 130.8, "每 100 mL   per 100 mL", 1.20, SUB, ls=0.15, fam=SERIF))
    rows = [("能量 Energy", "0 kJ", "0%"), ("蛋白质 Protein", "0 g", "0%"),
            ("脂肪 Fat", "0 g", "0%"), ("碳水化合物 Carb.", "0 g", "0%"),
            ("— 糖 Sugars", "0 g", "—"), ("钠 Sodium", "0 mg", "0%")]
    for i, (a, b, c) in enumerate(rows):
        yy = 133.2 + i * 1.95
        o.append(T(bx, yy, a, 1.36, SUB, ls=0.04, fam=SONG))
        o.append(T(bx + 47, yy, b, 1.36, INK, anchor="end", ls=0.04, fam=SERIF))
        o.append(T(bx + 57, yy, c, 1.36, INK, anchor="end", ls=0.04, fam=SERIF))
        if i < len(rows) - 1:
            o.append(line(bx, yy + 0.55, bx + 57, yy + 0.55, LINE, 0.08, 0.75))
    o.append(T(bx + 57, 131.0, "NRV%", 1.15, SUB, anchor="end", ls=0.1, fam=SERIF))

    o.append(barcode(x0 + 10, 146.0, 30, 9.2))
    o.append(T(x0 + PANEL - 10, 147.5, "净含量 500 mL", 2.1, INK,
               anchor="end", ls=0.2, fam=SONG))
    o.append(T(x0 + PANEL - 10, 150.0, "保质期 12 个月 · 常温避光贮存", 1.20, SUB,
               anchor="end", ls=0.08, fam=SONG))
    o.append(T(x0 + PANEL - 10, 152.1, "生产商 / 产地：见瓶身喷码", 1.15, SUB,
               anchor="end", ls=0.08, fam=SONG))
    return o


def footer(cx, x0):
    o = []
    o.append(T(cx, 156.0, "柠檬 · 西柚 · 石榴 · 蔓越莓", 2.15, INK,
               anchor="middle", ls=0.45, fam=SONG))
    o.append(T(cx, 157.5, "LEMON · GRAPEFRUIT · POMEGRANATE · CRANBERRY", 1.10, SUB,
               anchor="middle", ls=0.30, fam=SERIF))
    return o


def print_marks():
    """3 mm 出血 / 安全区示意 + 中缝（提案标注层，印前由印厂移除）"""
    o = [f'<rect x="3" y="3" width="{W-6:.2f}" height="{H-6:.2f}" fill="none" '
         f'stroke="{LINE}" stroke-width="0.12" stroke-dasharray="1.4 1.2" opacity="0.75"/>']
    o.append(f'<line x1="{PANEL:.2f}" y1="0" x2="{PANEL:.2f}" y2="{H}" '
             f'stroke="{LINE}" stroke-width="0.14" stroke-dasharray="2 1.6" opacity="0.85"/>')
    return o


def text_inner():
    o = print_marks()
    for i, x0 in enumerate((0.0, PANEL)):
        cx = x0 + PANEL / 2
        o += brand_block(cx, x0, is_back=(i == 1))
        o += back_panel(cx, x0) if i == 1 else front_panel(cx, x0)
        o += footer(cx, x0)
    return "".join(o)


# ---------------------------------------------------------------- 瓶盖印刷
def build_cap():
    S, R = 1000, 452
    yy = np.linspace(0, 1, S, dtype=np.float32)[:, None]
    stops = [(0.00, (150, 26, 52)), (0.34, (203, 48, 45)),
             (0.66, (238, 138, 28)), (1.00, (247, 199, 30))]
    g = np.zeros((S, 1, 3), np.float32)
    for k in range(len(stops) - 1):
        p0, c0 = stops[k]; p1, c1 = stops[k + 1]
        m = ((yy >= p0) & (yy <= p1)).astype(np.float32)[..., None]
        t = np.clip((yy - p0) / (p1 - p0), 0, 1)[..., None]
        c0a = np.array(c0, np.float32)[None, None, :]
        c1a = np.array(c1, np.float32)[None, None, :]
        g += m * (c0a * (1 - t) + c1a * t)
    arr = np.repeat(g, S, axis=1).copy()

    Y, X = np.mgrid[0:S, 0:S].astype(np.float32)
    rr = np.sqrt((X - S / 2) ** 2 + (Y - S / 2) ** 2)
    # 顶部柔光 + 边缘压暗
    hl = 0.20 * np.exp(-(((X - 390) / 300) ** 2 + ((Y - 215) / 190) ** 2))
    arr = arr * (1 - 0.22 * np.clip(rr / R, 0, 1) ** 4)[..., None] + 255 * hl[..., None]
    arr = np.clip(arr, 0, 255)
    alpha = np.clip((R - rr) / 2.0, 0, 1)[..., None]
    canvas = np.full((S, S, 3), (243, 237, 229), np.float32)   # 米白提案底
    canvas = canvas * (1 - alpha) + arr * alpha
    im = Image.fromarray(canvas.astype(np.uint8), "RGB").convert("RGBA")

    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([S/2-R, S/2-R, S/2+R, S/2+R], outline=(110, 24, 40, 190), width=7)
    d.ellipse([S/2-R+16, S/2-R+16, S/2+R-16, S/2+R-16],
              outline=(255, 255, 255, 95), width=3)

    def ft(path, size):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            return ImageFont.load_default()

    f_brand = ft(FONT_TB, 96)
    f_cn = ft(FONT_B, 62)
    f_zero = ft(FONT_B, 70)
    white = (255, 255, 255, 255)
    d.text((S/2, 320), "REED'S", font=f_brand, fill=white, anchor="mm",
           stroke_width=1, stroke_fill=(120, 20, 30, 90))
    d.text((S/2, 430), "姜 勒 比", font=f_cn, fill=white, anchor="mm")
    d.line([(S/2-150, 492), (S/2+150, 492)], fill=(255, 255, 255, 170), width=3)
    d.text((S/2, 610), "0 糖 0 脂", font=f_zero, fill=white, anchor="mm")
    d.text((S/2, 682), "ZERO SUGAR · ZERO FAT", font=ft(FONT_R, 25),
           fill=(255, 255, 255, 220), anchor="mm")
    im.convert("RGB").save(CAP_PATH, optimize=True)
    return im


# ---------------------------------------------------------------- 满版瓶身贴合
def fit_bottle(png_path):
    fit_path = os.path.join(ROOT, "瓶身贴合_正确瓶型", "_src", "_bottle_fit.py")
    spec = importlib.util.spec_from_file_location("bottle_fit_F", fit_path)
    bf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bf)
    bf.BBOX = (486, 600, 886, 1272)     # 满版：400 × 672 px
    bf.W_MM = 204.2
    bf.H_MM = 158.0
    base = np.asarray(Image.open(bf.BASE).convert("RGB"))
    out = bf.fit_one(base, png_path, PANEL / 2.0)   # 正面联中心 51.05 mm
    dst = os.path.join(OUT, NAME + "_正确瓶身.png")
    out.save(dst, optimize=True)
    return dst


# ---------------------------------------------------------------- 主流程
def main():
    print("background ...")
    bg = build_background()
    bg_path = os.path.join(OUT, NAME + "_背景.png")
    bg.save(bg_path, optimize=True)

    inner = text_inner()
    svg_text = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" '
                f'viewBox="0 0 {W} {H}">' + inner + "</svg>")
    doc = pymupdf.open(stream=svg_text.encode("utf-8"), filetype="svg")
    pix = doc[0].get_pixmap(alpha=True)
    doc.close()
    txt = Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)
    if txt.size != bg.size:
        txt = txt.resize(bg.size, Image.LANCZOS)
    final = Image.alpha_composite(bg.convert("RGBA"), txt).convert("RGB")
    png_path = os.path.join(OUT, NAME + ".png")
    final.save(png_path, optimize=True)

    b64 = base64.b64encode(open(bg_path, "rb").read()).decode()
    svg_out = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">'
               f'<image x="0" y="0" width="{W}" height="{H}" '
               f'xlink:href="data:image/png;base64,{b64}"/>' + inner + "</svg>")
    with open(os.path.join(OUT, NAME + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg_out)

    pdf_path = os.path.join(OUT, NAME + ".pdf")
    try:
        d = pymupdf.open(stream=svg_out.encode("utf-8"), filetype="svg")
        d.save(pdf_path, deflate=True)
        d.close()
    except Exception as e:
        print("svg->pdf fallback:", e)
        d = pymupdf.open()
        page = d.new_page(width=W * 72 / 25.4, height=H * 72 / 25.4)
        page.insert_image(page.rect, filename=png_path)
        d.save(pdf_path, deflate=True)
        d.close()

    print("cap ...")
    build_cap()
    print("bottle ...")
    fit_bottle(png_path)
    print("ALL DONE ->", OUT, final.size)
    return final.size


if __name__ == "__main__":
    main()
