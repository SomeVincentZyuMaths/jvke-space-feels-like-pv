// -- instruments.frag
in vec2 uv;
uniform sampler2D engraved, bandLevels, paperGrain;
uniform vec4 rows[8];
uniform vec4 plot; // left, right, baseline, maximum bar height
uniform float scoreOpacity, beatCount, scoreBottom;
out vec4 color;

const vec3 ink = vec3(.955,.901,.748);
const vec3 slate = vec3(.669,.691,.555);
const vec3 brass = vec3(.956,.663,.25);

float box(vec2 p, vec2 halfSize, float radius) {
    vec2 q = abs(p) - halfSize + radius;
    return length(max(q,0.)) + min(max(q.x,q.y),0.) - radius;
}
float cover(float distance, float aa) { return 1. - smoothstep(-aa,aa,distance); }
float segment(vec2 p, vec2 a, vec2 b) {
    vec2 ab = b-a;
    return length(p-a-ab*clamp(dot(p-a,ab)/dot(ab,ab),0.,1.));
}
void stroke(inout vec3 c, vec2 p, vec2 a, vec2 b, float width, vec3 pigment, float aa) {
    c = mix(c,pigment,cover(segment(p,a,b)-width,aa));
}

vec4 chart(vec2 p, float aa) {
    float tooth = texture(paperGrain,p/438.+vec2(.27,.61)).r-.5;
    float fiber = texture(paperGrain,p/98.+vec2(.31,.17)).r-.5;
    vec3 c = paperAt(p.x,tooth,fiber);
    float alpha = .78*mix(.85,1.,smoothstep(0.,86.,min(p.x,1920.-p.x)));
    float above = plot.z-p.y;
    if (p.x >= 67. && p.x <= 1851.)
        c = mix(c,slate,.64*cover(abs(p.y-scoreBottom-1.)-.55,aa));
    if (p.x < plot.x || p.x >= plot.y) return vec4(c,alpha);
    c = mix(c,leaf,.065*exp(-abs(above)/59.));
    c = mix(c,slate,.48*cover(abs(above)-.52,aa));
    if (above < -aa || above > plot.w+6.) return vec4(c,alpha);

    int n = textureSize(bandLevels,0).x;
    float width = (plot.y-plot.x)/float(n);
    float along = (p.x-plot.x)/width;
    int band = int(floor(along));
    float value = texelFetch(bandLevels,ivec2(band,0),0).r;
    float h = value*plot.w;
    float x = (fract(along)-.5)*width;
    float halfBar = width*.447;
    float live = smoothstep(.50,3.7,h);
    if (live <= 0. || above > h+12.) return vec4(c,alpha);
    float body = box(vec2(x,above-h*.5),vec2(halfBar,h*.5),min(1.65,h*.5));
    float bandPos = along/float(n);
    float wash = .70*clamp(above/plot.w,0.,1.) + .30*clamp(above/max(h,1.),0.,1.);
    // A deep olive foot changes into pale flowers, then blush at the treble end.
    vec3 mid = mix(vec3(.49,.593,.351),vec3(.805,.650,.381),smoothstep(.07,.66,bandPos));
    mid = mix(mid,vec3(.737,.447,.407),smoothstep(.56,.96,bandPos));
    vec3 tip = mix(leaf,petal,smoothstep(.02,.53,bandPos));
    tip = mix(tip,mix(petal,bud,.64),smoothstep(.60,.95,bandPos));
    vec3 pigment = mix(stem,mid,smoothstep(-.20,.55,wash));
    pigment = mix(pigment,tip,smoothstep(.46,1.05,wash));
    pigment += tooth*.18 + fiber*.105 + .035*(.5-x/width);
    c = mix(c,pigment,live*cover(body,aa));

    float light = cover(abs(above-h+1.)-1.35,aa)*live*cover(abs(x)-halfBar+.15,aa);
    c = mix(c,mix(tip,petal,.56),light);
    float glint = smoothstep(.47,.97,value)*exp(-abs(above-h)/4.4);
    c += petal*.14*glint;
    alpha = mix(alpha, .96, live*max(cover(body,aa),light));
    return vec4(c,alpha);
}

