# -*- coding: utf-8 -*-
"""
把 204.2 x 103 mm 的环形标签展开稿，按圆柱投影贴到「正确瓶型」参考照片上。

参考底图：REEDS_姜勒比_瓶身效果图_黑线区间.png
标签区实测：x 486..885, y 615..1065 (399 x 450 px)
物理：瓶径 Ø65 -> 展开宽 65π = 204.2 mm，标签净高 103 mm，出血另计。

映射：
  - 纵向线性：标签全高 103 mm 铺满标签区高度（等比，不拉伸文字）
  - 横向：取展开稿「正面可见弧段」L = 103 * W/H ≈ 91.3 mm，
    以品牌视觉中心 u0 为中心；用线性 + arcsin 混合模拟圆柱边缘透视压缩
  - 叠加圆柱明暗（左亮右暗 + 左侧高光条）、上下边缘弧度、边缘羽化与接缝阴影
"""
import os
import math
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:/加勒比姜汁饮品/标签设计稿"
BASE = r"D:/加勒比姜汁饮品/新建文件夹/标签设计稿/REEDS_姜勒比_瓶身效果图_黑线区间.png"
OUT = os.path.join(ROOT, "瓶身贴合_正确瓶型")
os.makedirs(OUT, exist_ok=True)

BBOX = (486, 615, 885, 1065)          # x1, y1, x2, y2
W_MM, H_MM = 204.2, 103.0
ARC_MIX = 0.35                        # 0 = 纯线性, 1 = 纯圆柱 arcsin
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"

JOBS = [
    # (输出前缀, 标签展开稿, 品牌视觉中心 mm, 方案名)
    ("D_果汁晕染_JUICE_WASH",
     os.path.join(ROOT, "REEDS_103mm_v2", "D_果汁晕染_JUICE_WASH.png"),
     90.0, "D  果汁晕染  JUICE WASH"),
    ("A_果光叠印_HALO",
     os.path.join(ROOT, "REEDS_103mm", "A_果光叠印_HALO.png"),
     90.0, "A  果光叠印  HALO"),
    ("B_色带分序_SPECTRUM",
     os.path.join(ROOT, "REEDS_103mm", "B_色带分序_SPECTRUM.png"),
     100.0, "B  色带分序  SPECTRUM"),
    ("C_单果切片_SLICE",
     os.path.join(ROOT, "REEDS_103mm", "C_单果切片_SLICE.png"),
     90.0, "C  单果切片  SLICE"),
]


def bilinear(src, xs, ys):
    """src: HxWx3 float32; xs/ys: 2D float arrays -> sampled 3D array"""
    h, w, _ = src.shape
    xs = np.clip(xs, 0, w - 1)
    ys = np.clip(ys, 0, h - 1)
    x0 = np.floor(xs).astype(np.int32)
    y0 = np.floor(ys).astype(np.int32)
    x1 = np.minimum(x0 + 1, w - 1)
    y1 = np.minimum(y0 + 1, h - 1)
    fx = (xs - x0)[..., None]
    fy = (ys - y0)[..., None]
    a = src[y0, x0]
    b = src[y0, x1]
    c = src[y1, x0]
    d = src[y1, x1]
    return (a * (1 - fx) * (1 - fy) + b * fx * (1 - fy)
            + c * (1 - fx) * fy + d * fx * fy).astype(np.float32)


