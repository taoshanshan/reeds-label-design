# -*- coding: utf-8 -*-
"""
REED'S / 姜勒比  四果混合汽水  瓶身环绕标签设计
标签净尺寸: 204.2mm (周长, 按瓶身 Ø65) x 103mm (高)
输出: 3 个设计方向的 SVG(印刷矢量) / PNG(预览) / PDF(印刷) + HTML 预览页
"""
import os, math, random
import pymupdf

random.seed(20261128)

OUT = r"D:/加勒比姜汁饮品/标签设计稿/REEDS_103mm"
os.makedirs(OUT, exist_ok=True)

# ---------- 规格 ----------
W, H = 204.2, 103.0          # mm
BLEED = 3.0                  # 建议出血
CIRC = 65.0 * math.pi        # 204.2035... mm

# ---------- 色板 ----------
INK    = "#16281F"   # 深松墨 (主字)
SUB    = "#5C6F62"   # 次级灰绿
PAPER  = "#F6F8F4"   # 冰白 (主底)
LINE   = "#C9D6C8"   # 细线
LEMON  = "#F2D24B"   # 柠檬
GRAPE  = "#F4785C"   # 西柚
POME   = "#CE3A52"   # 石榴
CRAN   = "#8E2C57"   # 蔓越莓
FRUITS = [("柠檬", "LEMON", LEMON), ("西柚", "GRAPEFRUIT", GRAPE),
          ("石榴", "POMEGRANATE", POME), ("蔓越莓", "CRANBERRY", CRAN)]

SERIF = "'Times New Roman',Georgia,serif"
SANS  = "'Noto Sans SC','Microsoft YaHei','DengXian',sans-serif"


def T(x, y, s, size=2.2, fill=INK, anchor="start", ls=0.3,
      fam=SANS, w=400, op=1.0, extra=""):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size:.2f}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls:.2f}" font-family="{fam}" '
            f'font-weight="{w}" opacity="{op:.2f}" {extra}>{s}</text>')


def line(x1, y1, x2, y2, color=LINE, sw=0.14, op=1.0, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{sw:.2f}" opacity="{op:.2f}"{d}/>')


def rect(x, y, w, h, fill, op=1.0):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" opacity="{op:.2f}"/>'


def ellipse(cx, cy, r, fill, op=1.0, stroke=None, sw=0.16):
    s = f' stroke="{stroke}" stroke-width="{sw:.2f}"' if stroke else ""
    return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" opacity="{op:.2f}"{s}/>'


def halo_ring(cx, cy, r, color, sw=0.16, op=0.5):
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" '
            f'stroke="{color}" stroke-width="{sw:.2f}" opacity="{op:.2f}"/>')


# ---------- 四种果实的几何纹理 ----------
def disc_lemon(cx, cy, r, color, op):
    """柠檬: 放射瓣 + 同心线"""
    o = [ellipse(cx, cy, r, color, op)]
    for k in (0.62, 0.88):
        o.append(halo_ring(cx, cy, r * k, PAPER, 0.18, 0.6))
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.15
        o.append(line(cx + math.cos(a) * r * 0.14, cy + math.sin(a) * r * 0.14,
                      cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86,
                      PAPER, 0.20, 0.72))
    o.append(ellipse(cx, cy, r * 0.10, PAPER, 0.75))
    return "".join(o)


def disc_grapefruit(cx, cy, r, color, op):
    """西柚: 同心弧 + 半透明内圈"""
    o = [ellipse(cx, cy, r, color, op)]
    for k in (0.40, 0.58, 0.76, 0.92):
        o.append(halo_ring(cx, cy, r * k, PAPER, 0.18, 0.55))
    for i in range(12):
        a = 2 * math.pi * i / 12
        o.append(line(cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42,
                      cx + math.cos(a) * r * 0.90, cy + math.sin(a) * r * 0.90,
                      PAPER, 0.14, 0.5))
    return "".join(o)


