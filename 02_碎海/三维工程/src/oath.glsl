// Submerged light and movement inside the dissolving cobalt
vec3 drift(vec3 a,vec3 n,float th){
 return cos(th)*a+sin(th)*cross(n,a)+(1.-cos(th))*n*dot(n,a);
}
vec3 bath(vec3 dir){
 float az=sat(dot(dir,sun));
 float ph=pow(az,7.);
 float ch=pow(az,82.);
 vec3 deep=vec3(.0014,.0071,.0198);
 vec3 sky=mix(deep,vec3(.0181,.087,.126),sm(-.39,.86,dir.z));
 sky+=vec3(.052,.149,.205)*ph+vec3(.677,.553,.351)*ch;
 return sky;
}
float silks(vec2 pos){
 vec2 a=pos*vec2(.089,.071)+vec2(.067,.023)*tm;
 vec4 n=textureLod(vapor,vec3(a.xy,.131+.032*tm),.3);
 vec4 c=textureLod(vapor,vec3(a.xy*2.46,.669+.02*tm),.0);
 float d=.52*n.x+.431*n.y+.263*n.z+.392*c.x;
 float w=.24*(n.w-.41)+.244*(c.y-.539);
 float wave=.347*exp(-sq((d-.726+w)/.046))+.471*exp(-sq((d-.893-w)/.034));
 return wave;
}
float flicker(vec3 p){
 vec2 a=p.xy-p.z*sun.xy/sun.z;
 return silks(a)+.84*silks(a*.479+vec2(-.01,.036)*tm);
}

// Shared background for both the distant water and its mesh boundary.
// The reflected light gains contrast as the lens comes out of the ink.
vec3 environmentBelow(vec2 uv){
 vec3 sky=bath(eye_ray(uv));
 vec2 tc=(uv-.5)*vec2(2.,1.);
 vec3 darkroom=mix(vec3(.026,.009,.004),vec3(.193,.107,.041),sm(.87,-.79,tc.y));
 float beam=sm(.073,.006,abs(tc.x+.689+.31*tc.y));
 float farLight=sm(.136,.011,abs(tc.x-.804-.33*tc.y));
 darkroom+=vec3(1.63,.896,.437)*beam+vec3(.371,.431,.67)*farLight;
 return mix(darkroom,sky,sm(.013,.425,unit));
}
