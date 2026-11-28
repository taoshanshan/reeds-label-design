# -*- coding: utf-8 -*-
"""
REED'S / 姜勒比  四果混合汽水  瓶身标签 —— 全新方向 E「零度符号 / ZERO MARK」

展开尺寸：204 × 103 mm（用户指定，取整；Ø65×π = 204.2 的精确值差 0.2mm）
渲染 16 px/mm ≈ 406 dpi

与前四版的区别（全部推翻）：
  A 半透明几何果片叠印 / B 硬边垂直色带 / C 巨大实心柑橘切片 / D 水彩晕染+鲜切果片
  E 改用「概念符号 + 极致留白」：
    * 唯一主视觉 = 一个由四段果色细弧组成的开口圆环，环内一个极淡的巨大 "0"
    * 果味只以极细线、极淡雾、四枚小果点出现，没有任何写实果片或色块
    * 编辑式排版：顶部细线、环外左右引线、超细字重大字距衬线字标、中文宋体
    * 关键修正：0 糖 0 脂、四果名、净含量全部居中于正面可见弧段，
      贴到瓶身后货架正面就能看到（上一版它们落在背面）
输出：背景位图 / 自包含 SVG / PNG / 矢量文字 PDF / 正确瓶身贴合图 / E-D 对比图
"""
import os, math, random, base64, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pymupdf

ROOT = r"D:/加勒比姜汁饮品/标签设计稿"
OUT = os.path.join(ROOT, "REEDS_204x103_E")
os.makedirs(OUT, exist_ok=True)

W, H = 204.0, 103.0
PX = 16
PW, PH = int(round(W * PX)), int(round(H * PX))
NAME = "E_零度符号_ZERO_MARK"

PAPER = (249, 250, 247)
INK   = "#16221E"
SUB   = "#6E7A72"
LINE  = "#CDD4CC"
LEMON = "#DFAC2E"
GRAPE = "#F07C58"
POME  = "#CA3854"
CRAN  = "#8A2A5C"
FOG   = [(238, 196, 78), (246, 138, 104), (218, 78, 108), (158, 60, 118)]

SERIF = "'Times New Roman',Georgia,serif"
SANS  = "'Microsoft YaHei','Noto Sans SC',sans-serif"
SONG  = "'SimSun','STSong','Songti SC',serif"


# ---------------------------------------------------------------- SVG 基元
def T(x, y, s, size=2.2, fill=INK, anchor="start", ls=0.3,
      fam=SANS, w=400, op=1.0):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size:.2f}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls:.2f}" font-family="{fam}" '
            f'font-weight="{w}" opacity="{op:.2f}">{s}</text>')


def line(x1, y1, x2, y2, color=LINE, sw=0.14, op=1.0):
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{sw:.2f}" opacity="{op:.2f}"/>')


def ring(cx, cy, r, color, sw=0.16, op=1.0):
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" '
            f'stroke="{color}" stroke-width="{sw:.2f}" opacity="{op:.2f}"/>')


def dot(cx, cy, r, color, op=1.0):
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" '
            f'fill="{color}" opacity="{op:.2f}"/>')


def arc(cx, cy, r, a0, a1, color, sw=0.7, op=1.0):
    """SVG 圆弧，角度为屏幕坐标度数（0°=右，90°=下，顺时针）"""
    x0 = cx + r * math.cos(math.radians(a0))
    y0 = cy + r * math.sin(math.radians(a0))
    x1 = cx + r * math.cos(math.radians(a1))
    y1 = cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) > 180 else 0
    return (f'<path d="M {x0:.2f} {y0:.2f} A {r:.2f} {r:.2f} 0 {large} 1 '
            f'{x1:.2f} {y1:.2f}" fill="none" stroke="{color}" '
            f'stroke-width="{sw:.2f}" stroke-linecap="butt" opacity="{op:.2f}"/>')


