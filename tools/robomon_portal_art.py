"""Shared one-metatile pixel art for the upright, four-mark realm portal."""
from PIL import Image, ImageDraw

def draw_portal(canvas, body, accent, pulse=False):
    mask = Image.new('1', (16, 16))
    for y in range(16):
        for x in range(16):
            cx = 7.5 + (7.5-y)*0.12
            if ((x-cx)/6)**2 + ((y-7.5)/8)**2 <= 1:
                mask.putpixel((x,y), 1)
    canvas.paste(body,(0,0,16,16),mask)
    marks=Image.new('1',(16,16)); d=ImageDraw.Draw(marks)
    d.line([(6,4),(9,2)],fill=1,width=2)
    d.ellipse((8,1,10,3),fill=1)
    d.ellipse((10,5,12,10),fill=1)
    if pulse:d.point((10,5),fill=0)
    d.line([(4,7),(6,10)],fill=1,width=2)
    d.ellipse((4,9,6,11),fill=1)
    d.ellipse((5,13,9,14),fill=1)
    for y in range(16):
        for x in range(16):
            if mask.getpixel((x,y)) and marks.getpixel((x,y)):
                canvas.putpixel((x,y),accent)
    return canvas