def disc_pomegranate(cx, cy, r, color, op):
    """石榴: 籽的点阵"""
    o = [ellipse(cx, cy, r, color, op)]
    rnd = random.Random(11)
    for i in range(46):
        a = rnd.uniform(0, 2 * math.pi)
        d = math.sqrt(rnd.random()) * r * 0.86
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        o.append(ellipse(x, y, rnd.uniform(0.35, 0.95), PAPER, 0.62))
    o.append(halo_ring(cx, cy, r * 0.94, PAPER, 0.18, 0.5))
    return "".join(o)


def disc_cranberry(cx, cy, r, color, op):
    """蔓越莓: 三枚浆果 + 细枝"""
    o = [ellipse(cx, cy, r, color, op)]
    for dx, dy, rr in [(-0.42, 0.18, 0.34), (0.36, 0.30, 0.28), (0.06, -0.42, 0.30)]:
        o.append(ellipse(cx + dx * r, cy + dy * r, rr * r, PAPER, 0.28))
        o.append(halo_ring(cx + dx * r, cy + dy * r, rr * r, PAPER, 0.16, 0.65))
    o.append(line(cx - r * 0.5, cy - r * 0.75, cx + r * 0.55, cy - r * 0.62, PAPER, 0.18, 0.6))
    return "".join(o)


DISC = [disc_lemon, disc_grapefruit, disc_pomegranate, disc_cranberry]


def bubbles(cx, cy, rx, ry, n, colors, seed, op=0.5):
    rnd = random.Random(seed)
    o = []
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = math.sqrt(rnd.random())
        x = cx + math.cos(a) * rx * d
        y = cy + math.sin(a) * ry * d
        r = rnd.uniform(0.30, 1.35)
        c = rnd.choice(colors)
        o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="none" '
                 f'stroke="{c}" stroke-width="0.16" opacity="{op:.2f}"/>')
    return "".join(o)


def base(color=PAPER, grid=False):
    o = [rect(0, 0, W, H, color)]
    if grid:
        for x in range(0, 205, 10):
            o.append(line(x, 0, x, H, INK, 0.07, 0.045))
        for y in range(0, 104, 10):
            o.append(line(0, y, W, y, INK, 0.07, 0.045))
    return "".join(o)


# ---------- 共用: 上下收边细线 ----------
def frame_lines(color=LINE):
    return line(5, 5.6, W - 5, 5.6, color, 0.20) + line(5, H - 5.6, W - 5, H - 5.6, color, 0.20)


def parting_lines():
    return (line(32.5, 5.6, 32.5, H - 5.6, LINE, 0.14, 0.9) +
            line(147.5, 5.6, 147.5, H - 5.6, LINE, 0.14, 0.9))


# ---------- 左翼 ----------
def left_wing(accent=LEMON):
    o = [
        T(9, 14, "REED'S", 2.5, INK, ls=0.55, fam=SERIF, w=700),
        T(9, 18.6, "姜 勒 比", 2.1, SUB, ls=0.2),
        line(9, 21.5, 29, 21.5, LINE, 0.14),
        T(9, 66, "04", 25, INK, ls=-1.0, fam=SERIF, w=400, op=0.10),
        T(9, 33, "四 种 果 实", 1.9, SUB, ls=0.35),
        T(9, 36.4, "FOUR FRUITS", 1.55, SUB, ls=0.30, fam=SERIF),
        T(9, 41.5, "一 次 气 泡", 1.9, SUB, ls=0.35),
        T(9, 44.9, "ONE SPARKLE", 1.55, SUB, ls=0.30, fam=SERIF),
        T(9, 87, "0 糖 · 0 脂", 2.3, INK, ls=0.15),
        T(9, 90.5, "ZERO / ZERO", 1.5, SUB, ls=0.35, fam=SERIF),
        T(9, 95.5, "NET 500 mL", 1.9, INK, ls=0.25, fam=SERIF),
    ]
    return "".join(o)


