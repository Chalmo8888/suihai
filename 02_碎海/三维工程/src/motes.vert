layout(std430,binding=6) readonly buffer Tree {vec4 twig[];};
out vec2 offset;
flat out float hot;
flat out float hue;
const vec2 corners[6]=vec2[6](vec2(-1.,-1.),vec2(1.,-1.),vec2(1.,1.),vec2(1.,1.),vec2(-1.,1.),vec2(-1.,-1.));
void main(){
    int i=gl_InstanceID;
    float k=float(i);
    vec3 a=hash3(k+31.347),b=hash3(k*1.752+812.17),c=hash3(k*.373+95.617);
    float glint=.39+.61*sin(tm*1.627+b.y*61.23);
    glint=.017+pow(sat(glint),11.);
    float t=tm*.433;
    vec3 p=(a-vec3(.5,.5,.0))*vec3(32.,51.,9.61)+vec3(.0,3.76,.223);
    p+=vec3(-1.33*t+.46*sin(1.31*t+21.*c.x),.37*cos(1.67*t+41.7*c.y),.54*sin(t*1.119+b.y*12.31))+
        vec3(18.,.0,.0);
    float size=.0027+.00712*c.z;
    float br=glint*(.13+1.717*b.z)*sm(.023,.441,p.z);
    br*=shot==29?.39:1.;
    if(shot==26 && i<854){
       vec4 pt=twig[i];
       p=pt.xyz;
       float x=dot(p,vec3(.77,.217,.31));
       float gust=.721+.34*sin(tm*.971+x*.171)+.243*sin(tm*1.73-.314*x);
       float ripple=.46*sin(2.13*tm+1.673*x)+.16*sin(4.21*tm+8.1*x+p.y*4.);
       vec2 wave=vec2(-1.,-.26)*(gust+ripple);
       p+=vec3(wave*pt.w,pt.w*(.511*ripple-.319*gust))*wind;
       float d=max(.0,unit*6.-b.x*13.842-.761);
       p+=d*vec3(-.173-b.z*.529,-.13-.43*c.x,-1.526*d+.051);
       br=(.014+pow(sat(.157+.843*sin(tm*2.941+c.z*28.14)),13.))*(.14+2.317*a.x);
       br*=sm(1.236,.179,d);
       size=.006+.0163*a.y;
    }
    if(shot==25)br*=.27;
    if(shot==24)br*=sm(.271,.61,unit);
    vec4 clip=project(p);
    offset=corners[gl_VertexID];
    float pix=size*zoom*res.y/max(clip.w,.03);
    float radius=clamp(pix,.721,8.*res.y/960.);
    hot=br*sq(min(1.,pix/radius))*sm(.61,2.73,clip.w)*sm(43.,12.,clip.w);
    hue=a.x;
    clip.xy+=3.4*radius*offset*clip.w/res;
    gl_Position=hot>.007?clip:vec4(-3.,-3.,3.,1.);
}
