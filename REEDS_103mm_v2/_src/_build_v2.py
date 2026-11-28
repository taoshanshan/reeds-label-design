# -*- coding: utf-8 -*-
"""
REED'S / 姜勒比  四果混合汽水  瓶身标签 —— 全新方向 D「果汁晕染 / JUICE WASH」

与上一版的区别（全部推翻重来）：
  * 抛弃「左翼 / 主视区 / 右翼」三段式分区与竖向分割线，改成一体式编辑排版
  * 抛弃硬边几何圆片 / 垂直色带 / 精密网格，改成柔焦水彩果汁晕染 + 有果肉纹理的真实感切片
  * 抛弃冷冰白 + 黑体，改成暖白纸感 + 衬线大字号 + 中文宋体
  * 品牌超大左置并压在留白上，果汁与果片集中在下半部，形成「上面干净、下面想喝」

尺寸：204.2mm(Ø65×π) × 103mm；渲染 16 px/mm ≈ 406 dpi
输出：背景位图 / SVG(文字矢量+背景) / PNG / PDF / 瓶身效果图 / 预览页
"""
import os, math, random, base64
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import pymupdf

OUT = r"D:/加勒比姜汁饮品/标签设计稿/REEDS_103mm_v2"
os.makedirs(OUT, exist_ok=True)

W, H = 204.2, 103.0
PX = 16                                   # px / mm
PW, PH = int(round(W * PX)), int(round(H * PX))
NAME = "D_果汁晕染_JUICE_WASH"

INK   = "#16281F"      # 深松墨
SUB   = "#5C6F62"      # 灰绿
LINE  = "#C9D6C8"      # 细线
PAPER = (252, 250, 243)
LEMON = (242, 210, 75)
GRAPE = (244, 120, 92)
POME  = (206, 58, 82)
CRAN  = (142, 44, 87)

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


def rect(x, y, w, h, fill, op=1.0):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" opacity="{op:.2f}"/>'


def ring(cx, cy, r, color, sw=0.16, op=1.0):
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" '
            f'stroke="{color}" stroke-width="{sw:.2f}" opacity="{op:.2f}"/>')


# ---------------------------------------------------------------- 背景：水彩果汁晕染
def warp_field(seed):
    r = np.random.default_rng(seed)
    small = r.normal(0, 1, (48, 96)).astype(np.float32)
    im = Image.fromarray(np.clip((small + 2) * 60, 0, 255).astype(np.uint8))
    im = im.resize((PW, PH), Image.BICUBIC)
    return (np.asarray(im).astype(np.float32) - 120.0) / 60.0