# ---------- 右翼: 法规信息区 ----------
def barcode(x, y, w, h, seed=5):
    rnd = random.Random(seed)
    o = [rect(x, y, w, h, "#FFFFFF", 1.0)]
    cx = x + 0.8
    while cx < x + w - 1.2:
        bw = rnd.choice([0.22, 0.34, 0.45, 0.62, 0.80])
        o.append(rect(cx, y + 0.6, bw, h - 2.6, INK))
        cx += bw + rnd.choice([0.24, 0.36, 0.50])
    o.append(T(x + w / 2, y + h - 0.35, "6 971234 567890", 1.5, INK,
               anchor="middle", ls=0.55, fam=SERIF))
    return "".join(o)


def info_panel():
    x = 151.0
    o = [
        T(x, 11, "四果混合果汁汽水", 2.6, INK, ls=0.10, w=700),
        T(x, 15.0, "FOUR FRUIT SPARKLING SODA", 1.55, SUB, ls=0.22, fam=SERIF),
        line(x, 18.6, x + 46, 18.6, LINE, 0.14),
        T(x, 22.6, "配料  INGREDIENTS", 1.85, INK, ls=0.10, w=700),
    ]
    ingredients = [
        "水、浓缩柠檬汁、浓缩西柚汁、",
        "石榴汁、蔓越莓汁、食品添加剂",
        "（二氧化碳、柠檬酸、甜菊糖苷）、",
        "食用香精。果汁含量 ≥ 10%",
    ]
    for i, s in enumerate(ingredients):
        o.append(T(x, 26.3 + i * 3.05, s, 1.65, SUB, ls=0.02))
    o.append(line(x, 39.4, x + 46, 39.4, LINE, 0.14))
    o.append(T(x, 43.2, "营养成分表  NUTRITION", 1.85, INK, ls=0.10, w=700))
    o.append(T(x, 46.6, "每 100 mL  /  per 100 mL", 1.45, SUB, ls=0.10))
    rows = [
        ("能量 Energy", "0 kJ", "0%"),
        ("蛋白质 Protein", "0 g", "0%"),
        ("脂肪 Fat", "0 g", "0%"),
        ("碳水化合物 Carb.", "0 g", "0%"),
        ("— 糖 Sugars", "0 g", "—"),
        ("钠 Sodium", "0 mg", "0%"),
    ]
    for i, (a, b, c) in enumerate(rows):
        yy = 50.0 + i * 2.95
        o.append(T(x, yy, a, 1.55, SUB, ls=0.02))
        o.append(T(x + 34, yy, b, 1.55, INK, anchor="end", ls=0.02, fam=SERIF))
        o.append(T(x + 46, yy, c, 1.55, INK, anchor="end", ls=0.02, fam=SERIF))
    o.append(line(x, 68.4, x + 46, 68.4, LINE, 0.14))
    o.append(T(x, 72.6, "0 糖 · 0 脂", 2.5, INK, ls=0.10, w=700))
    o.append(T(x, 76.0, "ZERO SUGAR  ·  ZERO FAT", 1.5, SUB, ls=0.22, fam=SERIF))
    o.append(T(x, 79.0, "净含量  500 mL", 1.85, INK, ls=0.10))
    o.append(barcode(x, 82.2, 40, 12.6))
    return "".join(o)


def fruit_legend(cx, y, with_dot=True):
    """四果名 + 色点，居中排布"""
    total = 0.0
    o = []
    xs = [cx - 44, cx - 20, cx + 6, cx + 32]
    for i, (cn, en, c) in enumerate(FRUITS):
        xx = xs[i]
        if with_dot:
            o.append(ellipse(xx, y - 0.55, 0.95, c, 1.0))
        o.append(T(xx + 2.6, y, en, 1.55, SUB, ls=0.28, fam=SERIF))
    return "".join(o)


