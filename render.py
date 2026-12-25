"""8HABER FUTBOL - original editorial artwork. No external image downloads."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from io import BytesIO
import math

W, H = 1080, 1350
BG = (12, 18, 27)
INK = (246, 247, 244)
MUTED = (177, 191, 199)
RED = (255, 68, 66)
MINT = (98, 226, 183)
BASE = Path(__file__).resolve().parent

def font(size, bold=False):
    local = ['Poppins-Bold.ttf', 'Anton-Regular.ttf'] if bold else ['Poppins-Medium.ttf']
    for name in local:
        p = BASE / 'fonts' / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    names = ['Poppins_700Bold.ttf', 'Inter_700Bold.ttf'] if bold else ['Poppins_400Regular.ttf', 'Inter_400Regular.ttf']
    for name in names:
        for folder in ['poppins', 'inter']:
            p = Path('/usr/share/fonts/truetype/artifacts') / folder / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf', size)

def clean(s):
    return ' '.join(str(s or '').split())

def wrap(text, f, width):
    lines, line = [], ''
    for word in clean(text).split():
        if f.getlength(word) > width:
            if line:
                lines.append(line)
                line = ''
            part = ''
            for ch in word:
                if part and f.getlength(part + ch) > width:
                    lines.append(part)
                    part = ''
                part += ch
            line = part
            continue
        cand = f'{line} {word}'.strip()
        if f.getlength(cand) <= width:
            line = cand
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

def block(d, text, x, y, width, height, max_size, min_size, color, bold=False, align='left'):
    text = clean(text)
    if not text:
        return y
    for size in range(max_size, min_size - 1, -2):
        f = font(size, bold)
        lines = wrap(text, f, width)
        leading = int(size * 1.20)
        if len(lines) * leading <= height:
            break
    else:
        f = font(min_size, bold)
        leading = int(min_size * 1.20)
        lines = wrap(text, f, width)
    if len(lines) * leading > height:
        raise ValueError('Text does not fit the artwork')
    for i, line in enumerate(lines):
        px = x if align == 'left' else x + width / 2
        d.text((px, y + i * leading), line, font=f, fill=color,
               anchor='lt' if align == 'left' else 'mt')
    return y + len(lines) * leading

def mark(d, x, y, s, color):
    # Two interlocked angular bands, an original 8 monogram.
    a = [(0, 14), (49, 0), (81, 20), (81, 41), (47, 57),
         (81, 71), (81, 94), (31, 111), (0, 91), (0, 69),
         (33, 52), (0, 37)]
    points = [(x + int(px*s), y + int(py*s)) for px, py in a]
    d.polygon(points, fill=color)
    for hole in [[(18,19),(48,11),(63,24),(63,31),(32,44),(18,31)],
                 [(18,77),(48,63),(63,76),(63,84),(32,99),(18,87)]]:
        d.polygon([(x+int(px*s), y+int(py*s)) for px,py in hole], fill=BG)

def background(accent):
    im = Image.new('RGB', (W,H), BG)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y/H
        d.line((0,y,W,y), fill=(int(12+7*t), int(18+8*t), int(27+12*t)))
    # Graphic pitch traces, not a photograph or depiction of the reported event.
    for k in range(8):
        shift = k*82
        d.line((590+shift, 170, 1030+shift, 620), fill=(30,43,54), width=2)
    d.arc((670, 125, 1210, 665), 95, 275, fill=(39,57,66), width=3)
    d.arc((735, 190, 1145, 600), 95, 275, fill=(31,46,55), width=3)
    d.polygon([(906,173),(1080,121),(1080,198),(947,238)], fill=accent)
    d.polygon([(980,235),(1080,205),(1080,223),(1000,253)], fill=accent)
    return im, ImageDraw.Draw(im)

def photo_panel(im, d, photo_bytes, y0, y1):
    with Image.open(BytesIO(photo_bytes)) as raw:
        pic = ImageOps.exif_transpose(raw).convert('RGB')
        w, h = 952, y1-y0
        # Portrait images keep their whole composition; wide images fill the frame.
        if pic.width/pic.height < 1.15:
            pic = ImageOps.contain(pic, (w,h), Image.Resampling.LANCZOS)
            d.rounded_rectangle((64,y0,1016,y1), radius=12, fill=(23,34,44))
            im.paste(pic, (64+(w-pic.width)//2, y0+(h-pic.height)//2))
        else:
            pic = ImageOps.fit(pic, (w,h), Image.Resampling.LANCZOS, centering=(.5,.4))
            im.paste(pic, (64,y0))
    d.rectangle((64,y1-42,284,y1),fill=BG)
    d.text((78,y1-21),'ARŞİV FOTOĞRAFI',font=font(21,True),fill=INK,anchor='lm')

def render(path, tag, line1, line2='', sub='', score=None, source='', headline=None,
           photo_bytes=None, photo_credit='', visual_subject=None):
    accent = MINT if score else RED
    im, d = background(accent)
    mark(d, 64, 52, .90, RED)
    d.text((155,55), 'HABER', font=font(52,True), fill=INK, anchor='lt')
    d.text((158,120), 'FUTBOL', font=font(24,True), fill=MUTED, anchor='lt')
    d.line((64,183,1016,183), fill=(58,73,85), width=2)
    category = clean(tag).upper()
    d.rounded_rectangle((64,214,64+int(font(29,True).getlength(category))+42,274),
                        radius=8, fill=accent)
    d.text((85,244),category,font=font(29,True),fill=BG,anchor='lm')
    if photo_bytes:
        photo_panel(im,d,photo_bytes,302,690 if not score else 620)
        if score:
            block(d, sub,64,652,952,65,35,24,MUTED,align='center')
            block(d,line1,64,727,952,105,52,32,INK,True,'center')
            block(d,score,64,835,952,130,110,65,accent,True,'center')
            block(d,line2,64,980,952,100,52,32,INK,True,'center')
        else:
            title=clean(headline or (clean(line1)+' '+clean(line2)))
            d.rectangle((64,725,74,800),fill=accent)
            end=block(d,title,92,722,924,276,76,37,INK,True)
            divider=max(end+14,970)
            d.line((92,divider,1016,divider),fill=(54,72,84),width=2)
            block(d,sub,92,divider+20,924,1152-(divider+20),34,22,MUTED)
    elif score:
        block(d, sub, 64, 339, 952, 100, 42, 28, MUTED, align='center')
        d.rounded_rectangle((64,465,1016,1030),radius=24,fill=(23,34,44),
                            outline=(53,75,82),width=2)
        block(d,line1,112,513,856,125,68,35,INK,True,'center')
        block(d,score,112,670,856,170,145,65,accent,True,'center')
        block(d,line2,112,873,856,125,68,35,INK,True,'center')
    else:
        title = clean(headline or (clean(line1)+' '+clean(line2)))
        d.rectangle((64,347,76,462),fill=accent)
        y = block(d,title,100,345,916,560,104,50,INK,True)
        sep = min(max(y+35,790),930)
        d.line((100,sep,1016,sep),fill=(54,72,84),width=2)
        block(d,sub,100,sep+36,916,1140-(sep+36),40,25,MUTED)
    d.line((64,1190,1016,1190),fill=(58,73,85),width=2)
    if photo_credit:
        block(d, photo_credit,64,1208,952,66,23,17,INK,True)
        block(d, ('Haber kaynağı: '+source) if source else '',64,1280,952,52,22,16,MUTED)
    else:
        d.text((64,1227),'8HABER FUTBOL',font=font(28,True),fill=INK,anchor='lt')
        block(d, ('Kaynak: '+source) if source else '',64,1272,952,53,24,15,MUTED)
    im.save(path, quality=93, subsampling=0)