def build_background():
    rng = np.random.default_rng(20261128)
    X = (np.arange(PW, dtype=np.float32) / PX)[None, :]
    Y = (np.arange(PH, dtype=np.float32) / PX)[:, None]
    arr = np.zeros((PH, PW, 3), np.float32)
    arr[:] = np.array(PAPER, np.float32)

    # 更淡、更收敛：只在下半部形成一条横向果汁带，其余大面积纸白
    blobs = [
        (66, 76, 24, 15, (249, 226, 132), 0.30, 11),
        (96, 79, 24, 16, (248, 168, 132), 0.28, 12),
        (124, 74, 24, 16, (232, 128, 142), 0.26, 13),
        (144, 80, 20, 14, (190, 104, 138), 0.24, 14),
        (108, 66, 40, 12, (252, 240, 200), 0.16, 15),
    ]
    for cx, cy, sx, sy, col, st, seed in blobs:
        w = warp_field(seed)
        g = np.exp(-0.5 * (((X - cx) / sx) ** 2 + ((Y - cy) / sy) ** 2) + 0.32 * w)
        a = np.clip(g * st, 0, 0.60).astype(np.float32)
        c = np.array(col, np.float32)[None, None, :]
        arr = arr * (1 - a[..., None]) + c * a[..., None]

    # 细纸纹
    arr += rng.standard_normal((PH, PW, 1), dtype=np.float32) * 0.7
    # 清爽遮罩：上半部品牌区、右侧法规区渐隐回纸白，保证文字可读
    top = np.clip((54.0 - Y) / 13.0, 0, 1)
    right = np.clip((X - 138.0) / 10.0, 0, 1)
    clean = np.maximum(top, right).astype(np.float32)
    paper = np.array(PAPER, np.float32)[None, None, :]
    arr = arr * (1 - clean[..., None]) + paper * clean[..., None]
    # 极淡暗角
    vx = (np.arange(PW, dtype=np.float32) / PW - 0.5)[None, :]
    vy = (np.arange(PH, dtype=np.float32) / PH - 0.5)[:, None]
    arr *= (1 - 0.020 * ((vx ** 2 + vy ** 2) / 0.5))[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


# ---------------------------------------------------------------- 前景：有果肉纹理的鲜果
def fruit_layer():
    L = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    P = lambda v: int(round(v * PX))
    # 果片下方的柔和投影，制造悬浮立体感
    S = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(S, "RGBA")
    for cx, cy, r, col in [(62, 74, 13, (238, 200, 90, 95)),
                           (94, 77, 12, (240, 140, 105, 95)),
                           (124, 73, 10, (206, 70, 92, 85)),
                           (140, 78, 7, (142, 44, 87, 80)),
                           (48, 86, 7, (238, 200, 90, 80))]:
        sd.ellipse([P(cx - r), P(cy - r + 1.6), P(cx + r), P(cy + r + 1.6)], fill=col)
    L = Image.alpha_composite(L, S.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(L, "RGBA")

    def radial(cx, cy, r, outer, inner, steps=30, alpha=238):
        for i in range(steps, 0, -1):
            t = i / steps
            rr = r * t
            col = tuple(int(outer[k] * (1 - t) + inner[k] * t) for k in range(3))
            d.ellipse([P(cx - rr), P(cy - rr), P(cx + rr), P(cy + rr)],
                      fill=col + (alpha,))

    def citrus(cx, cy, r, outer, inner, seg, rot, seed):
        radial(cx, cy, r, outer, inner)
        d.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)],
                  outline=(255, 255, 255, 115), width=max(1, P(0.36)))
        # 白色瓣膜（更细、更淡，去掉几何示意感）
        for i in range(seg):
            a = 2 * math.pi * i / seg + rot
            d.line([P(cx + math.cos(a) * r * 0.10), P(cy + math.sin(a) * r * 0.10),
                    P(cx + math.cos(a) * r * 0.93), P(cy + math.sin(a) * r * 0.93)],
                   fill=(255, 255, 255, 120), width=max(1, P(0.22)))
        # 果肉颗粒
        rr = random.Random(seed)
        for _ in range(int(r * 11)):
            a = rr.uniform(0, 2 * math.pi)
            dd = math.sqrt(rr.random()) * r * 0.88
            x, y = cx + math.cos(a) * dd, cy + math.sin(a) * dd
            s = rr.uniform(0.10, 0.40)
            d.ellipse([P(x - s), P(y - s), P(x + s), P(y + s)],
                      fill=(255, 255, 255, rr.randint(45, 115)))
        d.ellipse([P(cx - r * 0.09), P(cy - r * 0.09), P(cx + r * 0.09), P(cy + r * 0.09)],
                  fill=(255, 255, 255, 225))
        # 左上水光
        d.ellipse([P(cx - r * 0.66), P(cy - r * 0.74), P(cx - r * 0.30), P(cy - r * 0.54)],
                  fill=(255, 255, 255, 70))

    def pomegranate(cx, cy, r):
        rr = random.Random(77)
        for _ in range(38):
            a = rr.uniform(0, 2 * math.pi)
            dd = math.sqrt(rr.random()) * r
            x, y = cx + math.cos(a) * dd, cy + math.sin(a) * dd
            s = rr.uniform(0.55, 1.35)
            d.ellipse([P(x - s), P(y - s * 1.18), P(x + s), P(y + s * 1.18)],
                      fill=(206, 58, 82, rr.randint(155, 238)))
            d.ellipse([P(x - s * 0.52), P(y - s * 0.82), P(x - s * 0.08), P(y - s * 0.42)],
                      fill=(255, 255, 255, 95))

    def cranberry(cx, cy, r):
        d.line([P(cx - r * 1.05), P(cy - r * 0.95), P(cx + r * 0.85), P(cy - r * 0.55)],
               fill=(74, 96, 62, 170), width=max(1, P(0.22)))
        for dx, dy, s in [(-0.68, 0.18, 0.60), (0.58, 0.34, 0.52), (0.02, -0.62, 0.55)]:
            x, y, rr = cx + dx * r, cy + dy * r, r * s
            d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)],
                      fill=(142, 44, 87, 222))
            d.ellipse([P(x - rr * 0.55), P(y - rr * 0.72), P(x - rr * 0.05), P(y - rr * 0.28)],
                      fill=(255, 255, 255, 80))

    # 四果错落排布（集中在下半部，给品牌留出大面积纸白）
    citrus(62, 74, 12.0, (240, 204, 78), (252, 238, 172), 10, 0.18, 21)     # 柠檬
    citrus(94, 77, 11.5, (242, 126, 96), (252, 202, 172), 11, -0.12, 22)    # 西柚
    pomegranate(124, 73, 9.5)                                               # 石榴籽
    cranberry(140, 78, 6.5)                                                 # 蔓越莓
    citrus(48, 86, 6.5, (240, 205, 78), (252, 238, 168), 9, 0.4, 23)        # 半露小柠檬

    # 上升气泡 + 水珠 + 少量果汁飞溅（克制，保持清爽）
    rr = random.Random(99)
    for _ in range(34):
        x, y = rr.uniform(46, 150), rr.uniform(52, 92)
        rad = rr.uniform(0.25, 1.0)
        col = rr.choice([(255, 255, 255, 165), (255, 255, 255, 105),
                         LEMON + (85,), GRAPE + (75,), CRAN + (65,)])
        d.ellipse([P(x - rad), P(y - rad), P(x + rad), P(y + rad)],
                  outline=col, width=max(1, P(0.10)))
    for _ in range(14):
        x, y = rr.uniform(48, 148), rr.uniform(54, 92)
        s = rr.uniform(0.20, 0.58)
        d.ellipse([P(x - s), P(y - s), P(x + s), P(y + s)],
                  fill=(255, 255, 255, rr.randint(95, 175)))
        d.ellipse([P(x - s * 0.45), P(y - s * 0.55), P(x - s * 0.05), P(y - s * 0.2)],
                  fill=(255, 255, 255, 200))
    for _ in range(12):
        x, y = rr.uniform(48, 148), rr.uniform(54, 92)
        s = rr.uniform(0.10, 0.38)
        col = rr.choice([LEMON, GRAPE, POME, CRAN])
        d.ellipse([P(x - s), P(y - s), P(x + s), P(y + s)],
                  fill=col + (rr.randint(50, 110),))

    return L.filter(ImageFilter.GaussianBlur(0.55))


