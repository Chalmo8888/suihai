#version 450 core
layout(location=0) in vec4 place; // pair of UVs, birth, type
layout(location=1) in vec4 motion;
uniform float t;
uniform vec2 size;
out vec4 state;
out vec4 light;
out vec4 motionLine;
const float pi=3.14159265;
float random(float n){return fract(87.2314*fract(4511.413*n));}
void main(){
 float age=t-place.z;
 float k=place.w;
 float j=motion.w;
 float z=motion.z;
 bool star=k<0.;
 float r=random(j+1.16);
 float spin=random(j+2.17);
 bool spray=k>.847;
 float life=star?.211+.119*j:(spray?.83+.523*j:.281+.481*j);
 if(age<0.||age>life){
    gl_Position=vec4(3.5,0.,0.,1.);
    gl_PointSize=1.; state=light=motionLine=vec4(0.);return;
 }
 vec2 home=(place.xy-.5)*vec2(.748,.374)+vec2(-.0016,.00135);
 // Deflect each flake by a pair of vortices above the paper. Integrate
 // downward acceleration and a quadratic approximation to air resistance.
 float u=age/life;
 float friction=1.-exp(-age*(2.7+r*2.6));
 vec2 force=vec2(.032,-.064)+vec2(.051*r,.051*spin);
 vec2 wave=vec2(sin(15.*home.y+3.2*t),cos(18.*home.x+3.46*t));
 vec2 velocity=motion.xy*vec2(.091,.108);
 vec2 drift=velocity*friction+(.169*wave*age+.89*force*age)*age;
 float height=z*friction*.57;
 float occlusion=1./(1.-height);
 vec2 pos=star?home:(home+drift)*occlusion;
 vec2 uv=pos*vec2(.5,1.)+.5;
 gl_Position=vec4(uv*2.-1.,.0,1.);
 float turn=(11.+17.*j)*age+13.1*r;
 float blink=.5+.5*sin(turn);
 float spot=pow(blink,6.);
 float f=star?smoothstep(.0,.26,u)*smoothstep(1.,.19,u):
                     smoothstep(.0,.092,u)*smoothstep(1.,.193,u);
 float shimmer=star?f:(.43+.57*spot)*f*(.73+.71*spin);
 float radius=(.54+j*.32+r*r*.76+((spray&&r>.474)?.681:.0))*occlusion;
 float bokeh=abs(height)*6.4*max(.0,k);
 float filmScale=size.y/800.;
 float actual=max(.72,radius*filmScale);
 float blur=filmScale*sqrt(radius*radius+bokeh*bokeh);
 float w=star?(62.+32.*spin)*filmScale:max(3.1,5.*blur+1.81*actual);
 vec2 v1=velocity*((2.7+r*2.6)*(1.-friction))+.332*wave*age+1.78*force*age;
 vec2 trail=v1*size.y*.0105;
 if(!star)w+=min(15.*filmScale,length(trail)*1.4);
 gl_PointSize=w;
 state=vec4(star?-1.:1.,spin*3.162+turn*.48,blur,w);
 vec3 warm=mix(vec3(1.,.287,.055),vec3(1.,.873,.443),r*.43+spot*.57);
 if(star)warm=vec3(1.,.774,.41);
 float conserve=min(1.,pow(actual/max(.86,blur),1.39));
 light=vec4(warm,star?shimmer*(.97+1.41*spin):shimmer*conserve*(.52+.962*spot));
 motionLine=vec4(trail,filmScale,.46+.48*spin);
}
