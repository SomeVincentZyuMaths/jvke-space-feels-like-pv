// -- night.frag
in vec2 uv;
out vec4 color;
uniform sampler2D coverArt, grain;
uniform float moment, energy, bloom;
const vec3 gold = vec3(1., .818, .462);
const vec3 pale = vec3(.822,.927,.794);

float randomAt(vec2 p) {
    return texture(grain, (p+.5)/256.).r;
}

vec3 dust(vec2 pos, float spacing, float drift) {
    vec2 p = (pos + vec2(moment*drift, moment*drift*.38)) / spacing;
    vec2 cell = floor(p);
    float r = randomAt(cell);
    vec2 offset = vec2(r,randomAt(cell+vec2(33.,124.)));
    vec2 d = (fract(p)-mix(vec2(.14),vec2(.86), offset))*spacing;
    float halo = exp(-dot(d,d)/14.);
    float star = exp(-dot(d,d)/(.4+1.9*r*r));
    float glow = .64+.36*cos(.9*moment+offset.y*123.);
    return mix(pale,gold,r)*(.1*halo+star)*glow*(.22+.78*r);
}

void main(){
    vec2 p = vec2(uv.x,1.-uv.y)*vec2(1920.,1080.);
    float t=moment;
    vec2 center = vec2(960.,247.);
    float intro = 1.-smoothstep(32.5,35.9,t);
    // Slow camera travel through the original sleeve. No tiled edges.
    float width=2060.+97.*sin(.079*t-.5)+100.*(1.-intro);
    vec2 pan = vec2(27.*sin(t*.16), 86.*sin(t*.08-.82)+42.*sin(t*.151));
    vec2 coord=(p-vec2(960.,540.)+pan)/width+vec2(.5,.409);
    vec3 branch=texture(coverArt,coord).rgb;
    float radial=length((p-center)/vec2(780.,350.));
    float shade = mix(.115+.055*intro,1.04,smoothstep(.58,1.20,radial));
    shade*=1.-.52*smoothstep(290.,616.,p.y);
    vec3 base=vec3(.008,.015,.020)+vec3(.01,.058,.055)*exp(-radial*radial*1.1);
    vec3 ink=base+branch*shade*(.91+.14*energy);
    vec2 stars=p-vec2(3.*sin(.12*t),7.*cos(.107*t));
    ink += (dust(stars,93.,1.32)+.49*dust(stars,60.,-.62))*(1.-.74*smoothstep(280.,570.,p.y));
    float luminous=smoothstep(.42,.95,branch.r);
    ink += luminous*gold*shade*(.045+.16*bloom);
    if(intro>0. && p.y<520.) {
        vec2 d=p-center;
        float angle=-.14+.09*sin(t*.097);
        vec2 q=mat2(cos(angle),-sin(angle),sin(angle),cos(angle))*d;
        vec2 radii=vec2(627.+36.*sin(.068*t),163.);
        float orbit=length(q/radii);
        float edge=abs(orbit-1.)/max(fwidth(orbit),.00001);
        float progress=t*.195-1.9;
        vec2 satellite=radii*vec2(cos(progress),sin(progress));
        float sd=length(q-satellite);
        float star=exp(-sd*sd/9.)+.22*exp(-sd*sd/115.);
        ink+=intro*gold*(star+.23*(1.-smoothstep(.1,1.1,edge))*(.75+.25*sin(q.x*.013)));
    }
    color=vec4(ink,1.);
}
