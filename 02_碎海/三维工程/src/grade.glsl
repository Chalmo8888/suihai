in vec2 vUV;
out vec4 col;
uniform vec2 res;
uniform sampler2D img;
uniform float ev,halation,fade,grain,frame,sepia,stage,submerged;
uniform int mode;
float sat(float x){return clamp(x,0.,1.);}
float lum(vec3 x){return dot(x,vec3(.2126,.7152,.0722));}
vec3 positive(vec3 x){return max(x,vec3(0.));}
float rand(vec2 p){
 vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
 q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);
}
vec3 source(vec2 p,float l){
 return clamp(textureLod(img,p,l).rgb,0.,180.);
}
vec3 zone(vec2 p,float l){
 vec2 d=exp2(l)*.589/res;
 return .25*(source(p+d,l)+source(p-d,l)+source(p+vec2(d.x,-d.y),l)+source(p-vec2(d.x,-d.y),l));
}
vec3 aces(vec3 x){
 // wide gamut shoulder, gently lower saturation near white
 vec3 y=x*(2.39*x+.071)/(x*(2.21*x+.66)+.216);
 float yl=lum(y);
 return positive(mix(y,vec3(yl),.085+.20*smoothstep(.57,1.06,yl)));
}
void main(){
 vec2 uv=vUV;
 vec2 c=(vUV-.5)*vec2(1.,.70);
 float r2=dot(c,c);
 vec2 shift=c*r2*.00189;
 vec3 src=source(uv,0.);
 src.r=source(uv+shift,0.).r;
 src.b=source(uv-shift,0.).b;
 float lod=clamp(log2(res.x/1920.),-1.,1.12);
 vec3 g0=zone(uv,1.8+lod),g1=zone(uv,3.6+lod),g2=zone(uv,5.4+lod),g3=zone(uv,min(7.7,7.0+lod));
 vec3 bloom=g0*.171+g1*.25+g2*.352+g3*.227;
 float y=lum(src);
 vec3 spill=(g0*.57+g1*.43);
 vec3 light=positive(spill-.71)*vec3(.026,.006,.002);
 vec3 bloomColor=positive(bloom)*.092+positive(bloom-.63)*.036;
 src+=clamp((src-g0)*.13,vec3(-.013),vec3(.082));
 src=positive(src)*(1.-halation*.074)+halation*(bloomColor+light);
 float indoor=mode==0?1.:stage;
 src*=exp2(ev)*exp(-r2*mix(1.02,1.34,indoor));
 if(mode==1){
   vec3 stageLight=src;
   float y=lum(src);
   src*=mix(vec3(.417,.612,.648),vec3(1.052,1.017,.966),smoothstep(.017,.477,y));
   src.r+=.021*y;
   src*=.996;
   src+=vec3(.001,.0017,.0021)*(.51-.48*smoothstep(.01,.08,y));
   if(indoor>0.)src=mix(src,stageLight,indoor);
 }
 if(indoor>0.){
   vec3 base=src;
   float l=lum(src);
   float amt=1.-smoothstep(.004,.25,l);
   src=mix(src,src*vec3(.70,.95,1.125)+vec3(.00015,.0018,.00257),amt*.84);
   src*=vec3(1.068,1.013,.969);
   src=mix(base,src,indoor);
 }
 if(mode==3){
   vec3 ocean=src;
   float l=lum(src);
   float gold=smoothstep(.233,1.021,l);
   vec3 soft=mix(vec3(.77,.921,1.027),vec3(1.071,1.009,.937),smoothstep(.053,.42,l));
   src*=soft;
   src+=positive(src-bloom*.31)*.049;
   src*=mix(vec3(1.),vec3(1.044,.94,.89),gold*.53);
   if(submerged>0.)src=mix(src,ocean,submerged);
 }
 vec3 y0=aces(src);
 float v=lum(y0);
 vec3 film=mix(vec3(v),y0,1.04);
 film=pow(positive(film),vec3(.457));
 float L=lum(film);
 if(indoor>0.){
    vec3 base=film;
    film=mix(film,film*vec3(1.045,.989,.938),smoothstep(.62,.97,L)*.65);
    film=film*1.019-.012+vec3(.009,.013,.02)*(1.-smoothstep(.05,.33,L));
    film=mix(base,film,indoor);
 }
 if(mode==3){
    vec3 plain=film;
    float tone=smoothstep(.054,.76,L);
    float amber=smoothstep(.211,.923,L)*.62;
    film=film*(1.081-.033*L)-.029;
    film+=vec3(.007,.019,.028)*(1.-tone);
    film+=vec3(.014,.002,-.003)*amber;
    if(submerged>0.)film=mix(film,plain,submerged);
 }
 float nz=rand(gl_FragCoord.xy+frame*vec2(.17,17.1))+rand(gl_FragCoord.xy+frame*11.15+4721.)-1.;
 film+=grain*nz*(.0058+.0102*(1.-abs(L-.45)*1.8));
 col=vec4(clamp(film*fade,0.,1.),1.);
}
