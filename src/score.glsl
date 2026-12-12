// -- screen.vert
out vec2 uv;
void main() {
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=p; gl_Position=vec4(2.*p-1.,0.,1.);
}

// -- score.frag
in vec2 uv;
uniform sampler2D brush, motion, resonance, keys, partials;
uniform float moment, duration, frameRate, nframes, pitchFirst, pitchCount, beat, phase;
uniform vec2 regions[REGION_COUNT];
out vec4 color;
const float left=272., right=1824., hit=704., speed=174.;
const vec3 ink=vec3(.78,.83,.72), grid=vec3(.47,.59,.53), gold=vec3(.997,.734,.343);
const vec3 voice=vec3(.414,.865,.782), bass=vec3(.58,.74,.843);

float line(float d,float width){return 1.-smoothstep(width,width+.9,abs(d));}
float inBox(vec2 p,vec2 a,vec2 b){return step(a.x,p.x)*step(p.x,b.x)*step(a.y,p.y)*step(p.y,b.y);}
float scoreHere(float t){
    float s=0.;
    for(int i=0;i<REGION_COUNT;i++) s=max(s,step(regions[i].x,t)*(1.-step(regions[i].y,t)));
    return s;
}
float timeUV(float t){return clamp((t*frameRate+.5)/nframes,0.,1.);}
float spectral(float t,float midi){
    return texture(resonance,vec2(timeUV(t),(midi-pitchFirst+.5)/pitchCount)).r;
}
float pitchAt(float y,float top,float bottom,float low,float high){
    return mix(high,low,(y-top)/(bottom-top));
}
float octaves(float midi,float heightPerPitch){
    return line((fract(midi/12.+.5)-.5)*12.*heightPerPitch,.28);
}
void blend(inout vec3 base,vec3 pigment,float alpha){base=mix(base,pigment,clamp(alpha,0.,1.));}
float keyOn(int pitch){return texelFetch(keys,ivec2(clamp(pitch,0,127),0),0).r;}
void keyboard(inout vec3 base,vec2 p) {
    vec2 q=p-vec2(1404.,1027.);
    if(q.x<0.||q.x>=420.||q.y<0.||q.y>29.)return;
    float coord=q.x/12.;
    int w=int(floor(coord)), k=w%7;
    const int naturals[7]=int[7](0,2,4,5,7,9,11);
    int midi=36+12*(w/7)+naturals[k];
    base=mix(vec3(.54,.63,.58),gold,keyOn(midi)*.9);
    blend(base,grid,.55*line(min(fract(coord),1.-fract(coord))*12.,.25));
    blend(base,grid,.68*max(line(q.y,.4),line(q.y-28.,.4)));
    int before=int(floor(coord+.5))-1;
    if(before>=0 && before<34 && q.y<17.){
        int bk=before%7;
        if(bk!=2 && bk!=6 && abs(coord-float(before+1))<.285){
            int note=36+12*(before/7)+naturals[bk]+1;
            base=mix(vec3(.042,.081,.079),gold,keyOn(note));
        }
    }
}