# ---------------------------------------------------------------- 文字层（全新版式）
def barcode(x, y, w, h, seed=5):
    rnd = random.Random(seed)
    o = [rect(x, y, w, h, "#FFFFFF", 0.92)]
    cx = x + 0.8
    while cx < x + w - 1.2:
        bw = rnd.choice([0.22, 0.34, 0.45, 0.62, 0.80])
        o.append(rect(cx, y + 0.6, bw, h - 2.6, INK))
        cx += bw + rnd.choice([0.24, 0.36, 0.50])
    o.append(T(x + w / 2, y + h - 0.35, "6 971234 567890", 1.35, INK,
               anchor="middle", ls=0.5, fam=SERIF))
    return "".join(o)


def text_inner():
    o = []
    # 顶部：一条细线 + 左右小字，不再有竖向分区
    o.append(line(8, 9.0, 196.2, 9.0, LINE, 0.14))
    o.append(T(8, 7.3, "REED'S  ·  EST. 1987", 1.9, INK, ls=0.55, fam=SERIF))
    o.append(T(196.2, 7.3, "FOUR FRUIT SPARKLING SODA", 1.9, SUB,
               anchor="end", ls=0.5, fam=SERIF))

    # 左翼：编辑式小注脚，保持大面积留白
    o.append(T(11, 21.0, "N° 04", 2.4, SUB, ls=0.5, fam=SERIF))
    o.append(line(11, 23.4, 26, 23.4, LINE, 0.12))
    o.append(T(11, 27.8, "鲜 果 · 气 泡", 1.9, SUB, ls=0.35, fam=SONG))
    o.append(T(11, 31.0, "FRESH · SPARKLING", 1.45, SUB, ls=0.35, fam=SERIF))

    # 主品牌：居中，确保贴瓶后货架正面能看到完整字标
    o.append(T(90, 38.5, "REED'S", 22.0, INK, anchor="middle", ls=1.05, fam=SERIF))
    o.append(T(90, 48.0, "姜  勒  比", 5.0, INK, anchor="middle", ls=1.0, fam=SONG))
    o.append(line(62, 51.4, 118, 51.4, INK, 0.16, 0.55))
    o.append(T(90, 56.4, "四果混合果汁汽水", 2.7, INK, anchor="middle", ls=0.5, fam=SONG))
    o.append(T(90, 60.0, "FOUR FRUIT SPARKLING SODA", 1.7, SUB,
               anchor="middle", ls=0.55, fam=SERIF))

    # 右上：0 糖 0 脂 圆形徽章（细线，不做重色块）
    cx, cy, r = 170.0, 30.0, 11.5
    o.append(ring(cx, cy, r, INK, 0.20, 0.80))
    o.append(ring(cx, cy, r - 1.0, LINE, 0.10, 0.95))
    o.append(T(cx, 24.6, "ZERO", 1.30, SUB, anchor="middle", ls=0.55, fam=SERIF))
    o.append(T(cx, 32.6, "0 / 0", 8.0, INK, anchor="middle", ls=0.20, fam=SERIF))
    o.append(T(cx, 37.8, "SUGAR · FAT", 1.25, SUB, anchor="middle", ls=0.30, fam=SERIF))
    o.append(T(cx, 47.2, "0 糖 · 0 脂", 2.6, INK, anchor="middle", ls=0.4, fam=SONG))
    o.append(T(cx, 50.5, "ZERO SUGAR · ZERO FAT", 1.45, SUB,
               anchor="middle", ls=0.45, fam=SERIF))

    # 右下：法规信息「浮」在留白上，无框、无竖线
    x = 150.0
    o.append(T(x, 58.5, "配料  INGREDIENTS", 1.8, INK, ls=0.15, w=700))
    ing = ["水、浓缩柠檬汁、浓缩西柚汁、", "石榴汁、蔓越莓汁、食品添加剂",
           "（二氧化碳、柠檬酸、甜菊糖苷）、", "食用香精。果汁含量 ≥ 10%"]
    for i, s in enumerate(ing):
        o.append(T(x, 62.0 + i * 2.5, s, 1.55, SUB, ls=0.02))
    o.append(line(x, 72.6, 196.2, 72.6, LINE, 0.12))
    o.append(T(x, 76.0, "营养成分表  NUTRITION", 1.8, INK, ls=0.15, w=700))
    o.append(T(x, 78.6, "每 100 mL  /  per 100 mL", 1.40, SUB, ls=0.10))
    rows = [("能量 Energy", "0 kJ", "0%"), ("蛋白质 Protein", "0 g", "0%"),
            ("脂肪 Fat", "0 g", "0%"), ("碳水化合物 Carb.", "0 g", "0%"),
            ("— 糖 Sugars", "0 g", "—"), ("钠 Sodium", "0 mg", "0%")]
    for i, (a, b, c) in enumerate(rows):
        yy = 81.2 + i * 2.0
        o.append(T(x, yy, a, 1.45, SUB, ls=0.02))
        o.append(T(x + 36, yy, b, 1.45, INK, anchor="end", ls=0.02, fam=SERIF))
        o.append(T(x + 46, yy, c, 1.45, INK, anchor="end", ls=0.02, fam=SERIF))

    # 左下：条码（不再挤在右侧信息栏）
    o.append(barcode(8, 84.0, 34, 10.2))

    # 底部：四果名 + 净含量
    o.append(line(8, 95.8, 196.2, 95.8, LINE, 0.14))
    o.append(T(8, 99.2, "柠檬 · 西柚 · 石榴 · 蔓越莓", 2.1, INK, ls=0.35, fam=SONG))
    o.append(T(8, 101.6, "LEMON · GRAPEFRUIT · POMEGRANATE · CRANBERRY", 1.45,
               SUB, ls=0.35, fam=SERIF))
    o.append(T(196.2, 99.4, "净含量 500 mL", 2.0, INK, anchor="end", ls=0.20))
    o.append(T(196.2, 101.6, "0 糖 0 脂  ·  ZERO / ZERO", 1.35, SUB,
               anchor="end", ls=0.30, fam=SERIF))
    return "".join(o)


