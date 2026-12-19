in vec2 vUV;
layout(location=0) out vec4 color;
uniform vec2 res;
uniform sampler2D img;
uniform vec3 origin;
uniform mat3 rot;
uniform float lens,time,d_f,aperture;
float sq(float a){return a*a;}
float hash(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float rays(vec3 p){
 vec2 q=p.xz+vec2(-.687,.574)*(10.-p.y);
 float bay=smoothstep(-10.1,-9.67,q.x)*(1.-smoothstep(-.15,.52,q.x))*smoothstep(3.45,4.,q.y)*(1.-smoothstep(10.06,10.58,q.y));
 vec2 g=abs(fract((q-vec2(.4,3.99))/vec2(2.6,1.2))-.5);
 vec2 lat=abs(fract((q-vec2(.4,3.99))/vec2(1.3,1.2))-.5);
 return bay*(.023+.977*(1.-smoothstep(.36,.481,g.x))*(1.-smoothstep(.383,.49,g.y))*(1.-.74*smoothstep(.385,.49,lat.x))*(1.-.38*smoothstep(.17,.3,lat.x)));
}
void main(){
 vec4 raw=textureLod(img,vUV,0.);
 vec3 li=max(vec3(0.),raw.rgb);
 float dist=raw.w*20.;
 vec2 p=(vUV-.5)*vec2(36.,-36.*res.y/res.x)/lens;
 vec3 rd=rot*normalize(vec3(p,-1.));
 float seed=hash(gl_FragCoord.xy);
 float max_d=min(dist,16.);
 float s=0.;
 float haze=0.;
 // Integrate only the illuminated air along the camera ray
 const int N=72;
 for(int i=0;i<N;i++){
    float t=(float(i)+.37+.25*seed)*max_d/float(N);
    vec3 pos=origin+rd*t;
    float density=(1.-smoothstep(9.85,10.42,pos.y))*smoothstep(-2.4,1.3,pos.y);
    float edge=rays(pos);
    float near=1.-smoothstep(-1.,-.06,-pos.y);
    s+=density*edge*(.31+.69*near);
    haze+=density;
 }
 float lamp=s*max_d/float(N);
 float d=haze*max_d/float(N);
 vec3 f=vec3(.009,.022,.029)*(1.-exp(-.14*d));
 float hg=1./pow(1.29-.88*dot(rd,normalize(vec3(-.687,1.,.574))),1.5);
 vec3 amb=f+vec3(.0065,.00249,.00092)*lamp*hg*hg*.78;
 vec3 rgb=li*exp(-.017*d)+amb;
 color=vec4(rgb,dist);
}