# =========================================================
# 方向 A —— 果光叠印 / HALO  (主推)
# =========================================================
def design_A():
    o = [base(PAPER, grid=True), frame_lines(), parting_lines(),
         left_wing(), info_panel()]

    # 品牌字标
    o.append(T(90, 24.5, "REED'S", 16.5, INK, anchor="middle", ls=2.9, fam=SERIF, w=400))
    o.append(T(90, 32.5, "姜  勒  比", 4.8, SUB, anchor="middle", ls=0.4))
    o.append(line(76, 36.2, 104, 36.2, LINE, 0.16))

    # 四枚果片: 横向轻微交叠的色谱
    cys = [57.0, 55.0, 58.5, 56.5]
    cxs = [55.0, 78.0, 101.0, 124.0]
    radii = [15.2, 14.6, 15.0, 14.4]
    for i, (fn, c) in enumerate(zip(DISC, [LEMON, GRAPE, POME, CRAN])):
        o.append(fn(cxs[i], cys[i], radii[i], c, 0.82))
    # 叠印处轻描一圈，强调"叠"的概念
    for i in range(3):
        o.append(halo_ring((cxs[i] + cxs[i + 1]) / 2, (cys[i] + cys[i + 1]) / 2,
                           3.0, PAPER, 0.14, 0.45))

    # 气泡上浮
    o.append(bubbles(90, 47, 48, 16, 34, [LEMON, GRAPE, POME, CRAN, SUB], 3, 0.42))
    o.append(bubbles(90, 74, 44, 9, 20, [LEMON, GRAPE, POME, CRAN], 9, 0.35))

    # 0糖0脂 徽章
    o.append(T(90, 84.5, "0 糖   0 脂", 4.4, INK, anchor="middle", ls=0.6, w=700))
    o.append(T(90, 88.5, "ZERO SUGAR  ·  ZERO FAT", 1.6, SUB,
               anchor="middle", ls=0.45, fam=SERIF))
    o.append(fruit_legend(90, 94.0))
    return "".join(o)


# =========================================================
# 方向 B —— 色带分序 / SPECTRUM
# =========================================================
def design_B():
    o = [base(PAPER), frame_lines(), parting_lines(), left_wing(), info_panel()]

    # 四条垂直色带 (主视区左侧 1/3)
    bands = [(43, 7.2, LEMON), (52.0, 4.2, GRAPE), (58.0, 10.0, POME), (70.0, 3.2, CRAN)]
    for x, w, c in bands:
        o.append(rect(x, 5.6, w, H - 11.2, c, 0.92))
        o.append(line(x + w / 2, 5.6, x + w / 2, H - 5.6, PAPER, 0.12, 0.35))

    # 品牌: 左对齐, 大量留白
    o.append(T(79, 38, "REED'S", 15.0, INK, ls=2.5, fam=SERIF))
    o.append(T(79.6, 46.5, "姜  勒  比", 4.5, SUB, ls=0.4))
    o.append(line(79, 51, 138, 51, LINE, 0.16))
    o.append(T(79, 59.5, "四果 · 气泡", 3.0, INK, ls=0.5))
    o.append(T(79, 64.2, "FOUR FRUIT SPARKLING", 1.7, SUB, ls=0.35, fam=SERIF))

    # 0糖0脂: 双圆环
    for i, (dx, lab) in enumerate([(0, "0 糖"), (17, "0 脂")]):
        cx = 88 + dx
        o.append(halo_ring(cx, 78, 6.4, INK, 0.22, 0.85))
        o.append(T(cx, 80.2, "0", 6.2, INK, anchor="middle", ls=0, fam=SERIF))
        o.append(T(cx, 88.2, lab, 1.9, SUB, anchor="middle", ls=0.15))
    o.append(T(90, 95.5, "ZERO SUGAR · ZERO FAT", 1.6, SUB,
               anchor="middle", ls=0.45, fam=SERIF))
    o.append(bubbles(115, 30, 16, 12, 16, [LEMON, GRAPE, POME, CRAN], 21, 0.30))
    return "".join(o)


