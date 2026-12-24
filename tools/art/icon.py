"""Compose the home-screen icon from the painted pictures. Usage, from the repository root: python3 tools/art/icon.py"""
from PIL import Image

V = 'versions/exo/'
bg = Image.open('src/art/r0.webp').convert('RGB').crop((24, 1500, 536, 2000)).resize((512, 512), 3)
bunch = Image.open('src/art/balloons.webp').convert('RGBA')
bunch = bunch.resize((bunch.width * 250 // bunch.height, 250), 3)
bg.paste(bunch, (14, 30), bunch)
flip = bunch.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
bg.paste(flip, (498 - flip.width, 30), flip)
chick = Image.open(V + 'mascots/sehun.webp').convert('RGBA')
chick = chick.resize((chick.width * 440 // chick.height, 440), 3)
bg.paste(chick, ((512 - chick.width) // 2, 52), chick)
bg.save(V + 'icon-512.png')
bg.resize((180, 180), 3).save(V + 'icon-180.png')
