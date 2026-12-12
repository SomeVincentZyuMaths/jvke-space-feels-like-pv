"""The fixed music desk and its shared, recording-time playhead."""
from bisect import bisect_right
from functools import lru_cache
import os
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from cinema import sections
from typography import ink_center, smooth


HERE = Path(__file__).resolve().parent
FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows"))/"Fonts"
INK = (245,239,207,255)
SECOND = (213,210,184,255)
MUTED = (182,187,158,255)
BRASS = (249,207,135,255)
PARTS = [(0,"前奏"),(35.8,"第一遍副歌"),(64.8,"第一段主歌"),(88.4,"副歌"),
         (117.5,"第二段主歌"),(140.9,"副歌"),(169.4,"尾奏")]


@lru_cache(maxsize=48)
def face(size, chinese):
    f = ImageFont.truetype(str(FONT_DIR/("NotoSerifSC-VF.ttf" if chinese else "georgia.ttf")),size)
    if chinese:
        f.set_variation_by_axes([560 if size>26 else 640])
    return f


def lettering(draw, pos, value, size, color=INK, chinese=True, anchor="lm"):
    draw.text(pos,value,font=face(size,chinese),fill=color,anchor=anchor)


def imprint():
    img=Image.new("RGBA",(1920,1080))
    d=ImageDraw.Draw(img)
    lettering(d,(68,442),"星夜编曲谱",42)
    lettering(d,(69,1038),"公开钢琴谱",22)
    lettering(d,(206,1038),"PianoBlox · Hard",24,INK,False)
    d.line((440,1027,440,1050),fill=(110,122,95,190),width=1)
    lettering(d,(465,1038),"人声、贝斯、鼓与其余伴奏取自录音分轨分析",21,SECOND)
    lettering(d,(1383,1041),"谱面琴键",18,MUTED,True,"rm")
    return img