void main(){
    vec2 p=vec2(uv.x*1920.,(1.-uv.y)*1080.);
    float tooth=texture(brush,p/438.+vec2(.27,.61)).r-.5;
    float fiber=texture(brush,p/98.+vec2(.31,.17)).r-.5;
    float edge=397.+5.*sin(p.x*.0041)+3.*sin(p.x*.013-.9)+tooth*25.;
    float sheet=smoothstep(edge-26.,edge+27.,p.y);
    float center=1.-smoothstep(.25,1.,length((p-vec2(947.,255.))/vec2(1050.,440.)));
    vec3 paper=mix(vec3(.018,.052,.057),vec3(.052,.094,.087),.43+.28*sin(p.x*.0015));
    paper+=vec3(.15,.13,.11)*tooth+vec3(.058)*fiber;
    vec3 c=mix(vec3(.009,.013,.022),paper,sheet);
    float a=mix(.015+.09*center,.86,sheet);
    float margin=min(p.x,1920.-p.x);
    a*=mix(.85,1.,smoothstep(0.,86.,margin)*sheet+(1.-sheet));
    if(p.y>=430. && p.y<=1065.){
        if(p.x>=67. && p.x<=1851.){
            blend(c,ink,.64*line(p.y-476.,.48));
            blend(c,ink,.50*line(p.y-1005.,.50));
            const float divides[5]=float[5](554.,676.,768.,831.,898.);
            for(int i=0;i<5;i++)blend(c,grid,.36*line(p.y-divides[i],.32));
        }
        bool area=inBox(p,vec2(left,479.),vec2(right,993.))>.5;
        if(area){
            float t=moment+(p.x-hit)/speed;
            float valid=step(0.,t)*step(t,duration);
            float barTime=(t-phase)/beat;
            float beatDx=abs(fract(barTime+.5)-.5)*beat*speed;
            float barDx=abs(fract(barTime*.25+.5)-.5)*4.*beat*speed;
            blend(c,grid,.19*line(beatDx,.23)+.21*line(barDx,.58));
            float fixedSource=scoreHere(t);
            bool upper=p.y>=559. && p.y<=670.;
            bool lower=p.y>=682. && p.y<=762.;
            bool residual=p.y>=836. && p.y<=893.;
            if(upper||lower||residual){
                float midi=upper?pitchAt(p.y,566.,663.,59.,91.):
                    lower?pitchAt(p.y,687.,757.,35.,60.):pitchAt(p.y,838.,891.,38.,89.);
                if(!residual)blend(c,grid,.27*octaves(midi,upper?3.03:2.8));
                if((!bool(fixedSource)||residual) && valid>.5){
                    float e=spectral(t,midi);
                    // Measured partials retain their soft width and amplitude.
                    float core=1.-smoothstep(.06,.51,abs(fract(midi+.5)-.5));
                    float timed=.5+.5*exp(-abs(p.x-hit)/120.);
                    vec3 tone=residual?vec3(.546,.694,.725):vec3(.711,.841,.679);
                    blend(c,tone,pow(e,.72)*(.58+.45*core)*(.87+.13*timed));
                    if(!residual){
                        vec4 tracked=texture(partials,vec2(timeUV(t),.5));
                        vec4 ahead=texture(partials,vec2(timeUV(t+.5/frameRate),.5));
                        float note=upper?tracked.x:tracked.z, amount=upper?tracked.y:tracked.w;
                        float next=upper?ahead.x:ahead.z;
                        if(amount>.115 && abs(next-note)<1.1){
                            float stroke=line((midi-note)*(upper?3.03:2.8),.58+amount*.86);
                            blend(c,mix(tone,gold,.7*exp(-abs(p.x-hit)/10.)),stroke*sqrt(amount)*.92);
                        }
                    }
                }
            }
            bool vocal=p.y>=481. && p.y<=549.;
            bool low=p.y>=773. && p.y<=825.;
            if(vocal||low){
                float top=vocal?483.:776., bottom=vocal?529.:822.;
                float lo=vocal?44.:25., hi=vocal?84.:62.;
                float m=pitchAt(p.y,top,bottom,lo,hi);
                blend(c,grid,.24*octaves(m,(bottom-top)/(hi-lo)));
                vec4 s=texture(motion,vec2(timeUV(t),.5));
                vec4 before=texture(motion,vec2(timeUV(t-.5/frameRate),.5));
                vec4 after=texture(motion,vec2(timeUV(t+.5/frameRate),.5));
                float n=vocal?s.x:s.z, strength=vocal?s.y:s.w;
                float v0=vocal?before.x:before.z,v1=vocal?after.x:after.z;
                if(valid>.5 && n>lo-2. && strength>.15 && abs(v1-v0)<8.){
                    float cy=mix(bottom,top,clamp((n-lo)/(hi-lo),0.,1.));
                    float dy=abs(p.y-cy);
                    float thickness=vocal?1.15+1.2*strength:1.1+2.8*strength;
                    float stroke=1.-smoothstep(thickness,thickness+1.,dy);
                    float tip=1.-smoothstep(3.,19.,abs(p.x-hit));
                    blend(c,mix(vocal?voice:bass,gold,tip),stroke*(.50+.5*strength));
                }
            }
            if(p.y>900.){
                for(int k=0;k<3;k++)blend(c,grid,.32*line(p.y-(915.+float(k)*31.),.3));
            }
            float glow=exp(-abs(p.x-hit)/6.5);
            blend(c,gold,.12*glow);
            blend(c,gold,.81*line(p.x-hit,.62));
            if(t<0.||t>duration)blend(c,paper,.50);
        }
        if(abs(p.x-hit)<6. && p.y>=469. && p.y<478.)
            blend(c,gold,step(abs(p.x-hit),(478.-p.y)*.7));
        keyboard(c,p);
    }
    color=vec4(c,a);
}

