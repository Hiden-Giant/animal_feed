# -*- coding: utf-8 -*-
"""
링크 미리보기(OG) 이미지, 파비콘, 모바일용 작은 사진을 만듭니다.

사용법:  python tools/make_images.py     (Pillow 필요: pip install pillow)
- assets/og.jpg            링크를 보낼 때 뜨는 안내 이미지 (1200x630)
- favicon.ico, assets/icon-192.png, assets/apple-touch-icon.png
- assets/img/sm/*.jpg      휴대폰에서 빨리 뜨도록 줄인 사진 (가로 640)
assets/img 의 사진이나 사이트 이름을 바꾼 뒤 다시 실행하세요.
"""
import glob, json, os
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(ROOT, 'data', 'site.json'), encoding='utf-8'))
GREEN, GREEN_DARK, ACCENT, ON_DARK = '#3B6B2F', '#2D5424', '#E0A526', '#E8DCC6'
FONT_BOLD = r'C:\Windows\Fonts\malgunbd.ttf'
FONT_REG = r'C:\Windows\Fonts\malgun.ttf'


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def make_og():
    W, H, split = 1200, 630, 640
    im = Image.new('RGB', (W, H), GREEN)
    photo = Image.open(os.path.join(ROOT, 'assets', 'img', 'danbaekpi.jpg')).convert('RGB')
    im.paste(ImageOps.fit(photo, (W - split, H), centering=(0.5, 0.5)), (split, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([split - 8, 0, split, H], fill=ACCENT)
    x = 64
    d.rounded_rectangle([x, 70, x + 400, 124], radius=27, fill=GREEN_DARK)
    d.text((x + 200, 97), '한우 · 젖소 · TMR 자가배합 농가', font=font(24), fill=ACCENT, anchor='mm')
    d.text((x - 4, 160), S['brand'], font=font(128), fill='#FFFFFF')
    d.text((x, 322), S.get('brandEn', ''), font=font(58), fill=ACCENT)
    d.text((x, 420), S['tagline'], font=font(40), fill='#FFFFFF')
    d.text((x, 482), '단백피 · 대두박 · DDGS · 비트펄프', font=font(28, False), fill=ON_DARK)
    host = S['domain'].split('//')[-1].replace('www.', '')
    d.text((x, 548), host, font=font(28), fill=ON_DARK)
    im.save(os.path.join(ROOT, 'assets', 'og.jpg'), quality=88, optimize=True)


def make_icons():
    n = 512
    full = Image.new('RGB', (n, n), GREEN)                      # 애플 아이콘용 (모서리는 기기가 깎음)
    ImageDraw.Draw(full).text((n / 2, n / 2 - 10), S['brand'][0], font=font(340), fill='#FFFFFF', anchor='mm')
    mask = Image.new('L', (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, n - 1, n - 1], radius=104, fill=255)
    rounded = full.convert('RGBA')
    rounded.putalpha(mask)
    full.resize((180, 180), Image.LANCZOS).save(os.path.join(ROOT, 'assets', 'apple-touch-icon.png'), optimize=True)
    rounded.resize((192, 192), Image.LANCZOS).save(os.path.join(ROOT, 'assets', 'icon-192.png'), optimize=True)
    rounded.save(os.path.join(ROOT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])


def make_small_photos():
    out = os.path.join(ROOT, 'assets', 'img', 'sm')
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(ROOT, 'assets', 'img', '*.jpg')):
        im = Image.open(f).convert('RGB')
        im.thumbnail((640, 640), Image.LANCZOS)
        im.save(os.path.join(out, os.path.basename(f)), quality=76, optimize=True, progressive=True)


if __name__ == '__main__':
    make_og(); make_icons(); make_small_photos()
    print('만들기 완료: assets/og.jpg, favicon.ico, 아이콘 2개, assets/img/sm/')