class Folio:
    def __init__(self, garden, data):
        self.ctx=garden.ctx
        self.width,self.height=garden.width,garden.height
        self.type=garden.type
        self.brush=garden.brush
        self.duration=float(data["duration"])
        self.windows=data["windows"].copy()
        self.starts=[t for t,_ in PARTS]
        self.score=data["piano"].copy()
        self.shader=sections(HERE/"score.glsl")
        self.shader["score.frag"] = f"#define REGION_COUNT {len(self.windows)}\n" + self.shader["score.frag"]
        self.shader.update(sections(HERE/"reflow.glsl"))
        self.shader["lyric.frag"] = sections(HERE/"lyrics.glsl")["type.frag"]
        self.type.program = self.program("approach.vert","lyric.frag")
        self.type.vao = self.ctx.vertex_array(self.type.program, [])
        self.type.program["viewportHeight"].value = self.height
        for i,(lines,sub,_) in enumerate(self.type.layouts):
            lowest = max(line.y + line.h/2 for line in lines)
            sub.y = lowest + 32.
            self.type.layouts[i]=(lines,sub,ink_center([*lines,sub]))
        self.paper=self.program("screen.vert","score.frag")
        self.paper_vao=self.ctx.vertex_array(self.paper,[])
        self.motion_data=motion=data["motion"].astype("f4")
        self.partial_data=data["partials"].copy()
        self.fps=float(data["fps"])
        bands=data["resonance"].T.copy()
        self.motion=self.ctx.texture((len(motion),1),4,motion.tobytes(),dtype="f4")
        self.partials=self.ctx.texture((len(motion),1),4,self.partial_data.tobytes(),dtype="f4")
        self.bands=self.ctx.texture((bands.shape[1],bands.shape[0]),1,bands.tobytes(),alignment=1)
        self.keys=self.ctx.texture((128,1),1,alignment=1)
        for tex in (self.motion,self.partials,self.bands,self.keys):
            tex.repeat_x=tex.repeat_y=False
            tex.filter=(gl.LINEAR,gl.LINEAR)
        for name,value in dict(brush=1,motion=5,resonance=6,keys=7,partials=8, duration=self.duration,
                               frameRate=float(data["fps"]),nframes=float(len(motion)),
                               pitchCount=float(bands.shape[0]),pitchFirst=float(data["pitch_min"]),
                               beat=float(data["beat"]),phase=float(data["beat_phase"])).items():
            self.paper[name].value=value
        self.paper["regions"].write(self.windows.astype("f4").tobytes())
        marks=[]
        for a,b,p,v in self.score:
            high=p>=60
            y=663.-(p-59.)*97./32 if high else 757.-(p-35.)*70./25
            marks.append((a,b,y,v/127,0 if high else 1))
        for t,row,v in data["drum"]:
            marks.append((t,t+.10,915.+31.*row,v,2+row))
        words=[]
        for c in self.type.cues:
            tokens=c.en.split()
            for i,(word,(a,b)) in enumerate(zip(tokens,c.spans,strict=True)):
                marks.append((a,a+.08,550.,.55,5))
                words.append((a,b,word, i==0 or i==len(tokens)-1))
        marks=np.asarray(marks,"f4")
        self.note_buffer=self.ctx.buffer(marks.tobytes())
        self.event=self.program("event.vert","event.frag")
        self.event["renderWidth"].value=float(self.width)
        events = [(self.note_buffer,"4f 1f /i","note","family")]
        self.event_vao=self.ctx.vertex_array(self.event,events)
        self.strike = self.program("strike.vert", "strike.frag")
        self.strike_vao = self.ctx.vertex_array(self.strike, events)
        self.note_count=len(marks)
        self.label=self.program("label.vert","label.frag")
        self.label["label"].value=3
        self.label_vao=self.ctx.vertex_array(self.label,[])
        self.word_labels=self.set_words(words)
        self.word_starts=[s for s,_,_ in self.word_labels]
        self.note_names={}
        self.position={}
        self.active_keys=np.zeros(128,"u1")
        self.key_start=self.score[:,0]
        self.max_note=float((self.score[:,1]-self.score[:,0]).max())

    def program(self,vertex,fragment):
        palette = self.shader["palette"] if fragment in ("score.frag", "event.frag", "instruments.frag") else ""
        return self.ctx.program(vertex_shader="#version 330 core\n"+self.shader[vertex],
                                fragment_shader="#version 330 core\n"+palette+"\n"+self.shader[fragment])

    def upload(self,image):
        tex=self.ctx.texture(image.size,4,image.tobytes(),alignment=1)
        tex.filter=(gl.LINEAR,gl.LINEAR); tex.repeat_x=tex.repeat_y=False
        return tex

    def print(self,texture,x,y,alpha=1.):
        self.label["rect"].value=(x,y,*texture.size)
        self.label["opacity"].value=alpha
        texture.use(3)
        self.label_vao.render(gl.TRIANGLE_STRIP,vertices=4)

    def stamp(self,value,size,ink):
        font=face(size,False)
        bounds=font.getbbox(value,anchor="lt")
        image=Image.new("RGBA",(bounds[2]-bounds[0]+4,bounds[3]-bounds[1]+4))
        ImageDraw.Draw(image).text((2-bounds[0],2-bounds[1]),value,font=font,fill=ink,anchor="lt")
        return self.upload(image)

    def time_stamp(self,t):
        sec=int(t)
        name=PARTS[bisect_right(self.starts,t)-1][1]
        key=(sec,name)
        if key not in self.position:
            img=Image.new("RGBA",(535,55))
            d=ImageDraw.Draw(img)
            lettering(d,(385,28),name,26,INK,True,"rm")
            d.line((405,17,405,39),fill=(155,181,159,210),width=1)
            lettering(d,(530,28),f"{sec//60:02d}:{sec%60:02d}",26,SECOND,False,"rm")
            self.position[key]=self.upload(img)
        return self.position[key]
