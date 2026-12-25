from PIL import Image, ImageDraw, ImageFont
R, K, W, G = (242,54,40), (24,19,12), (255,255,255), (214,204,194)

def F(size, name='Anton-Regular'): return ImageFont.truetype(f'fonts/{name}.ttf', size)
def up(s): return s.replace('i', 'İ').replace('ı', 'I').upper()

def fit(d, xy, text, size, fill, width, name='Anton-Regular', anchor='lm'):
    while F(size, name).getlength(text) > width and size > 20: size -= 2
    d.text(xy, text, font=F(size, name), fill=fill, anchor=anchor)

def ball(d, x, y, r):
    d.ellipse([x-r, y-r, x+r, y+r], fill=W)
    d.regular_polygon((x, y, r*.4), 5, fill=K)
    for dx, dy in ((0,-.8), (.76,-.25), (.47,.65), (-.47,.65), (-.76,-.25)):
        d.line([x, y, x+dx*r, y+dy*r], fill=K, width=max(2, r//12))
        d.ellipse([x+dx*r-r*.17, y+dy*r-r*.17, x+dx*r+r*.17, y+dy*r+r*.17], fill=K)

def render(path, tag, line1, line2, sub, score=None):
    im = Image.new('RGB', (1080, 1350), K); d = ImageDraw.Draw(im)
    for y in range(240, 860, 155): d.rectangle([0, y, 1080, y+77], fill=(36,28,18))
    d.line([(-160,860), (270,240), (810,240), (1240,860)], fill=(105,84,66), width=4)
    if score:
        d.rounded_rectangle([90, 320, 990, 650], 30, fill=K, outline=W, width=4)
        fit(d, (540, 485), score, 220, W, 800, anchor='mm'); ball(d, 540, 220, 48)
    else:
        for x in range(250, 851, 50): d.line([(x,250), (540+(x-540)*.8, 500)], fill=(150,135,122), width=2)
        for y in range(250, 501, 42): d.line([(260,y), (820,y)], fill=(150,135,122), width=2)
        d.line([(240,640), (240,235), (840,235), (840,640)], fill=W, width=15, joint='curve')
        ball(d, 690, 345, 65)
    d.polygon([(0,852), (1080,792), (1080,1350), (0,1350)], fill=R)
    d.polygon([(0,874), (1080,814), (1080,1350), (0,1350)], fill=K)
    d.rectangle([56, 834, 112+F(46).getlength(tag), 916], fill=R, outline=W, width=4)
    d.text((84, 876), tag, font=F(46), fill=W, anchor='lm')
    fit(d, (56, 1010), up(line1), 108, W, 968)
    fit(d, (56, 1141), up(line2), 108, W, 968)
    fit(d, (58, 1254), sub, 34, G, 968, 'Poppins-Medium')
    d.ellipse([56, 52, 128, 124], outline=R, width=14); d.ellipse([56, 108, 128, 180], outline=R, width=14)
    ball(d, 120, 62, 24)
    d.text((150, 90), 'HABER', font=F(56), fill=W, anchor='lm')
    d.text((152, 148), 'FUTBOL', font=F(36), fill=R, anchor='lm')
    d.rectangle([0, 0, 1079, 1349], outline=K, width=22)
    d.rectangle([22, 22, 1057, 1327], outline=R, width=6)
    im.save(path, quality=95, subsampling=0)
