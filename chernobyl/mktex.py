from PIL import Image, ImageDraw, ImageFilter
import random, math
R = random.Random(1986); T = 'tex/'
def facade(night, name):
    W_, H_ = 512, 512; im = Image.new('RGB', (W_, H_), (58, 60, 66) if night else (196, 196, 188)); d = ImageDraw.Draw(im)
    for fy in range(8):
        for fx in range(4):
            x0, y0 = fx * 128, fy * 64
            d.rectangle((x0, y0, x0 + 127, y0 + 63), outline=(44, 46, 52) if night else (160, 160, 152), width=2)
            lit = night and R.random() < 0.42
            col = R.choice([(255, 214, 120), (255, 190, 90), (250, 230, 160)]) if lit else ((26, 30, 40) if night else R.choice([(92, 120, 140), (110, 136, 150), (80, 104, 124)]))
            d.rectangle((x0 + 30, y0 + 14, x0 + 98, y0 + 52), fill=col, outline=(30, 30, 30) if night else (240, 240, 232), width=3)
            d.line((x0 + 64, y0 + 14, x0 + 64, y0 + 52), fill=(30, 30, 30) if night else (240, 240, 232), width=3)
            if not night and fx % 2 == 0: d.rectangle((x0 + 22, y0 + 50, x0 + 106, y0 + 58), fill=(150, 150, 142))
    im.save(T + name)
facade(True, 'ch_facade_night.png'); facade(False, 'ch_facade_day.png')
# kitchen wall tiles (pale green)
im = Image.new('RGB', (256, 256), (198, 222, 204)); d = ImageDraw.Draw(im)
for k in range(0, 257, 32): d.line((k, 0, k, 256), fill=(150, 170, 156), width=2); d.line((0, k, 256, k), fill=(150, 170, 156), width=2)
im.save(T + 'ch_tiles.png')
# red/white checked tablecloth
im = Image.new('RGB', (256, 256), (246, 240, 232)); d = ImageDraw.Draw(im)
for i in range(8):
    for j in range(8):
        if (i + j) % 2 == 0: d.rectangle((i * 32, j * 32, i * 32 + 31, j * 32 + 31), fill=(200, 44, 48))
        elif i % 2 == 0: d.rectangle((i * 32, j * 32, i * 32 + 31, j * 32 + 31), fill=(226, 150, 150))
im.save(T + 'ch_check.png')
# padded leatherette door: diamond quilting + brass studs
im = Image.new('RGB', (256, 512), (110, 52, 34)); d = ImageDraw.Draw(im)
for k in range(-512, 768, 64):
    d.line((k, 0, k + 512, 512), fill=(78, 34, 22), width=4); d.line((k + 512, 0, k, 512), fill=(78, 34, 22), width=4)
for y in range(0, 513, 64):
    for x in range(0, 257, 64):
        for (ox, oy) in ((0, 0), (32, 32)):
            d.ellipse((x + ox - 7, y + oy - 7, x + ox + 7, y + oy + 7), fill=(212, 170, 70), outline=(120, 90, 30), width=2)
