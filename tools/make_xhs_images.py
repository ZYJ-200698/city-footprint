"""生成小红书投稿配图（3:4，1080×1440）

产出：out/xhs_01_cover.png ~ xhs_04_world.png
设计遵循 App 自身的米色 + 蓝色调，封面左侧文案、右侧手机卡片。
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
OUT = os.path.join(PROJECT, "out", "xhs")
os.makedirs(OUT, exist_ok=True)

W, H = 1080, 1440
CREAM_TOP = (250, 246, 238)
CREAM_BOT = (238, 231, 219)
INK = (30, 41, 59)
MUTED = (107, 114, 128)
ACCENT = (230, 74, 25)
BLUE = (21, 101, 192)

F_TITLE = r"C:\Windows\Fonts\msyhbd.ttc"
F_BODY = r"C:\Windows\Fonts\msyh.ttc"


def font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)


def vgrad(size, top, bot):
    w, h = size
    img = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        img.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return img.resize((w, h))


def rounded(im, radius):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius, fill=255)
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


def phone_card(src, height, radius=28):
    im = Image.open(src).convert("RGB")
    ratio = height / im.size[1]
    im = im.resize((int(im.size[0] * ratio), height), Image.LANCZOS)
    return rounded(im, radius)


def paste_with_shadow(canvas, card, xy, blur=22, alpha=70): 
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", card.size, (15, 23, 42, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur // 2))
    shadow.paste(sh, (xy[0] + 10, xy[1] + 18), sh)
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(card, xy)


def cover():
    canvas = vgrad((W, H), CREAM_TOP, CREAM_BOT).convert("RGBA")
    d = ImageDraw.Draw(canvas)

    d.rounded_rectangle([70, 96, 320, 152], 28, fill=(255, 255, 255, 235))
    d.text((100, 110), "Vibecoding", font=font(F_BODY, 30), fill=BLUE)

    d.text((70, 190), "城市足迹", font=font(F_TITLE, 108), fill=INK)
    d.text((70, 330), "点亮去过的城市", font=font(F_TITLE, 62), fill=INK)
    d.text((70, 412), "周边精确到村", font=font(F_TITLE, 62), fill=ACCENT)

    items = [
        ("全国 33 个省级单位", "72.9 万个村级点位"),
        ("点地图任意位置", "列出周边 50 km 内村落"),
        ("数据全部存本机", "不联网 · 不上传 · 不要账号"),
    ]
    y = 560
    for head, sub in items:
        d.rounded_rectangle([70, y + 8, 84, y + 22], 4, fill=ACCENT)
        d.text((104, y - 6), head, font=font(F_TITLE, 38), fill=INK)
        d.text((104, y + 46), sub, font=font(F_BODY, 34), fill=MUTED)
        y += 132

    card = phone_card(os.path.join(PROJECT, "tests", "live_v212.png"), 1010)
    paste_with_shadow(canvas, card, (W - card.size[0] - 66, H - card.size[1] - 150))

    d.text((70, H - 96), "手机点开即用 · 链接见评论区", font=font(F_BODY, 34), fill=MUTED)
    canvas.convert("RGB").save(os.path.join(OUT, "xhs_01_cover.png"), quality=95)
    print("  xhs_01_cover.png")


def shot(src, caption, sub, dest, crop_top=0.0, crop_h=None):
    canvas = vgrad((W, H), CREAM_TOP, CREAM_BOT).convert("RGBA")
    d = ImageDraw.Draw(canvas)
    d.text((70, 62), caption, font=font(F_TITLE, 54), fill=INK)
    if sub:
        d.text((70, 138), sub, font=font(F_BODY, 32), fill=MUTED)

    im = Image.open(src).convert("RGB")
    w, h = im.size
    if crop_h:
        top = int(h * crop_top)
        im = im.crop((0, top, w, min(h, top + int(h * crop_h))))
    card = phone_card_from(im, 1130)
    paste_with_shadow(canvas, card, ((W - card.size[0]) // 2, H - card.size[1] - 80))
    canvas.convert("RGB").save(os.path.join(OUT, dest), quality=95)
    print(" ", dest)


def phone_card_from(im, height, radius=28):
    ratio = height / im.size[1]
    im = im.resize((int(im.size[0] * ratio), height), Image.LANCZOS)
    return rounded(im, radius)


def main():
    cover()
    shot(os.path.join(PROJECT, "tests", "live_v212.png"),
         "周边发现", "点任意位置，列出周边村落与距离", "xhs_02_nearby.png")
    shot(os.path.join(PROJECT, "docs", "screenshots", "footprint-stats.jpeg"),
         "足迹统计", "去过多少城、走过多少路，一目了然", "xhs_03_stats.png")
    shot(os.path.join(PROJECT, "docs", "screenshots", "world-map.jpeg"),
         "世界地图", "国内按省市下钻，世界按国家点亮", "xhs_04_world.png")
    print("\n输出目录:", OUT)


if __name__ == "__main__":
    main()