def fit_one(base_rgb, label_path, u0_mm):
    x1, y1, x2, y2 = BBOX
    W, H = x2 - x1, y2 - y1

    lab = np.asarray(Image.open(label_path).convert("RGB")).astype(np.float32)
    hs, ws, _ = lab.shape
    px_per_mm_x = ws / W_MM
    px_per_mm_y = hs / H_MM

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (xx + 0.5 - W / 2.0) / (W / 2.0)
    arc = (2.0 / math.pi) * np.arcsin(np.clip(t, -0.9995, 0.9995))
    f = (1.0 - ARC_MIX) * t + ARC_MIX * arc

    # 等比：正面可见弧段 L = 标签高(mm) * 屏幕宽高比
    L_mm = H_MM * W / H
    u_mm = u0_mm + (L_mm / 2.0) * f
    src_x = u_mm * px_per_mm_x
    src_y = (yy + 0.5) * (hs / H)

    label = bilinear(lab, src_x, src_y)

    # 圆柱明暗：左亮右暗 + 左侧高光条 + 底部轻微压暗
    shade = (1.0 - 0.205 * t ** 2 + 0.055 * (-t)
             + 0.075 * np.exp(-((t + 0.38) / 0.17) ** 2)
             - 0.030 * (yy / H) ** 2)
    shade = np.clip(shade, 0.70, 1.14)
    label *= shade[..., None]

    # 边缘：上下轻微弧度 + 四周羽化
    y_top = 3.0 * t ** 2
    y_bot = (H - 1) - 3.0 * t ** 2
    alpha = np.minimum.reduce([
        np.clip((yy - y_top) / 2.0, 0, 1),
        np.clip((y_bot - yy) / 2.0, 0, 1),
        np.clip((xx + 0.5) / 2.0, 0, 1),
        np.clip((W - 0.5 - xx) / 2.0, 0, 1),
    ]).astype(np.float32)

    # 标签上下接缝阴影
    seam = (np.exp(-((yy - y_top) / 1.6) ** 2)
            + np.exp(-((yy - y_bot) / 1.6) ** 2))
    seam = np.clip(seam, 0, 1) * alpha
    label *= (1.0 - 0.085 * seam)[..., None]

    roi = base_rgb[y1:y2, x1:x2].astype(np.float32)
    merged = roi * (1 - alpha[..., None]) + label * alpha[..., None]
    out = base_rgb.copy()
    out[y1:y2, x1:x2] = np.clip(merged, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGB")


def main():
    base = np.asarray(Image.open(BASE).convert("RGB")).astype(np.uint8)
    # 留一份底图便于复现
    shutil.copyfile(BASE, os.path.join(OUT, "瓶身底图_正确瓶型.png"))

    results = []
    for prefix, path, u0, caption in JOBS:
        if not os.path.exists(path):
            print("MISSING", path)
            continue
        im = fit_one(base, path, u0)
        dst = os.path.join(OUT, prefix + "_正确瓶身.png")
        im.save(dst, optimize=True)
        results.append((caption, dst))
        print("OK", os.path.basename(dst), im.size)

    # 四方向对比长图
    if len(results) >= 2:
        thumbs = []
        TH = 720
        for caption, p in results:
            im = Image.open(p).convert("RGB")
            tw = int(round(im.width * TH / im.height))
            thumbs.append((caption, im.resize((tw, TH), Image.LANCZOS)))
        pad, top, bottom = 26, 96, 74
        cw = sum(t.width for _, t in thumbs) + pad * (len(thumbs) + 1)
        ch = TH + top + bottom
        canvas = Image.new("RGB", (cw, ch), (245, 241, 234))
        dr = ImageDraw.Draw(canvas)
        try:
            f_big = ImageFont.truetype(FONT_B, 30)
            f_sml = ImageFont.truetype(FONT, 17)
            f_cap = ImageFont.truetype(FONT_B, 20)
        except Exception:
            f_big = f_sml = f_cap = ImageFont.load_default()
        dr.text((pad, 26), "REED'S 姜勒比  ·  正确瓶型贴合对比", font=f_big, fill=(38, 44, 40))
        dr.text((pad, 64), "103 mm 标签 / Ø65 瓶身 · 同一瓶型、同一光照，圆柱投影贴合",
                font=f_sml, fill=(110, 112, 106))
        cx = pad
        for caption, t in thumbs:
            canvas.paste(t, (cx, top))
            dr.text((cx + 6, top + TH + 16), caption, font=f_cap, fill=(42, 48, 44))
            cx += t.width + pad
        dst = os.path.join(OUT, "四方向_正确瓶身对比.png")
        canvas.save(dst, optimize=True)
        print("OK", os.path.basename(dst), canvas.size)

    print("DONE ->", OUT)


if __name__ == "__main__":
    main()