im.save(T + 'ch_door.png')
# bedroom wallpaper (navy with small pattern)
im = Image.new('RGB', (128, 128), (38, 46, 84)); d = ImageDraw.Draw(im)
for y in range(0, 128, 32):
    for x in range(0, 128, 32):
        ox = 16 if (y // 32) % 2 else 0
        d.polygon([(x + ox, y + 6), (x + ox + 6, y + 16), (x + ox, y + 26), (x + ox - 6, y + 16)], fill=(62, 74, 124))
im.save(T + 'ch_wallpaper.png')
# Soviet wall carpet (red with medallion)
im = Image.new('RGB', (512, 384), (150, 30, 34)); d = ImageDraw.Draw(im)
d.rectangle((14, 14, 498, 370), outline=(222, 182, 96), width=10); d.rectangle((40, 40, 472, 344), outline=(40, 30, 60), width=8)
for r_, c in ((130, (40, 30, 60)), (100, (222, 182, 96)), (70, (170, 50, 40)), (40, (40, 90, 110))):
    d.polygon([(256, 192 - r_), (256 + r_ * 1.3, 192), (256, 192 + r_), (256 - r_ * 1.3, 192)], fill=c)
for k in range(12): d.ellipse((60 + k * 34, 52, 76 + k * 34, 68), fill=(222, 182, 96)); d.ellipse((60 + k * 34, 316, 76 + k * 34, 332), fill=(222, 182, 96))
im.save(T + 'ch_carpet.png')
# warm wallpaper for living room (beige stripes)
im = Image.new('RGB', (128, 128), (196, 160, 118)); d = ImageDraw.Draw(im)
for x in range(0, 128, 32): d.rectangle((x, 0, x + 10, 128), fill=(176, 138, 98))
im.save(T + 'ch_wall_warm.png')
# stairwell wall: green lower, whitewash upper
im = Image.new('RGB', (128, 256), (220, 222, 210)); d = ImageDraw.Draw(im)
d.rectangle((0, 120, 128, 256), fill=(70, 120, 96)); d.line((0, 120, 128, 120), fill=(40, 70, 56), width=4)
im.save(T + 'ch_stairwall.png')
# parquet floor
im = Image.new('RGB', (256, 256), (150, 98, 56)); d = ImageDraw.Draw(im)
for j in range(0, 256, 32):
    for i in range(0, 256, 32):
        if (i // 32 + j // 32) % 2: [d.line((i + k, j, i + k, j + 31), fill=(128, 82, 44)) for k in range(0, 32, 8)]
        else: [d.line((i, j + k, i + 31, j + k), fill=(170, 114, 66)) for k in range(0, 32, 8)]
im.save(T + 'ch_parquet.png')
# skies: night (stars + gradient), day (clouds), sunset
def sky(name, top, mid, bot, stars=0, clouds=0, cloudcol=(255, 255, 255), sun=None):
    Wd, Hd = 2048, 1024; im = Image.new('RGB', (Wd, Hd)); px = im.load()
    for y in range(Hd):
        u = y / Hd
        if u < 0.5: c = [top[i] + (mid[i] - top[i]) * (u / 0.5) for i in range(3)]
        else: c = [mid[i] + (bot[i] - mid[i]) * min(1, (u - 0.5) / 0.5) for i in range(3)]
        for x in range(Wd): px[x, y] = tuple(int(v) for v in c)
    d = ImageDraw.Draw(im)
    for _ in range(stars):
        x, y = R.randrange(Wd), R.randrange(int(Hd * 0.48)); r_ = R.choice([1, 1, 1, 2]); b = R.randint(170, 255)
        d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(b, b, min(255, b + 10)))
    lay = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for _ in range(clouds):
        cx, cy = R.randrange(Wd), R.randrange(int(Hd * 0.12), int(Hd * 0.46)); w_ = R.randint(120, 320)
        for k in range(7):
            ox, oy = R.randint(-w_ // 2, w_ // 2), R.randint(-18, 18); rr = R.randint(28, 60)
            dl.ellipse((cx + ox - rr * 1.6, cy + oy - rr * 0.7, cx + ox + rr * 1.6, cy + oy + rr * 0.7), fill=(*cloudcol, 210))
    lay = lay.filter(ImageFilter.GaussianBlur(3)); im = Image.alpha_composite(im.convert('RGBA'), lay)
    if sun:
        dl = ImageDraw.Draw(im); x, y, r_, c = sun; dl.ellipse((x - r_, y - r_, x + r_, y + r_), fill=c)
    im.convert('RGB').save(T + name)
sky('ch_sky_night.png', (8, 12, 34), (22, 32, 70), (40, 46, 84), stars=900, clouds=10, cloudcol=(40, 48, 84))
sky('ch_sky_day.png', (70, 140, 220), (140, 196, 240), (200, 224, 240), clouds=26)
sky('ch_sky_sunset.png', (60, 50, 110), (236, 120, 70), (255, 190, 110), clouds=18, cloudcol=(250, 150, 120), sun=(1400, 470, 40, (255, 230, 150)))
print('ok')
