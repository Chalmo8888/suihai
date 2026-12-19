#version 450
uniform vec2 res;
uniform vec3 origin;
uniform mat3 rot;
uniform float lens,d_f,aperture,time;
out vec3 light;
out float depth;
out vec2 ray;
out float width;
float rand(float n){return fract(sin(n)*12723.6831);}
vec3 hash(float p){
 vec3 p3=fract(vec3(p)*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);return fract((p3.xxy+p3.yzz)*p3.zyx);
}
void main(){
 int id=gl_VertexID/6;
 int ix=gl_VertexID%6;
 int j=(ix==3?2:(ix==4?1:(ix==5?3:ix)));
 vec2 offset=vec2(j%2,j/2)*2.-1.;
 vec3 u=hash(float(id)),w=hash(float(id+55581));
 vec3 p=mix(vec3(-4.8,-2.02,.1),vec3(4.5,7.31,6.64),u);
 p+=.084*vec3(cos(1.88*time+41.*w.y),sin(time*.64+u.y*37.),sin(time*.491+w.y*31.))+
    vec3(.024,-.014,-.017)*time;
 vec3 v=transpose(rot)*(p-origin);
 depth=length(v);
 float z=-v.z;
 vec2 coord=vec2(v.x,-v.y)*lens/36./max(z,.0001);
 float amp=w.x*w.x*w.x*w.x;
 float h=mix(.00023,.00161,amp);
 float coc=lens*lens*.001*abs(z-d_f)/(36.*aperture*max(.08,z)*(d_f-lens*.001))*.5;
 float f=h*lens/36./max(z,.11);
 float rad=min(.024,sqrt(f*f+coc*coc+.56/(res.x*res.x)));
 vec2 q=p.xz+vec2(-.687,.574)*(10.-p.y);
 float l=smoothstep(-10.,-8.,q.x)*(1.-smoothstep(-.19,.73,q.x))*smoothstep(3.41,4.,q.y)*(1.-smoothstep(9.86,10.61,q.y));
 vec2 g=abs(fract((q-vec2(.4,3.99))/vec2(2.6,1.2))-.5);
 float sparkle=.75+.25*sin(63.1*w.z+3.*time);
 float intensity=(.10+l*(1.-smoothstep(.35,.47,g.x))*(1.-smoothstep(.37,.47,g.y)))*sparkle*mix(.41,6.1,w.z);
 intensity*=smoothstep(.5,1.31,z)*min(1.,f*f/(rad*rad));
 light=mix(vec3(.56,.722,.89),vec3(1.,.617,.256),.53+l*.47)*intensity;
 width=min(.43,.47/(rad*res.x)+.113);
 ray=offset;
 coord+=offset*rad*vec2(1.07,1.);
 coord.y*=res.x/res.y;
 if(z<.4||intensity<.00061)coord=vec2(-1.42);
 gl_Position=vec4(coord*2.,0.,1.);
}