def barcode(x, y, w, h, seed=7):
    rnd = random.Random(seed)
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FFFFFF" opacity="0.92"/>']
    cx = x + 0.8
    while cx < x + w - 1.2:
        bw = rnd.choice([0.22, 0.34, 0.45, 0.62, 0.80])
        o.append(f'<rect x="{cx:.2f}" y="{y+0.6:.2f}" width="{bw:.2f}" '
                 f'height="{h-2.6:.2f}" fill="{INK}"/>')
        cx += bw + rnd.choice([0.24, 0.36, 0.50])
    o.append(T(x + w / 2, y + h - 0.35, "6 971234 567890", 1.30, INK,
               anchor="middle", ls=0.5, fam=SERIF))
    return "".join(o)


# ---------------------------------------------------------------- 背景：近乎纯白 + 极淡果雾
def build_background():
    rng = np.random.default_rng(20261128)
    X = (np.arange(PW, dtype=np.float32) / PX)[None, :]
    Y = (np.arange(PH, dtype=np.float32) / PX)[:, None]
    arr = np.zeros((PH, PW, 3), np.float32)
    arr[:] = np.array(PAPER, np.float32)

    # 下半部四团极淡果色雾（不是水彩、没有笔触），只在 y≈62..96 轻轻透出
    blobs = [
        (58, 76, 24, 17, FOG[0], 0.205),
        (80, 78, 24, 17, FOG[1], 0.195),
        (102, 76, 24, 17, FOG[2], 0.185),
        (124, 78, 23, 17, FOG[3], 0.165),
        (91, 66, 38, 14, (250, 244, 222), 0.10),
    ]
    for cx, cy, sx, sy, col, st in blobs:
        g = np.exp(-0.5 * (((X - cx) / sx) ** 2 + ((Y - cy) / sy) ** 2))
        a = (g * st).astype(np.float32)
        c = np.array(col, np.float32)[None, None, :]
        arr = arr * (1 - a[..., None]) + c * a[..., None]

    # 极细纸纹
    arr += rng.standard_normal((PH, PW, 1), dtype=np.float32) * 0.45
    # 上半部与右翼法规区彻底回纸白
    top = np.clip((48.0 - Y) / 12.0, 0, 1)
    right = np.clip((X - 140.0) / 10.0, 0, 1)
    clean = np.maximum(top, right).astype(np.float32)
    paper = np.array(PAPER, np.float32)[None, None, :]
    arr = arr * (1 - clean[..., None]) + paper * clean[..., None]
    # 顶部极淡天光
    arr += (np.clip((30.0 - Y) / 30.0, 0, 1) * 2.2)[..., None].astype(np.float32)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


