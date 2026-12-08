# -*- coding: utf-8 -*-
"""生成 PWA 图标：定位图钉 + 渐变圆角方形底"""
from PIL import Image, ImageDraw
import os

OUT = r'C:\Users\ZYJ\Documents\Agent 开发\workspace-013\city-footprint\src\icons'
os.makedirs(OUT, exist_ok=True)

def lerp(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))

def rounded_mask(size, radius):
    m = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return m

def make_icon(size, path, rounded=True):
    S = size * 4  # 4x 超采样抗锯齿
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 渐变底（蓝->青）
    top, bottom = (21, 101, 192), (0, 172, 193)
    for y in range(S):
        d.line([(0, y), (S, y)], fill=lerp(top, bottom, y / S) + (255,))
    if rounded:
        mask = rounded_mask(S, int(S * 0.22))
        img.putalpha(mask)
        d = ImageDraw.Draw(img)
    draw_pin(d, S, 0.44, 0.26, 0.82)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(path)
    print(f'  -> {os.path.basename(path)} {size}x{size}')

def draw_pin(d, S, cy_ratio, r_ratio, tip_ratio):
    """白色定位图钉 + 橙色钉心，按画布比例绘制"""
    cx, cy = S * 0.5, S * cy_ratio
    r = S * r_ratio
    tip_y = S * tip_ratio
    d.polygon([(cx - r * 0.866, cy + r * 0.5), (cx + r * 0.866, cy + r * 0.5), (cx, tip_y)],
              fill=(255, 255, 255, 255))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255))
    ir = r * 0.44
    d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=(255, 138, 61, 255))

def make_round_icon(size, path):
    """圆形裁切的启动图标"""
    S = size * 4
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    top, bottom = (21, 101, 192), (0, 172, 193)
    for y in range(S):
        d.line([(0, y), (S, y)], fill=lerp(top, bottom, y / S) + (255,))
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
    img.putalpha(mask)
    d = ImageDraw.Draw(img)
    draw_pin(d, S, 0.44, 0.26, 0.82)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(path)
    print(f'  -> {os.path.basename(path)} {size}x{size}')

def make_android_foreground(size, path):
    """自适应图标前景：图钉缩在 108dp 画布中央 66% 安全区内"""
    S = size * 4
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 安全区直径 72/108 ≈ 0.667，图钉整体（头到尖 ≈ 0.56 画布）收进安全区
    draw_pin(d, S, 0.5 - 0.03, 0.18, 0.76)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(path)
    print(f'  -> {os.path.basename(path)} {size}x{size}')

if __name__ == '__main__':
    make_icon(192, os.path.join(OUT, 'icon-192.png'))
    make_icon(512, os.path.join(OUT, 'icon-512.png'))
    make_icon(180, os.path.join(OUT, 'apple-touch-icon.png'), rounded=False)  # iOS 自动加圆角，底图需满版
    make_icon(32, os.path.join(OUT, 'favicon-32.png'))

    # iOS App Store 1024（系统自动遮罩，需满版不圆角）
    ios_set = r'C:\Users\ZYJ\Documents\Agent 开发\workspace-013\city-footprint\ios\App\App\Assets.xcassets\AppIcon.appiconset'
    make_icon(1024, os.path.join(ios_set, 'AppIcon-512@2x.png'), rounded=False)

    # Android legacy + 自适应前景
    and_res = r'C:\Users\ZYJ\Documents\Agent 开发\workspace-013\city-footprint\android\app\src\main\res'
    for dpi, px in [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]:
        folder = os.path.join(and_res, f'mipmap-{dpi}')
        make_icon(px, os.path.join(folder, 'ic_launcher.png'))
        make_round_icon(px, os.path.join(folder, 'ic_launcher_round.png'))
        fg = int(px * 108 / 48)
        make_android_foreground(fg, os.path.join(folder, 'ic_launcher_foreground.png'))