# =========================================================
# 方向 C —— 单果切片 / SLICE
# =========================================================
def design_C():
    paper = "#FBF7EC"
    o = [base(paper), frame_lines(LINE), parting_lines(), left_wing(), info_panel()]

    o.append(T(90, 13.5, "FOUR FRUIT  ·  SPARKLING SODA", 1.75, SUB,
               anchor="middle", ls=0.75, fam=SERIF))

    # 巨大抽象柑橘切片
    cx, cy, r = 88.0, 56.0, 32.0
    o.append(ellipse(cx, cy, r, LEMON, 0.48))
    for k in (0.34, 0.58, 0.80, 0.95):
        o.append(halo_ring(cx, cy, r * k, "#FFFFFF", 0.20, 0.75))
    for i in range(12):
        a = 2 * math.pi * i / 12 + 0.12
        o.append(line(cx + math.cos(a) * r * 0.14, cy + math.sin(a) * r * 0.14,
                      cx + math.cos(a) * r * 0.93, cy + math.sin(a) * r * 0.93,
                      "#FFFFFF", 0.22, 0.72))
    # 右下角西柚小切片 (叠色)
    o.append(ellipse(116, 73, 12.5, GRAPE, 0.55))
    for k in (0.45, 0.75):
        o.append(halo_ring(116, 73, 12.5 * k, "#FFFFFF", 0.16, 0.7))
    # 石榴/蔓越莓两点
    o.append(ellipse(58, 78, 3.2, POME, 0.75))
    o.append(ellipse(65, 82, 2.1, CRAN, 0.75))

    # 品牌压在圆心
    o.append(T(cx, 55.5, "REED'S", 14.0, INK, anchor="middle", ls=2.4, fam=SERIF))
    o.append(T(cx, 63.5, "姜  勒  比", 4.3, INK, anchor="middle", ls=0.4))
    o.append(bubbles(90, 30, 52, 16, 26, [LEMON, GRAPE, SUB], 33, 0.30))

    o.append(T(90, 90.5, "0 糖  ·  0 脂     ZERO SUGAR  ·  ZERO FAT", 2.4, INK,
               anchor="middle", ls=0.35))
    o.append(fruit_legend(90, 94.8))
    return "".join(o)


# =========================================================
# 输出
# =========================================================
def wrap(inner, for_print=True):
    if for_print:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" '
                f'viewBox="0 0 {W} {H}">')
    else:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(W*10)}" '
                f'height="{int(H*10)}" viewBox="0 0 {W} {H}">')
    return head + inner + "</svg>"


designs = [
    ("A", "果光叠印", "HALO", design_A(),
     "冰白底 + 四枚半透明果片横向叠印成色谱，精密网格与浮升气泡。艺术感最强，四果表达最完整。"),
    ("B", "色带分序", "SPECTRUM", design_B(),
     "四条硬边垂直色带贯穿全高，品牌左对齐，右侧大面积留白。瑞士国际主义，最简约有力。"),
    ("C", "单果切片", "SLICE", design_C(),
     "极淡柠檬米白底 + 一枚巨大抽象柑橘切片，品牌压在圆心。最清爽、最有「想喝」的果汁感。"),
]

