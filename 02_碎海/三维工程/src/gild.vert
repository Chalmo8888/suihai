out vec2 local;
flat out float glow,temperature;
const vec2 corners[6]=vec2[6](vec2(-1.,-1.),vec2(1.,-1.),vec2(1.,1.),vec2(1.,1.),vec2(-1.,1.),vec2(-1.,-1.));
void main(){
    int i=gl_InstanceID;
    float t=float(i);
    vec3 a=hash3(t*.241+.31),b=hash3(t*.181+6.122),c=hash3(t*.643+37.);
    vec2 q=a.xy;
    float alpha=mark(q,1.);
    float age=track(q)-advance()+.041*(b.x-.5);
    float t0=sat((age+.023)/.244);
    vec2 pos=titleOrigin()+(q-.5)*scaleTitle();
    vec2 flow=vec2(-.008-.031*b.z+.017*cos(a.y*37.+sec*3.16),(.173+.129*c.x)*(c.y-.438));
    flow*=.343+.732*b.y;
    pos+=t0*flow+.006*sin(vec2(5.,4.11)*t0+a.z*17.)*t0;
    local=corners[gl_VertexID];
    float r=(.34+1.81*sq(c.z))*res.x/3040.;
    float px=max(r,.718);
    glow=1.39*min(1.,r/px)*alpha*sm(.981,.127,t0)*sm(-.017,.176,t0)*sm(.736,1.061,sec)*
         (.184+.84*sq(sin(8.3*sec+c.x*41.41)))*endFade();
    temperature=a.z;
    vec2 ndc=pos*2.-1.+2.*px*local/res;
    gl_Position=glow>.004?vec4(ndc,.0,1.):vec4(3.,3.,2.,1.);
}
