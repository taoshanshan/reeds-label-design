# -*- coding: utf-8 -*-
"""把标签展开稿按圆柱投影贴到 500mL 金色 PET 瓶上，生成瓶身效果图。"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = r"D:/加勒比姜汁饮品/标签设计稿/REEDS_103mm"
CW, CH = 900, 1200
CX = 450
S = 4.2                 # px / mm
Y_TOP = 140             # 瓶口顶部
R = 137                 # 瓶身半宽 (Ø65 @ 4.2px/mm)
Y_NECK = Y_TOP + int(23 * S)      # 236  肩起点
Y_SHOULDER = Y_TOP + int(83 * S)  # 488  直筒起点
Y_LAB0 = Y_SHOULDER               # 标签上沿 = 肩下
Y_LAB1 = Y_LAB0 + int(103 * S)    # 标签下沿
Y_GRIP = Y_TOP + int(128 * S)     # 凹槽区起点
Y_PETAL = Y_TOP + int(194.5 * S)  # 花瓣底起点
Y_BOT = Y_TOP + int(218 * S)      # 瓶底

BG_TOP = np.array([236, 233, 225], float)
BG_BOT = np.array([205, 199, 187], float)


def background():
    yy = np.linspace(0, 1, CH)[:, None, None]
    bg = BG_TOP[None, None, :] * (1 - yy) + BG_BOT[None, None, :] * yy
    bg = np.repeat(np.repeat(bg, CW, axis=1), 1, axis=0)
    # 中央柔光
    xs = np.linspace(-1, 1, CW)[None, :, None]
    ys = np.linspace(-1, 1, CH)[:, None, None]
    glow = np.exp(-(xs ** 2 / 0.7 + ys ** 2 / 1.1)) * 16
    bg = bg + glow
    return np.clip(bg, 0, 255).astype(np.uint8)


def bottle_mask():
    """逐行半宽 -> 瓶身 alpha mask"""
    m = np.zeros((CH, CW), np.uint8)
    xs = np.arange(CW)
    for y in range(Y_TOP, Y_BOT):
        if y < Y_TOP + 40:
            hw = 69.0
        elif y < Y_NECK:
            hw = 54.0
        elif y < Y_SHOULDER:
            t = (y - Y_NECK) / (Y_SHOULDER - Y_NECK)
            hw = 54.0 + (R - 54.0) * (t ** 1.45)
        elif y < Y_PETAL:
            hw = float(R)
        else:
            t = (y - Y_PETAL) / (Y_BOT - Y_PETAL)   # 0..1
            hw = R * math.sqrt(max(0.0, 1 - t ** 2)) * 0.98
        m[y, (xs >= CX - hw) & (xs <= CX + hw)] = 255
    # 五瓣底: 在下半段把连续底边切成 5 个下垂花瓣
    petals = np.zeros((CH, CW), np.uint8)
    petal_w = (2 * R) / 5
    for y in range(Y_PETAL, Y_BOT):
        t = (y - Y_PETAL) / (Y_BOT - Y_PETAL)
        hw_i = petal_w * 0.52 * math.sqrt(max(0.0, 1 - t ** 2))
        for i in range(5):
            ci = CX - R + petal_w * (i + 0.5)
            petals[y, (xs >= ci - hw_i) & (xs <= ci + hw_i)] = 255
    m[Y_PETAL:Y_BOT] = np.minimum(m[Y_PETAL:Y_BOT],
                                  np.maximum(petals[Y_PETAL:Y_BOT],
                                             (np.abs(xs - CX) < R * 0.97).astype(np.uint8) * 255))
    return m


def gold_body(mask):
    """金色通透瓶身: 横向渐变 + 高光 + 边缘暗部"""
    u = np.linspace(-1, 1, CW)[None, :, None]
    base_c = np.array([214, 172, 92], float)
    edge = np.exp(-((np.abs(u) - 0.82) / 0.20) ** 2)      # 边缘暗金
    hi1 = np.exp(-((u + 0.34) / 0.13) ** 2)               # 主高光
    hi2 = np.exp(-((u - 0.62) / 0.09) ** 2) * 0.45        # 次高光
    core = 1 - 0.30 * (np.abs(u) ** 2)
    arr = np.zeros((CH, CW, 3), float)
    for c in range(3):
        arr[:, :, c] = base_c[c] * core[:, :, 0] * (1 - 0.34 * edge[:, :, 0])
    arr += 255 * (0.42 * hi1 + 0.22 * hi2) * 0.55
    arr = np.clip(arr, 0, 255)
    # 竖向轻微明暗 (肩部更亮)
    vy = np.clip((np.arange(CH) - Y_TOP) / (Y_BOT - Y_TOP), 0, 1)[:, None, None]
    arr *= (1.04 - 0.10 * vy)
    return np.clip(arr, 0, 255).astype(np.uint8)


def label_strip(png_path, tw, th, center_mm=90.0):
    """圆柱投影: 展开稿 -> 正面可见弧面"""
    src = Image.open(png_path).convert("RGB").resize((2042, 1030), Image.LANCZOS)
    arr = np.asarray(src).astype(np.float32)
    u = np.linspace(-1, 1, tw)
    theta = np.arcsin(np.clip(u * 0.985, -0.985, 0.985))     # ±80°
    src_x = (center_mm + theta / (2 * np.pi) * 204.2) * 10.0  # 10px/mm
    idx = np.clip(np.rint(src_x).astype(int), 0, 2041)
    cols = arr[:, idx, :]                                     # (1030, tw, 3)
    lab = Image.fromarray(cols.astype(np.uint8)).resize((tw, th), Image.LANCZOS)
    la = np.asarray(lab).astype(np.float32)
    # 圆柱明暗
    shade = 0.80 + 0.20 * np.cos(theta)
    la *= shade[None, :, None]
    # 塑料标签高光
    hl = np.exp(-((u + 0.40) / 0.17) ** 2) * 0.15
    la = la * (1 - hl[None, :, None]) + 255 * hl[None, :, None]
    return np.clip(la, 0, 255).astype(np.uint8)


def render(png_path, out_path):
    canvas = Image.fromarray(background()).convert("RGB")
    mask = bottle_mask()
    body = gold_body(mask)

    # 瓶底柔和投影
    shadow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([CX - 175, Y_BOT - 26, CX + 175, Y_BOT + 46], fill=(60, 50, 35, 105))
    shadow = shadow.filter(ImageFilter.GaussianBlur(34))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), shadow).convert("RGB")

    # 贴瓶身
    body_img = Image.fromarray(body)
    canvas.paste(body_img, (0, 0), Image.fromarray(mask))

    # 瓶盖螺纹
    d = ImageDraw.Draw(canvas)
    for i in range(5):
        y = Y_TOP + 6 + i * 7
        d.line([CX - 69, y, CX + 69, y], fill=(196, 156, 78), width=2)
        d.line([CX - 69, y + 2, CX + 69, y + 2], fill=(246, 222, 158), width=1)
    d.rectangle([CX - 70, Y_TOP, CX + 70, Y_TOP + 4], fill=(238, 210, 140))
    # 颈环
    d.line([CX - 55, Y_TOP + 42, CX + 55, Y_TOP + 42], fill=(176, 137, 66), width=3)

    # 肩部红色 Reed's
    try:
        f = ImageFont.truetype("C:/Windows/Fonts/times.ttf", 34)
    except Exception:
        f = ImageFont.load_default()
    d.text((CX - 52, Y_SHOULDER - 118), "Reed's", font=f, fill=(183, 52, 58))

    # 标签 (圆柱投影)
    tw, th = 2 * R, Y_LAB1 - Y_LAB0
    lab = label_strip(png_path, tw, th)
    lab_img = Image.fromarray(lab)
    # 用瓶身 mask 裁剪标签，避免溢出
    lab_mask = Image.fromarray(mask[Y_LAB0:Y_LAB1, CX - R:CX + R])
    canvas.paste(lab_img, (CX - R, Y_LAB0), lab_mask)
    # 标签上下细压边
    d = ImageDraw.Draw(canvas)
    d.line([CX - R, Y_LAB0, CX + R, Y_LAB0], fill=(90, 86, 74), width=2)
    d.line([CX - R, Y_LAB1, CX + R, Y_LAB1], fill=(90, 86, 74), width=2)

    # 露出瓶身的斜向防滑凹槽 (严格限制在瓶身 mask 内)
    groove = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(groove)
    for i in range(3):
        for j in range(3):
            x0 = CX - R + 20 + j * 88 + i * 10
            y0 = Y_LAB1 + 10 + i * 14
            if y0 + 20 > Y_PETAL - 2:
                continue
            gd.line([x0, y0 + 20, x0 + 28, y0], fill=(178, 140, 70, 150), width=3)
            gd.line([x0, y0 + 21, x0 + 28, y0 + 1], fill=(250, 226, 160, 130), width=1)
    groove = Image.fromarray(
        (np.asarray(groove).astype(float) *
         (np.asarray(mask)[:, :, None] / 255.0)).astype(np.uint8))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), groove).convert("RGB")

    # 五瓣底暗部 (同样限制在瓶身内)
    petal = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    pd = ImageDraw.Draw(petal)
    for i in range(5):
        ci = CX - R + (2 * R / 5) * (i + 0.5)
        pd.arc([ci - 25, Y_PETAL + 2, ci + 25, Y_BOT - 2], 0, 180,
               fill=(160, 122, 58, 120), width=4)
    petal = Image.fromarray(
        (np.asarray(petal).astype(float) *
         (np.asarray(mask)[:, :, None] / 255.0)).astype(np.uint8))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), petal).convert("RGB")

    # 整体左侧柔高光
    overlay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([CX - 150, Y_NECK + 30, CX - 40, Y_PETAL], fill=(255, 250, 225, 16))
    overlay = overlay.filter(ImageFilter.GaussianBlur(28))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")

    canvas.save(out_path, quality=95)
    print("OK", os.path.basename(out_path), canvas.size)


for code, cn, en in [("A", "果光叠印", "HALO"),
                     ("B", "色带分序", "SPECTRUM"),
                     ("C", "单果切片", "SLICE")]:
    name = f"{code}_{cn}_{en}"
    render(os.path.join(OUT, name + ".png"),
           os.path.join(OUT, name + "_瓶身效果图.png"))
