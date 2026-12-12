"""Render the album painting, score and type into a shared linear timeline."""
from pathlib import Path
import moderngl as gl
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def sections(path):
    blocks = {}
    for line in path.read_text(encoding="utf8").splitlines():
        if line.startswith("// -- "):
            name = line[6:].strip()
            blocks[name] = []
        elif blocks:
            blocks[name].append(line)
    return {name: "\n".join(rows) for name, rows in blocks.items()}


class Renderer:
    def __init__(self, width, height, data, source):
        from typography import Typography, load_cues
        from instruments import InstrumentDesk

        self.width, self.height = width, height
        ctx = self.ctx = gl.create_standalone_context(require=330)
        print(ctx.info["GL_RENDERER"], flush=True)
        self.art = ctx.texture((width, height), 4)
        self.art_fbo = ctx.framebuffer(self.art)
        # The second attachment stores only the sung strokes and their moving glint.
        self.word_light = ctx.texture((width, height), 2)
        self.word_light.repeat_x = self.word_light.repeat_y = False
        self.light_fbo = ctx.framebuffer(self.word_light)
        self.lyric_target = ctx.framebuffer([self.art, self.word_light])
        self.out = ctx.simple_framebuffer((width, height), components=4)
        root = HERE.parents[1]
        with Image.open(root/"cover/space.jpg") as cover:
            self.cover = ctx.texture(cover.size, 3, cover.convert("RGB").tobytes(), alignment=1)
        self.cover.build_mipmaps()
        self.cover.repeat_x = self.cover.repeat_y = False
        noise = np.random.default_rng(2084320592).integers(0,256,(256,256),dtype="u1")
        self.grain = ctx.texture((256,256), 1, noise.tobytes())
        self.grain.filter = (gl.NEAREST,gl.NEAREST)
        tooth = Image.fromarray(noise).point(lambda v: 128 + (v-128)*.32)
        tooth = tooth.resize((450,450), Image.Resampling.BICUBIC)
        self.brush = ctx.texture(tooth.size,1,tooth.tobytes(),alignment=1)
        self.duration = float(data["duration"])
        cues = load_cues(root/"lyric",self.duration)
        self.type = Typography(ctx, cues)
        self.type = InstrumentDesk(self, data, source)
        self.type.shader.update(sections(HERE/"night.glsl"))
        self.sky = self.type.program("screen.vert","night.frag")
        self.finish = self.type.program("screen.vert","film.frag")
        self.sky_vao = ctx.vertex_array(self.sky,[])
        self.finish_vao = ctx.vertex_array(self.finish,[])
        self.sky["coverArt"].value = 0
        self.sky["grain"].value = 2
        self.finish["frame"].value = 0
        self.finish["grain"].value = 2
        self.finish["wordLight"].value = 4
        print(f"{len(cues)} lines, {len(self.type.word_labels)} words, {len(self.type.score)} notes", flush=True)

    def render(self, t):
        ctx = self.ctx
        self.light_fbo.use()
        self.light_fbo.clear()
        self.art_fbo.use()
        ctx.disable(gl.BLEND)
        self.cover.use(0)
        self.grain.use(2)
        bands = self.type.spectrum.at(t)
        self.sky["moment"].value = t
        self.sky["energy"].value = float(bands[:30].mean())
        self.sky["bloom"].value = float(bands[65:124].mean())
        self.sky_vao.render(vertices=3)
        ctx.enable(gl.BLEND)
        ctx.blend_func = (gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
        self.type.render(t, self.duration)
        ctx.disable(gl.BLEND)
        self.out.use()
        self.word_light.build_mipmaps(max_level=4)
        self.word_light.use(4)
        self.art.use(0)
        self.grain.use(2)
        self.finish["moment"].value = t
        self.finish_vao.render(vertices=3)
        return self.out.read(components=3,alignment=1)