# ---------------------------------------------------------------- 文字与符号层
def text_inner():
    o = []
    CX, CY, R = 90.0, 60.0, 20.0

    # 顶部编辑线
    o.append(line(8, 9.0, 196, 9.0, LINE, 0.14))
    o.append(T(8, 7.3, "REED'S  ·  EST. 1987", 1.85, INK, ls=0.6, fam=SERIF))
    o.append(T(196, 7.3, "FOUR FRUIT SPARKLING SODA", 1.85, SUB,
               anchor="end", ls=0.55, fam=SERIF))

    # 左翼小注脚（背面/侧面，保持克制）
    o.append(T(11, 21.0, "N° 05", 2.4, SUB, ls=0.5, fam=SERIF))
    o.append(line(11, 23.4, 26, 23.4, LINE, 0.14))
    o.append(T(11, 27.8, "鲜 果 · 气 泡", 1.9, SUB, ls=0.35, fam=SONG))
    o.append(T(11, 31.0, "FRESH · SPARKLING", 1.40, SUB, ls=0.35, fam=SERIF))

    # 主品牌：细字重 + 宽字距 + 超大衬线，居中于正面可见弧段
    o.append(T(CX, 29.5, "REED'S", 19.5, INK, anchor="middle", ls=2.2, fam=SERIF, w=400))
    o.append(T(CX, 36.5, "姜  勒  比", 4.2, INK, anchor="middle", ls=1.8, fam=SONG))
    o.append(line(70, 39.4, 110, 39.4, INK, 0.16, 0.55))

    # 环外只留两段极短刻度线，不横切标签、也不穿过符号
    o.append(line(48, CY, 58, CY, LINE, 0.16, 0.70))
    o.append(line(122, CY, 132, CY, LINE, 0.16, 0.70))

    # 主符号：四段果色细弧组成的开口圆环
    cols = [LEMON, GRAPE, POME, CRAN]
    for i, c in enumerate(cols):
        a0 = -90 + i * 90 + 0.8
        a1 = -90 + (i + 1) * 90 - 0.8
        o.append(arc(CX, CY, R, a0, a1, c, sw=0.92))

    # 环内：极淡的巨大 "0"（概念层）+ 四枚果点 + 上升气泡 + 冷凝水珠
    o.append(T(CX, 74.0, "0", 42.0, INK, anchor="middle", ls=0, fam=SERIF, op=0.10))
    for i, c in enumerate(cols):
        o.append(dot(79.5 + i * 7.0, 77.6, 1.25, c, 0.94))
    for bx, by, br in [(104.0, 57.0, 1.55), (106.5, 51.5, 1.05), (108.2, 47.0, 0.72)]:
        o.append(ring(bx, by, br, INK, 0.18, 0.42))
    rr = random.Random(2026)
    for _ in range(10):
        dx = rr.choice([-1, 1])
        x = CX + dx * rr.uniform(30, 62)
        y = rr.uniform(46, 82)
        r = rr.uniform(0.45, 1.10)
        o.append(ring(x, y, r, INK, 0.12, 0.20))

    # 正面卖点：0 糖 0 脂（全部落在可见弧段内）
    o.append(line(66, 84.0, 114, 84.0, INK, 0.14, 0.50))
    o.append(T(CX, 89.2, "0 糖  ·  0 脂", 3.85, INK, anchor="middle", ls=1.3, fam=SONG))
    o.append(T(CX, 92.4, "ZERO SUGAR  ·  ZERO FAT", 1.60, SUB,
               anchor="middle", ls=0.60, fam=SERIF))

    # 四果名（正面居中，不再藏在背面）
    o.append(T(CX, 96.4, "柠檬 · 西柚 · 石榴 · 蔓越莓", 2.45, INK,
               anchor="middle", ls=0.40, fam=SONG))
    o.append(T(CX, 99.1, "LEMON · GRAPEFRUIT · POMEGRANATE · CRANBERRY", 1.40, SUB,
               anchor="middle", ls=0.30, fam=SERIF))
    o.append(line(8, 100.9, 196, 100.9, LINE, 0.14))
    o.append(T(8, 102.6, "净含量 500 mL", 1.75, INK, ls=0.20))
    o.append(T(196, 102.6, "REED'S  ·  0 / 0", 1.40, SUB, anchor="end", ls=0.30, fam=SERIF))

    # 右翼：法规信息（背面，浮在纸白上，无框无竖线）
    x = 150.0
    o.append(T(x, 66.0, "配料  INGREDIENTS", 1.75, INK, ls=0.15, w=700))
    ing = ["水、浓缩柠檬汁、浓缩西柚汁、", "石榴汁、蔓越莓汁、食品添加剂",
           "（二氧化碳、柠檬酸、甜菊糖苷）、", "食用香精。果汁含量 ≥ 10%"]
    for i, s in enumerate(ing):
        o.append(T(x, 69.4 + i * 2.45, s, 1.50, SUB, ls=0.02))
    o.append(line(x, 79.6, 196, 79.6, LINE, 0.14))
    o.append(T(x, 82.8, "营养成分表  NUTRITION", 1.75, INK, ls=0.15, w=700))
    o.append(T(x, 85.4, "每 100 mL  /  per 100 mL", 1.35, SUB, ls=0.10))
    rows = [("能量 Energy", "0 kJ", "0%"), ("蛋白质 Protein", "0 g", "0%"),
            ("脂肪 Fat", "0 g", "0%"), ("碳水化合物 Carb.", "0 g", "0%"),
            ("— 糖 Sugars", "0 g", "—"), ("钠 Sodium", "0 mg", "0%")]
    for i, (a, b, c) in enumerate(rows):
        yy = 88.0 + i * 1.95
        o.append(T(x, yy, a, 1.40, SUB, ls=0.02))
        o.append(T(x + 36, yy, b, 1.40, INK, anchor="end", ls=0.02, fam=SERIF))
        o.append(T(x + 46, yy, c, 1.40, INK, anchor="end", ls=0.02, fam=SERIF))

    # 左下：条码（背面，缩小以降低存在感）
    o.append(barcode(8, 86.5, 30, 9.2))
    return "".join(o)


