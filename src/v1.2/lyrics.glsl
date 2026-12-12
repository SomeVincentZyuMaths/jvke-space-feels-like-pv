// -- type.vert
uniform vec2 center, extent, focus;
uniform float depth;
out vec2 uv;
void main() {
    const vec2 corners[4] = vec2[4](vec2(0,0),vec2(1,0),vec2(0,1),vec2(1,1));
    uv = corners[gl_VertexID];
    vec2 fromAxis = center - focus + (uv - .5) * extent;
    const float nearZ = .008, farZ = 12.;
    float zClip = ((farZ + nearZ) * depth - 2. * farZ * nearZ) / (farZ - nearZ);
    gl_Position = vec4(fromAxis / vec2(960., -540.), zClip, depth);
}

// -- type.frag
uniform sampler2D mask;
uniform vec3 ink;
uniform vec2 texel;
uniform vec2 center, extent, focus;
uniform float depth;
uniform float opacity, shutter;
uniform vec2 wordRange;
uniform float wordPhase;
uniform float viewportHeight, headerY;
in vec2 uv;
layout(location=0) out vec4 color;
layout(location=1) out vec4 light;
void main() {
    vec2 glyph=texture(mask,uv).rg;
    if(shutter>.003) {
        vec2 fromAxis = center - focus + (uv - .5) * extent;
        vec2 slip = fromAxis / extent * min(shutter, .32);
        for (int i=1; i<16; ++i) {
            glyph += texture(mask,uv+slip*(float(i)/15.)).rg;
        }
        glyph *= .0625;
    }
    float a=glyph.r;
    vec2 kernel=texel*2.;
    float side=max(max(texture(mask,uv+vec2(kernel.x,0)).r,texture(mask,uv-vec2(kernel.x,0)).r),
                   max(texture(mask,uv+vec2(0,kernel.y)).r,texture(mask,uv-vec2(0,kernel.y)).r));
    float halo=max(0., side-a)*.50*(1.-smoothstep(.005,.05,shutter));
    float alpha=a+halo*(1.-a);
    vec3 premul=ink*a+vec3(.024,.052,.055)*halo*(1.-a);
    vec2 emission = vec2(0.);
    if (wordPhase>=0. && uv.x>=wordRange.x && uv.x<wordRange.y) {
        float line=glyph.g;
        float shadow=texture(mask,uv-texel*vec2(.9,3.2)).g*.32*(1.-smoothstep(.005,.05,shutter));
        float local=(uv.x-wordRange.x)/max(wordRange.y-wordRange.x,.0001);
        float distanceToSweep=abs(local-mix(-.15,1.15,wordPhase));
        float glint=1.-smoothstep(.04,.34,distanceToSweep);
        vec3 warm=mix(vec3(.985,.707,.261),vec3(1.,.932,.663),glint*.90);
        // Let the glow breathe out before the last enlarged strokes cross the lens.
        float envelope=smoothstep(0.,.12,wordPhase)*(1.-smoothstep(.78,1.,wordPhase));
        float radiance=(.17+.83*envelope)*smoothstep(.38,.80,depth);
        float ridge=1.-smoothstep(.008,.14,distanceToSweep);
        emission=vec2(.72+.28*glint,ridge)*radiance;
        float border=max(0.,line-a);
        float shade=shadow*(1.-line);
        alpha=line+shade;
        premul=warm*a+vec3(.145,.105,.045)*border+vec3(.021,.035,.036)*shade;
    }
    float y = 1080. * (1. - gl_FragCoord.y / viewportHeight);
    float visibility = 1. - smoothstep(headerY - 95., headerY + 68., y);
    color=vec4(premul/max(alpha,.0001),alpha*opacity*visibility);
    light=vec4(emission,0.,a*opacity*visibility);
}
