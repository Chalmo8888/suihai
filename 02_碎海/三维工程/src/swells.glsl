uniform sampler2D d0,n0,d1,n1,d2,n2,d3,n3;
uniform vec4 period;
uniform vec4 sw[8];
uniform vec2 phase[8];
vec2 fftUV(vec2 v,float l,ivec2 size){return v/l+.5/vec2(size);}
vec3 displacement(vec2 uv,out vec3 dx,out vec3 dy){
 vec3 off=vec3(0.);
 dx=vec3(1.,0.,0.);
 dy=vec3(0.,1.,0.);
 for(int i=0;i<8;i++){
   vec4 a=sw[i];
   float p=dot(a.xy,uv)*a.z+phase[i].x-tm*sqrt(a.z*9.81);
   float A=a.w*ag.x;
   float s=sin(p),c=cos(p);
   off+=A*vec3(-a.xy*phase[i].y*s,c);
   vec3 deriv=-A*a.z*vec3(a.xy*phase[i].y*c,s);
   dx+=deriv*a.x;
   dy+=deriv*a.y;
 }
 return off;
}
// Forward, transverse and divergent components of the displaced water are
// coupled in the Fourier solution. The slopes light real waves in the same
// sunset reflection as the rest of the sea. No emissive trail.
uniform sampler2D shipWave;
uniform vec4 wakeCourse;
float kelvin(vec2 xy,vec2 ahead,vec2 side,float scale,out vec2 slope){
 slope=vec2(0.);
 if(wakeCourse.w>.0){
    // The solved field is carried by the current and does not yaw with
    // the paper model. The distant troughs remain where they were shed.
    vec2 A=wakeCourse.xy,B=vec2(-A.y,A.x);
    vec2 coord=vec2(-dot(xy,A),dot(xy,B))/wakeCourse.z;
    float u=coord.x,v=coord.y;
    if(u<-.94 || u>6.87 || abs(v)>1.991)return .0;
    float a=max(.0,u);
    float stern=sm(.074,1.511,u);
    float quiet=sm(-.916,-.468,u)*sm(6.27,1.863,u)*sm(1.985,1.46,abs(v));
    vec2 W=(xy+boat.xy)/wakeCourse.z;
    vec3 small=textureLod(foam,W*.183+vec2(-.007,.013)*tm,.93).rgb;
    // Only the small short-wave refraction comes from this detail field.
    // The displaced vertices and the normal derive from the same response.
    float crossflow=.014*sin(3.95*W.y-5.31*W.x-.958*tm)+.016*sin(2.36*W.x+3.24*W.y+.471*tm);
    float fronts=.018*sin(6.14*W.x+2.36*W.y-.471*tm)+.022*cos(W.x-4.44*W.y+.681*tm);
    coord+=stern*(vec2(fronts,crossflow)+.031*(small.rb-.47));
    vec2 dims=vec2(textureSize(shipWave,0));
    vec2 uv=(coord+vec2(1.,2.))*vec2(.125,.25)+.5/dims;
    vec4 z=textureLod(shipWave,uv,.0);
    float packetStrength=sm(.146,.79,.73*small.b+.31*small.g+.048);
    float weight=quiet*(.967+stern*(.519*(packetStrength-.421)));
    slope=weight*(A*z.g-B*z.b);
    float along=-dot(xy,ahead)/scale;
    float beam=dot(xy,side)/scale;
    float hull=sm(-.33,.11,along)*exp(-sq(beam/(.083+.081*a))-sq((a-.319)/1.152));
    float wave=.014*(sin(57.14*along+5.18*tm+4.37*beam)+.43*sin(67.3*along-13.7*beam+3.97*tm));
    slope+=hull*(ahead*wave+side*.0093*cos(53.7*beam+7.19*along+4.11*tm+2.73*small.g));
    return weight*z.x*wakeCourse.z;
 }
 float u=-dot(xy,ahead)/scale;
 float v=dot(xy,side)/scale;
 if(u<-.84 || u>6.8 || abs(v)>1.98)return 0.;
 float a=max(.0,u);
 float wake=sm(.01,1.09,u);
 float quiet=sm(-.81,-.438,u)*sm(5.81,2.17,u)*sm(1.94,1.31,abs(v));
 vec2 W=(xy+boat.xy)/scale;
 // A pressure wave cannot rotate rigidly with a turning bow. The older
 // wake remembers the direction of travel and drifts across the swell.
 if(shot>=30)v+=a*wake*dot(normalize(vec2(3.201,11.187)),side);
 float drift=.027*sin(4.18*W.y-3.8*W.x-.717*tm)+.037*sin(W.x*2.636+W.y*1.744+.419*tm);
 vec4 chop=textureLod(foam,W*.213+vec2(-.012,.009)*tm,.94);
 float eddy=.114*(chop.r-.51)+.043*(chop.g-.281);
 float bend=.033*sin(8.44*W.x+3.148*W.y-.482*tm)+.037*cos(2.187*W.x-3.34*W.y+.768*tm);
 v+=wake*(drift*.644+eddy*.79+.036*sin(3.37*u-1.879*tm));
 u+=wake*(bend+.86*eddy+.098*sin(v*7.37+tm*1.605));
 vec2 uv=(vec2(u,v)+vec2(1.,2.))*vec2(.125,.25)+.5/vec2(1024.,512.);
 vec4 z=textureLod(shipWave,uv,.08);
 float flow=sm(.192,.973,.81*chop.b+.347*chop.g+.06);
 float amplitude=quiet*(.972+wake*(.751*(flow-.397)+.089*sin(5.4*u-2.83*tm)));
 amplitude*=shot>=30?.984:1.037;
 slope=amplitude*(ahead*z.g-side*z.b);
 // Short capillary ripples ride on the pressure trough and disperse within
 // two hull lengths. Mixed wavelengths keep the contact with the paper soft.
 float tail=sm(-.11,.446,u)*exp(-sq(v/(.091+.086*a))-sq((a-.39)/1.332));
 float surfaceRipple=.016*(sin(61.81*u+5.383*tm+4.418*v)+.54*sin(57.43*u-18.1*v+4.334*tm));
 float vortices=.011*cos(42.3*v+8.91*u+3.719*tm+3.87*chop.g);
 slope+=tail*(ahead*surfaceRipple+side*vortices);
 return scale*z.x*amplitude;
}
vec3 surfacepos(vec2 uv,float distance,out vec3 dx,out vec3 dy,out vec3 disp){
 disp=displacement(uv,dx,dy);
 vec2 u0=fftUV(uv,period.x,textureSize(d0,0));
 vec2 u1=fftUV(uv,period.y,textureSize(d1,0));
 vec2 u2=fftUV(uv,period.z,textureSize(d2,0));
 disp+=textureLod(d0,u0,max(0.,log2(distance*.011))).xyz;
 disp+=textureLod(d1,u1,max(0.,log2(distance*.040))).xyz*sm(148.,33.,distance);
 disp+=textureLod(d2,u2,max(0.,log2(distance*.195))).xyz*sm(18.,3.6,distance);
 return vec3(uv,0.)+disp;
}