// -- event.vert
in vec4 note;
in float family;
uniform float moment;
out vec2 local;
flat out float widthPx, weight, active, past;
flat out int kind;
void main(){
    const vec2 corners[4]=vec2[4](vec2(0,0),vec2(1,0),vec2(0,1),vec2(1,1));
    vec2 corner=corners[gl_VertexID];
    kind=int(family+.5); weight=note.w;
    widthPx=kind<2?max(2.,(note.y-note.x)*174.):0.;
    local=vec2(mix(-9.,widthPx+9.,corner.x),mix(-10.,10.,corner.y));
    vec2 p=vec2(704.+(note.x-moment)*174.,note.z)+local;
    active=kind<2?step(note.x,moment)*(1.-step(note.y,moment)):
        step(note.x,moment)*(1.-smoothstep(0.,.14,moment-note.x));
    past=step(note.y,moment);
    gl_Position=vec4(p.x/960.-1.,1.-p.y/540.,0.,1.);
}
// -- event.frag
in vec2 local;
flat in float widthPx, weight, active, past;
flat in int kind;
uniform float renderWidth;
out vec4 color;
float stripe(float d,float r){return 1.-smoothstep(r,r+.85,d);}
void main(){
    float x=gl_FragCoord.x*1920./renderWidth;
    if(x<272.||x>1824.)discard;
    vec3 pigment=kind==0?vec3(.966,.877,.62):kind==1?vec3(.567,.867,.69):
        kind==2?vec3(.967,.758,.443):kind==3?vec3(.95,.665,.626):vec3(.522,.824,.768);
    pigment=mix(pigment,vec3(.41,.50,.46),.47*past);
    pigment=mix(pigment,vec3(1.,.674,.215),active);
    float coverage;
    if(kind<2){
        float tail=length(vec2(local.x-clamp(local.x,0.,widthPx),local.y));
        float nib=length((local-vec2(.6,0.))*vec2(.88,1.02));
        coverage=max(stripe(tail,.8+weight*1.20+.34*active),stripe(nib,2.5+.85*weight+.55*active));
    }else if(kind==5){
        coverage=stripe(abs(local.x),.55)*stripe(abs(local.y+1.),2.3);
        pigment=mix(vec3(.50,.63,.57),vec3(.94,.69,.32),active);
    }else{
        float r=2.8+weight*2.8+active;
        if(kind==2)coverage=stripe(length(local),r);
        else if(kind==3){
            coverage=stripe(abs(abs(local.x)+abs(local.y)-r),1.14);
            if(active>.1)coverage=max(coverage,.50*stripe(abs(local.x)+abs(local.y),r));
        }else{
            float diag=min(abs(local.x-local.y*.77),abs(local.x+local.y*.77))*.79;
            coverage=stripe(diag,.8)*stripe(length(local),r+.50);
        }
    }
    if(coverage<=.005)discard;
    color=vec4(pigment,coverage*(.78+.22*weight));
}

// -- label.vert
uniform vec4 rect;
out vec2 uv;
void main(){
    const vec2 corners[4]=vec2[4](vec2(0,0),vec2(1,0),vec2(0,1),vec2(1,1));
    uv=corners[gl_VertexID]; vec2 p=rect.xy+uv*rect.zw;
    gl_Position=vec4(p.x/960.-1.,1.-p.y/540.,0.,1.);
}
// -- label.frag
in vec2 uv;
uniform sampler2D label;
uniform float opacity;
out vec4 color;
void main(){color=texture(label,uv);color.a*=opacity;}