# ---------------------------------------------------------------- 输出
def main():
    print("building background ...")
    bg = build_background()
    print("painting fruit ...")
    art = fruit_layer()
    bg = Image.alpha_composite(bg, art)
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

    # 自包含 SVG：背景位图内嵌，文字保持矢量（单文件交付，不丢图）
    b64 = base64.b64encode(open(bg_path, "rb").read()).decode()
    svg_out = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">'
               f'<image x="0" y="0" width="{W}" height="{H}" '
               f'xlink:href="data:image/png;base64,{b64}"/>' + inner + "</svg>")
    with open(os.path.join(OUT, NAME + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg_out)

    # 印刷 PDF：由 SVG 直转，文字矢量 + 406 dpi 位图背景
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

    # 瓶身效果图：复用上一版的圆柱投影渲染器
    bottle_src_path = r"D:/加勒比姜汁饮品/标签设计稿/REEDS_103mm/_src/_bottle.py"
    src = open(bottle_src_path, encoding="utf-8").read()
    src = src.replace('OUT = r"D:/加勒比姜汁饮品/标签设计稿/REEDS_103mm"',
                      f'OUT = r"{OUT}"')
    cut = src.find("for code, cn, en in")
    ns = {}
    exec(compile(src[:cut], "_bottle_v2", "exec"), ns)
    ns["render"](png_path, os.path.join(OUT, NAME + "_瓶身效果图.png"))

    print("ALL DONE ->", OUT, final.size)


if __name__ == "__main__":
    main()
