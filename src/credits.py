"""Title lockup and credits in the palette of the original cover."""
from PIL import Image, ImageDraw, ImageFont
from folio import FONT_DIR, INK, BRASS, SECOND, lettering


def title_art():
    image = Image.new("RGBA",(1510,400))
    d = ImageDraw.Draw(image)
    lettering(d,(755,89),"J   V   K   E",42,BRASS,False,"mm")
    italic = ImageFont.truetype(str(FONT_DIR/"georgiai.ttf"),174)
    d.text((755,214),"space",font=italic,anchor="mm",fill=INK)
    lettering(d,(497,226),"this is what",66,INK,False,"rm")
    lettering(d,(1013,226),"feels like",66,INK,False,"lm")
    return image


def source_card():
    image = Image.new("RGBA",(1920,1080),(5,13,15,188))
    d = ImageDraw.Draw(image)
    d.rectangle((128,108,1792,972), fill=(9,23,23,236),outline=(139,146,116,216),width=2)
    lettering(d,(230,210),"J V K E",41,BRASS,False)
    lettering(d,(230,309),"this is what space feels like",81,INK,False)
    d.line((232,403,1687,403),fill=(149,160,136,220),width=2)
    for i,(caption,content) in enumerate([
        ("作曲","ZVC / Jake Lawson"),
        ("中文译词","伤感咩吖"),
        ("网易云音乐","https://music.163.com/song?id=2084320592"),
        ("Apple Music","https://music.apple.com/us/song/1707404623"),
        ("钢琴改编谱","PianoBlox Sheets  ·  Hard"),
        ("谱面页面","https://pianoblox.com/sheets/this-is-what-space-feels-like-jvke"),
        ("逐音文件","https://pianoblox.com/generated/songs/this-is-what-space-feels-like-jvke/hard.json"),
    ]):
        y = 478 + 61*i
        lettering(d,(232,y),caption,28,BRASS,caption!="Apple Music")
        lettering(d,(495,y),content,27 if i>1 else 31,SECOND,i==1)
    return image
