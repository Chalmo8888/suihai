const float PI=3.14159265359,TAU=6.28318530718;
uniform sampler3D vapor;
uniform vec3 sun;
uniform float tm,burst;
uniform float wind,rain,mist,curtain,arc,arcAge,tilt,light,airspeed,flurries,unit;
uniform int shot;
uniform int day;
uniform vec2 res,jitter;
uniform vec3 eye,boat;
uniform mat3 axis;
uniform mat4 VP,model;
uniform float zoom,roll,focus,ap;
uniform vec4 ag;
uniform sampler2D sky,foam,qing,kilnTex;
float sat(float x){return clamp(x,0.,1.);}
vec3 sat(vec3 x){return clamp(x,0.,1.);}
float lum(vec3 p){return dot(p,vec3(.2126,.7152,.0722));}
float sq(float x){return x*x;}
float sm(float a,float b,float x){float f=clamp((x-a)/(b-a),0.,1.);return f*f*(3.-2.*f);}
vec3 safe(vec3 a){return a*inversesqrt(.0000001+dot(a,a));}
float rand(vec2 q){
 vec3 p=fract(q.xyx*vec3(.1031,.1030,.0973));
 p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
}
vec3 hash3(float p){
 vec3 a=fract(vec3(p)*vec3(.1031,.1030,.0973));
 a+=dot(a,a.yzx+33.33);return fract((a.xxy+a.yzz)*a.zyx);
}
mat2 twist(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 eye_ray(vec2 p){
 vec2 q=p-.5+jitter/res;
 return normalize(axis*vec3(q.x*res.x/res.y,q.y,-zoom));
}
vec2 latlong(vec3 d){
 return vec2(.5+atan(d.x,d.y)/TAU,asin(clamp(d.z,-1.,1.))*(2./PI));
}
vec3 viewsky(vec3 dir,float lod){
 vec2 p=latlong(dir);
 p.y=max(.002,p.y);
 return textureLod(sky,p,lod).rgb;
}
float noise3(vec3 p){return textureLod(vapor,p,0.).x;}
float cloudShade(vec3 p){
 vec3 n=vec3(p.xy*.0025+vec2(.0031,.0012)*tm,.244+tm*.00038);
 vec3 g=textureLod(vapor,n,0.).rgb;
 float f=g.x*.64+g.y*.36+.188*noise3(n*2.33);
 return sm(.5,.747,f);
}
vec3 airColor(vec3 rd){
 float v=sat(dot(rd,sun));
 if(day==1)return mix(vec3(.39,.416,.506),vec3(2.27,1.26,.577),.19+.81*pow(v,7.));
 return mix(vec3(.012,.026,.044),vec3(.208,.328,.468),.19+.81*pow(v,7.))*(1.+burst*1.8);
}
vec3 air(vec3 rgb,vec3 p,vec3 dir,float distance){
 float below=1.-smoothstep(-.4,9.,p.z);
 float amount=(day==0?(.0055+.0049*below):(.0051+.0026*below))*distance;
 return mix(airColor(dir),rgb,exp(-amount));
}
vec4 project(vec3 p){
 vec4 c=VP*vec4(p,1.);
 c.xy-=2.*jitter/res*c.w;
 return c;
}