# ---------------------------------------------------------------- 输出
def build_compare(e_bottle, d_bottle, dst):
    TH = 780
    ims = []
    for p in [e_bottle, d_bottle]:
        im = Image.open(p).convert("RGB")
        ims.append(im.resize((int(im.width * TH / im.height), TH), Image.LANCZOS))
    pad, top, bottom = 30, 100, 76
    cw = sum(i.width for i in ims) + pad * 3
    canvas = Image.new("RGB", (cw, TH + top + bottom), (245, 242, 236))
    dr = ImageDraw.Draw(canvas)
    try:
        f1 = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 30)
        f2 = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 17)
        f3 = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 19)
    except Exception:
        f1 = f2 = f3 = ImageFont.load_default()
    dr.text((pad, 26), "REED'S 姜勒比  ·  E 零度符号  vs  D 果汁晕染", font=f1, fill=(32, 42, 37))
    dr.text((pad, 66), "同一正确瓶型 · 同一贴合参数 · 204 × 103 mm 展开稿", font=f2, fill=(110, 116, 108))
    cx = pad
    for i, cap in enumerate(["E  零度符号 ZERO MARK（本轮新稿）", "D  果汁晕染 JUICE WASH（上一版）"]):
        canvas.paste(ims[i], (cx, top))
        dr.text((cx + 6, top + TH + 18), cap, font=f3, fill=(38, 48, 42))
        cx += ims[i].width + pad
    canvas.save(dst, optimize=True)


def main():
    print("background ...")
    bg = build_background()
    bg_path = os.path.join(OUT, NAME + "_背景.png")
    bg.convert("RGB").save(bg_path)

    inner = text_inner()
    svg_text = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" '
                f'viewBox="0 0 {W} {H}">' + inner + "</svg>")
    doc = pymupdf.open(stream=svg_text.encode("utf-8"), filetype="svg")
    pix = doc[0].get_pixmap(alpha=True)
    doc.close()
    txt = Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)
    if txt.size != bg.size:
        txt = txt.resize(bg.size, Image.LANCZOS)
    final = Image.alpha_composite(bg, txt).convert("RGB")
    png_path = os.path.join(OUT, NAME + ".png")
    final.save(png_path)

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
        d.save(pdf_path)
        d.close()
    except Exception:
        d = pymupdf.open()
        page = d.new_page(width=W * 72 / 25.4, height=H * 72 / 25.4)
        page.insert_image(page.rect, filename=png_path)
        d.save(pdf_path)
        d.close()

    # 贴到用户确认的「正确瓶型」——复用已验证的圆柱投影合成器
    fit_path = os.path.join(ROOT, "瓶身贴合_正确瓶型", "_src", "_bottle_fit.py")
    spec = importlib.util.spec_from_file_location("bottle_fit", fit_path)
    bf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bf)
    bf.W_MM = W                       # 本版按 204.0 mm 取整
    base = np.asarray(Image.open(bf.BASE).convert("RGB"))
    bottle = bf.fit_one(base, png_path, 90.0)
    e_bottle = os.path.join(OUT, NAME + "_正确瓶身.png")
    bottle.save(e_bottle, optimize=True)

    d_bottle = os.path.join(ROOT, "瓶身贴合_正确瓶型",
                            "D_果汁晕染_JUICE_WASH_正确瓶身.png")
    if os.path.exists(d_bottle):
        build_compare(e_bottle, d_bottle, os.path.join(OUT, "E_vs_D_瓶身对比.png"))

    print("ALL DONE ->", OUT, final.size)


if __name__ == "__main__":
    main()
