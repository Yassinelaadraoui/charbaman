"""Puts the pictures from render.js where the app and the stores want them, in the size and colour mode they ask for."""
import sys
from PIL import Image

t = sys.argv[1]


def put(name, path, mode, size=None):
    im = Image.open(f'{t}/{name}.png').convert(mode)
    if size:
        im = im.resize((size, size), Image.LANCZOS)
    im.save(path, optimize=True)


put('icon', 'assets/icon.png', 'RGB')  # the App Store wants square corners and no transparency
put('icon', 'store/ios/app-icon-1024.png', 'RGB')
put('icon', 'store/android/play-icon-512.png', 'RGBA', 512)
put('foreground', 'assets/android-icon-foreground.png', 'RGBA')
put('background', 'assets/android-icon-background.png', 'RGB')
put('monochrome', 'assets/android-icon-monochrome.png', 'RGBA')
put('mark', 'assets/splash-icon.png', 'RGBA')
put('mark', 'assets/favicon.png', 'RGBA', 48)
put('mark', 'store/logo/logo-mark-1024.png', 'RGBA')
for n in ('stacked', 'horizontal', 'wordmark'):
    put(n, f'store/logo/logo-{n}.png', 'RGBA')
put('feature', 'store/android/feature-graphic.png', 'RGB')