for code, cn, en, inner, desc in designs:
    name = f"{code}_{cn}_{en}"
    svg_path = os.path.join(OUT, name + ".svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(wrap(inner, True))

    doc = pymupdf.open(svg_path)
    page = doc[0]
    # 高分辨率预览 PNG (约 10 px/mm)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(10, 10), alpha=False)
    pix.save(os.path.join(OUT, name + ".png"))
    # 印刷 PDF (矢量)
    doc.save(os.path.join(OUT, name + ".pdf"))
    doc.close()
    print("OK", name, "->", pix.width, "x", pix.height)

# ---------- HTML 预览页 ----------
cards = ""
for code, cn, en, inner, desc in designs:
    name = f"{code}_{cn}_{en}"
    pick = '<span class="pick">主推推荐</span>' if code == "A" else ''
    cards += f"""
    <section class="card">
      <div class="card-head">
        <div class="tag">方向 {code}</div>
        <h2>{cn} <span>{en}</span>{pick}</h2>
        <p>{desc}</p>
      </div>
      <div class="art">
        <div class="flat"><img src="{name}.png" alt="{name} 标签展开稿"></div>
        <div class="bottle"><img src="{name}_瓶身效果图.png" alt="{name} 瓶身效果">
          <span>瓶身贴合效果 · 圆柱透视</span></div>
      </div>
      <div class="card-foot">
        <span>204.2 × 103 mm</span><span>1 : 1.982</span><span>300 dpi 可印刷</span>
        <a href="{name}.svg">SVG 矢量</a><a href="{name}.pdf">PDF 印刷稿</a>
      </div>
    </section>"""

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>REED'S 姜勒比 · 四果气泡汽水 · 瓶身标签设计</title>
<style>
  *{{box-sizing:border-box}}
  body{{margin:0;background:#EEF1EC;color:#16281F;
       font-family:'Noto Sans SC','Microsoft YaHei',sans-serif;
       -webkit-font-smoothing:antialiased}}
  .wrap{{max-width:1180px;margin:0 auto;padding:56px 32px 90px}}
  header{{border-bottom:1px solid #C9D6C8;padding-bottom:34px;margin-bottom:44px}}
  .kicker{{font:600 11px/1 'Noto Sans SC',sans-serif;letter-spacing:4px;color:#7C8C80}}
  h1{{font:400 46px/1.15 Georgia,'Times New Roman',serif;letter-spacing:1px;margin:18px 0 8px}}
  h1 em{{font-style:normal;font-family:'Noto Sans SC',sans-serif;font-size:26px;letter-spacing:6px;color:#5C6F62}}
  .sub{{color:#5C6F62;font-size:13px;letter-spacing:1px}}
  .spec{{display:flex;flex-wrap:wrap;gap:0;margin-top:30px;border:1px solid #C9D6C8;background:#F6F8F4}}
  .spec div{{flex:1;min-width:150px;padding:16px 18px;border-right:1px solid #DDE5DA}}
  .spec div:last-child{{border-right:0}}
  .spec b{{display:block;font:400 22px/1.2 Georgia,serif;margin-bottom:6px}}
  .spec span{{font-size:11px;color:#7C8C80;letter-spacing:1px}}
  .card{{background:#fff;border:1px solid #DDE5DA;margin:0 0 46px;overflow:hidden;
        box-shadow:0 2px 18px rgba(22,40,31,.05)}}
  .card-head{{padding:26px 30px 20px;display:flex;flex-wrap:wrap;align-items:baseline;gap:16px}}
  .tag{{font-size:11px;letter-spacing:2px;color:#fff;background:#16281F;padding:5px 11px}}
  .card h2{{font:400 25px/1.2 Georgia,serif;margin:0}}
  .card h2 span{{font-size:13px;letter-spacing:3px;color:#8FA094;margin-left:8px}}
  .pick{{font:600 11px/1 'Noto Sans SC',sans-serif;letter-spacing:1px;color:#9A4A2F;
        border:1px solid #C9A24B;padding:5px 10px;margin-left:14px;vertical-align:middle}}
  .card-head p{{flex-basis:100%;margin:6px 0 0;font-size:13px;color:#5C6F62;line-height:1.7}}
  .art{{background:#E7EBE4;padding:26px;display:flex;gap:26px;align-items:center}}
  .flat{{flex:1 1 auto;min-width:0}}
  .flat img{{width:100%;height:auto;display:block;
            box-shadow:0 10px 34px rgba(22,40,31,.16)}}
  .bottle{{flex:0 0 200px;display:flex;flex-direction:column;gap:9px}}
  .bottle img{{width:100%;height:auto;display:block;
              box-shadow:0 10px 34px rgba(22,40,31,.16)}}
  .bottle span{{font-size:10px;letter-spacing:1px;color:#8FA094;text-align:center}}
  .card-foot{{display:flex;flex-wrap:wrap;gap:18px;padding:14px 30px;
             font:11px/1.4 Georgia,serif;letter-spacing:1px;color:#7C8C80;border-top:1px solid #EEF1EC}}
  .card-foot a{{color:#16281F;text-decoration:none;border-bottom:1px solid #C9A24B}}
  .notes{{background:#F6F8F4;border:1px solid #C9D6C8;padding:28px 32px;margin-top:20px}}
  .notes h3{{font:400 20px Georgia,serif;margin:0 0 16px}}
  .notes ul{{margin:0;padding-left:20px;color:#3E5347;font-size:13px;line-height:2.0}}
  .notes li{{margin-bottom:2px}}
  .warn{{color:#9A4A2F}}
  footer{{margin-top:40px;text-align:center;color:#8FA094;font-size:11px;letter-spacing:2px}}
</style></head><body><div class="wrap">
<header>
  <div class="kicker">REED'S  ·  PACKAGE DESIGN  ·  2026</div>
  <h1>Four Fruit Sparkling <em>姜勒比</em></h1>
  <div class="sub">柠檬 · 西柚 · 石榴 · 蔓越莓 ／ 混合果汁汽水 ／ 0 糖 0 脂 ／ 简约 · 艺术 · 清爽</div>
  <div class="spec">
    <div><b>103 mm</b><span>标签净高</span></div>
    <div><b>204.2 mm</b><span>展开宽度 (Ø65 × π)</span></div>
    <div><b>1 : 1.982</b><span>展开比例</span></div>
    <div><b>+3 mm</b><span>建议四边出血</span></div>
    <div><b>500 mL</b><span>BH26102-500ML-B</span></div>
  </div>
</header>
{cards}
<div class="notes">
  <h3>印刷与落地说明</h3>
  <p style="font-size:13px;color:#3E5347;line-height:1.8;margin:-4px 0 16px">
  三个方向共用同一套尺寸规格、字标与信息结构，可单独选一版深化，也可把 A 的四果叠印图形与 C 的大切片留白做组合。<b>主推 A</b>：四果表达最完整、艺术感最强，且在货架上冰白底 + 四色果片最抓眼、最显清爽。</p>
  <ul>
    <li><b>尺寸依据</b>：瓶型 BH26102-500ML-B，瓶身直筒段 Ø65 mm，周长 = 65 × π ≈ 204.2 mm；标签净高按指定 103 mm。展开稿为 <b>204.2 × 103 mm</b>，比例 1:1.982。</li>
    <li class="warn"><b>需厂方复核</b>：工程图标准贴标腰线区间仅 40 mm 高；103 mm 会向下覆盖瓶身斜向防滑凹槽区，且该段瓶径由 Ø65 渐变至 Ø66.5，上下口周长存在差值。建议采用 <b>PET 收缩膜标签</b>（可按瓶型收缩贴合），或由厂方按瓶模提供锥形刀模后再定稿。</li>
    <li><b>版式分区</b>：左翼 0–32.5 mm 品牌故事／净含量，中段 32.5–147.5 mm 正面主视觉（货架正面可见弧面约 90–110 mm），右翼 147.5–204.2 mm 配料、营养成分表、条码与法规文字。</li>
    <li><b>字体</b>：英文 Times New Roman（衬线，宽字距）；中文 Noto Sans SC / 思源黑体。交付前请在 AI／CDR 中<b>将文字转曲</b>，避免印刷端字体缺失。</li>
    <li><b>占位内容</b>：配料表、营养成分表、条形码数字、果汁含量均为排版示意，<b>须以实测配方、法规审核文本与厂商条码替换</b>；0 糖 0 脂宣称需符合 GB 28050 相关要求。</li>
    <li><b>色彩</b>：底色 #F6F8F4 冰白、主字 #16281F 深松墨、四果色 柠檬 #F2D24B／西柚 #F4785C／石榴 #CE3A52／蔓越莓 #8E2C57。建议四色印刷 + 局部哑油，保留大面积留白的清爽感。</li>
  </ul>
</div>
<footer>REED'S 姜勒比 · 标签设计稿 · 三个方向待选</footer>
</div></body></html>"""

with open(os.path.join(OUT, "设计预览.html"), "w", encoding="utf-8") as f:
    f.write(html)

print("ALL DONE ->", OUT)