void lamps(inout vec3 c, vec2 p, float aa) {
    const vec3 core = vec3(1.,.991,.875);
    for(int i=0;i<4;i++) {
        vec2 v = p-vec2(43.+17.*float(i),1.);
        float radius = length(v);
        float edge = i==0 ? (abs(v.x)+abs(v.y))*.7071-4.5 : radius-4.25;
        float age = mod(beatCount-float(i),4.);
        float flash = exp(-5.6*age);
        float ember = exp(-2.65*age);
        float accent = i==0 ? 1. : .74;
        vec3 tint = i==0 ? pollen : mix(pollen,petal,.36);
        c = mix(c,slate,.90*cover(edge,aa));
        c = mix(c,bark,cover(edge+1.25,aa));
        c = mix(c,tint,cover(edge-.85*flash,aa)*smoothstep(.035,.32,ember));
        c = mix(c,core,cover(edge+1.1,aa)*sqrt(flash));
        // Tight warm bloom, a short vertical glint and a fine horizontal flare.
        vec2 q = abs(v);
        float halo = exp(-dot(v,v)/155.);
        float rays = exp(-q.x*.074-q.y*.95)+.91*exp(-q.y*.113-q.x*1.16);
        float spark = exp(-abs(q.x-q.y)*1.55-radius*.19);
        rays *= 1.-smoothstep(15.,23.,radius);
        c += tint*(.56*ember*halo+flash*(1.6*rays+.65*spark))*accent;
    }
}

void metronome(inout vec3 c, vec2 p, float aa) {
    // Local origin at the centre of the engraved instrument.
    p /= 1.13;
    vec2 pivot = vec2(0.,13.);
    float phase = fract(beatCount);
    float click = exp(-10.*phase);
    float angle = -.62*cos(3.14159265*beatCount);
    vec2 arm = vec2(sin(angle),-cos(angle)), normal = vec2(-arm.y,arm.x);
    float shellWidth = mix(7.,19.,clamp((p.y+18.)/35.,0.,1.));
    float shell = max(abs(p.x)-shellWidth,max(-18.-p.y,p.y-17.));
    c = mix(c,ink,cover(shell-.35,aa));
    c = mix(c,mix(vec3(.079,.14,.124),vec3(.197,.262,.216),clamp((p.y+18.)/36.,0.,1.)),
            cover(shell+1.45,aa));
    stroke(c,p,vec2(-18.,19.),vec2(18.,19.),1.2,ink,aa);
    stroke(c,p,vec2(0.,-13.),vec2(0.,6.),.65,slate,aa);
    for(int k=-1;k<=1;k+=2) {
        vec2 tip = pivot+vec2(float(k)*sin(.62),-cos(.62))*39.;
        stroke(c,p,tip-vec2(float(k)*1.8,1.6),tip+vec2(float(k)*1.8,-1.6),.85,slate,aa);
        float struck = step(0.,float(k)*(-cos(3.14159265*floor(beatCount))));
        c = mix(c,brass,.35*click*struck*exp(-dot(p-tip,p-tip)/13.));
    }
    stroke(c,p,pivot,pivot+arm*35.5,1.55,ink,aa);
    stroke(c,p,pivot+arm*4.,pivot+arm*34.5,.57,vec3(.84,.691,.441),aa);
    vec2 offset = p-(pivot+arm*25.);
    float weight = box(vec2(dot(offset,normal),dot(offset,arm)),vec2(3.8,4.3),.85);
    c = mix(c,ink,cover(weight-.8,aa));
    c = mix(c,mix(brass,vec3(.93,.763,.479),click*.55),cover(weight+.3,aa));
    c = mix(c,ink,cover(length(p-pivot)-3.6,aa));
    c = mix(c,vec3(.82,.675,.451),cover(length(p-pivot)-1.65,aa));
}

void main() {
    vec2 p = vec2(uv.x*1920.,(1.-uv.y)*1080.);
    float aa = max(.55,fwidth(p.y)*.55);
    if (p.y >= scoreBottom && p.y < 1005.) {
        color = chart(p,aa);
    } else {
        float sy = p.y, reveal = 1.;
        if (p.y < rows[0].x) {
            float headerTop = rows[0].x-105.;
            sy = p.y<headerTop ? p.y*372./headerTop : 477.+p.y-rows[0].x;
        } else if (p.y < scoreBottom) {
            for(int i=0;i<8;i++) {
                vec4 row = rows[i];
                if(row.y>.001 && p.y>=row.x && p.y<row.x+row.y) {
                    sy = row.z+(p.y-row.x)*row.w/row.y;
                    reveal = smoothstep(.10,.68,row.y/row.w);
                    break;
                }
            }
        }
        float v = 1.-sy/1080.;
        color = texture(engraved,vec2(uv.x,v));
        if(reveal<1.) color.rgb = mix(texture(engraved,vec2(.027,v)).rgb,color.rgb,reveal);
        vec2 local = p-vec2(467.,rows[0].x-32.);
        if(abs(local.x)<=30. && abs(local.y)<33.) metronome(color.rgb,local,aa);
        if(local.x>=19. && local.x<=118. && abs(local.y)<25.) lamps(color.rgb,local,aa);
        float pigment = smoothstep(.08,.53,dot(color.rgb,vec3(.21,.72,.07)));
        color.a *= mix(.9,1.06,pigment);
    }
    color.a *= scoreOpacity;
}
