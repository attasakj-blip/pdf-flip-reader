"""App Store screenshots: puts a caption above each real app screen.

Usage: make_app_store.py RAW_DIR OUT_DIR DEVICE [LANG]
  RAW_DIR  shots made by tools/store_screens_test.dart for that device
  DEVICE   iphone (6.3 inch, 1206x2622) or ipad (13 inch, 2064x2752)
Fonts come from FONTS_DIR (Kanit-SemiBold.ttf, NotoSans-Regular.ttf).
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAW, OUT, DEVICE = sys.argv[1], sys.argv[2], sys.argv[3]
LANG = sys.argv[4] if len(sys.argv) > 4 else 'en'
F = os.environ.get('FONTS_DIR', '/home/claude/fonts') + '/'
os.makedirs(OUT, exist_ok=True)

# Portrait size in pixels; landscape shots swap it.
SIZES = {'iphone': (1206, 2622), 'ipad': (2064, 2752)}
PW, PH = SIZES[DEVICE]

CAPTIONS = {
    'en': [('Turn pages like a real book', 'Pages curl under your finger, in two-page view'),
           ('Or read one page at a time', 'Swipe left for next, right to go back'),
           ('Double-tap to jump to any page', 'Type a page number and press Enter'),
           ('Open any PDF on your device', 'Picks up where you left off'),
           ('Page-turn sounds', 'Choose a sound, turn it off, set the volume')],
    'th': [('พลิกหน้าเหมือนหนังสือจริง', 'หน้ากระดาษม้วนตามปลายนิ้ว แสดงแบบหน้าคู่ได้'),
           ('อ่านแบบหน้าเดี่ยวก็ได้', 'ปัดซ้ายไปหน้าถัดไป ปัดขวาย้อนกลับ'),
           ('เคาะสองครั้ง ไปหน้าที่ต้องการ', 'พิมพ์เลขหน้าแล้วกด Enter'),
           ('เลือกไฟล์ PDF จากเครื่อง', 'จำหน้าที่อ่านค้างไว้ให้อัตโนมัติ'),
           ('เสียงพลิกหน้า', 'เลือกเสียง เปิดปิด และปรับความดังได้')],
}
BOLD = 'Kanit-SemiBold.ttf'
REG = 'Sarabun-Regular.ttf' if LANG == 'th' else 'NotoSans-Regular.ttf'
BG_T, BG_B = (52, 30, 112), (14, 10, 40)  # Pagelume night indigo


def font(name, size):
    return ImageFont.truetype(F + name, size, layout_engine=ImageFont.Layout.RAQM)


def fit(text, name, size, maxw):
    f = font(name, size)
    while f.getlength(text) > maxw and size > 20:
        size -= 2
        f = font(name, size)
    return f


def gradient(w, h):
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line((0, y, w, y), fill=tuple(int(BG_T[i] + (BG_B[i] - BG_T[i]) * t) for i in range(3)))
    return im


def rounded(im, r):
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0], im.size[1]), r, fill=255)
    out = Image.new('RGBA', im.size)
    out.paste(im, (0, 0), mask)
    return out


def drop(canvas, im, xy, r, blur):
    sh = Image.new('RGBA', (im.size[0] + blur * 4, im.size[1] + blur * 4), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        (blur * 2, blur * 2, blur * 2 + im.size[0], blur * 2 + im.size[1]), r, fill=(0, 0, 0, 160))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.paste(sh, (xy[0] - blur * 2, xy[1] - blur * 2 + blur // 2), sh)
    canvas.paste(im, xy, im)


def compose(raw, title, sub, out, landscape):
    W, H = (PH, PW) if landscape else (PW, PH)
    c = gradient(W, H).convert('RGBA')
    d = ImageDraw.Draw(c)
    unit = min(W, H) / 1320  # scale text and margins to the canvas
    top = int((0.25 if landscape else 0.16) * H) if DEVICE == 'iphone' else int(0.21 * H if landscape else 0.17 * H)
    d.text((W / 2, top * 0.40), title, font=fit(title, BOLD, int(96 * unit), W - 160 * unit), fill='#FFF3E0', anchor='mm')
    d.text((W / 2, top * 0.72), sub, font=fit(sub, REG, int(54 * unit), W - 160 * unit), fill='#FFCC80', anchor='mm')
    sc = Image.open(os.path.join(RAW, raw)).convert('RGB')
    margin = int(60 * unit)
    boxw, boxh = W - 2 * margin, H - top - margin
    s = min(boxw / sc.width, boxh / sc.height)
    w, h = int(sc.width * s), int(sc.height * s)
    r = int(56 * unit)
    drop(c, rounded(sc.resize((w, h), Image.LANCZOS), r), ((W - w) // 2, top + (boxh - h) // 2), r, int(36 * unit))
    c.convert('RGB').save(os.path.join(OUT, out))


C = CAPTIONS.get(LANG, CAPTIONS['en'])
SHOTS = [('shot1_two_page_flip.png', True), ('shot2_single_page_flip.png', False),
         ('shot3_goto_page.png', True), ('shot4_file_chooser.png', False), ('shot5_sounds.png', False)]
for i, (raw, land) in enumerate(SHOTS):
    compose(raw, *C[i], f'{DEVICE}_{i + 1}.png', land)
print('done', DEVICE, LANG)
