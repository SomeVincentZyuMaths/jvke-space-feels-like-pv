// -- approach.vert
uniform vec2 center, extent, focus;
uniform float depth, verticalOffset;
out vec2 uv;
void main() {
    const vec2 corners[4] = vec2[4](vec2(0,0), vec2(1,0), vec2(0,1), vec2(1,1));
    uv = corners[gl_VertexID];
    vec2 axis = center - focus + (uv - .5) * extent;
    float z = (12.008 * depth - .192) / 11.992;
    vec2 screenCenter = vec2(0., .645 - verticalOffset / 540.);
    gl_Position = vec4(axis * vec2(.91/960., -.91/540.) + screenCenter * depth, z, depth);
}

// -- film.frag
in vec2 uv;
uniform sampler2D frame, grain, wordLight;
uniform float moment;
out vec4 color;

// Blur in screen space so a word can glow past its line box or word boundary.
vec2 softLight(vec2 q, float level) {
    vec2 stepUV = exp2(level)/vec2(textureSize(wordLight,0));
    vec2 light = vec2(0.);
    for(int y=-1;y<=1;y++) {
        for(int x=-1;x<=1;x++) {
            float weight = (x==0 ? .5 : .25)*(y==0 ? .5 : .25);
            light += weight*textureLod(wordLight,q+vec2(x,y)*stepUV,level).rg;
        }
    }
    return light;
}

vec3 lyricGlow(vec2 q) {
    vec2 nearLight = softLight(q,2.);
    vec2 haze = softLight(q,4.);
    vec3 glow = vec3(1.,.605,.186)*(.57*nearLight.r+.45*haze.r);
    glow += vec3(1.,.765,.375)*(.26*nearLight.g+.24*haze.g);
    return glow;
}

void main() {
    vec2 q = vec2(uv.x, 1. - uv.y);
    vec3 rgb = texture(frame, q).rgb;
    if(q.y>.5) rgb += (1.-rgb)*lyricGlow(q);
    ivec2 cell = ivec2(gl_FragCoord.xy) + ivec2(17, 37) * int(floor(moment * 18.));
    float g = texelFetch(grain, cell & ivec2(255), 0).r - .5;
    rgb *= 1. - .052 * smoothstep(.27, .68, length((q - .5) * vec2(1., .72)));
    rgb += g * .013;
    // Hold the printed sources at full contrast when playback stops.
    float fadeIn = smoothstep(0., 1.25, moment + .045);
    color = vec4(mix(vec3(.008, .014, .015), rgb, fadeIn), 1.);
}
