// The inner wall of the bowl in the boat's world.
// q.z is radius at sea level; q.w is the height of the inner landscape.
uniform vec4 wall;
uniform float wallAz;
const float slope=.307;
vec2 wallcoords(vec3 p){
 vec2 d=p.xy-wall.xy;
 float r=atan(d.x,d.y)/TAU;
 return vec2(r*3.+wallAz,(p.z+.917)/wall.w);
}
float wallradius(float z){return wall.z+slope*z-.0028*z*z;}
float wallHit(vec3 start,vec3 dir){
 if(wall.w<.1)return -1.;
 vec2 g=start.xy-wall.xy;
 float h=wall.z+slope*start.z;
 float A=dot(dir.xy,dir.xy)-sq(slope*dir.z);
 float B=dot(g,dir.xy)-h*slope*dir.z;
 float C=dot(g,g)-h*h;
 float D=B*B-A*C;
 if(D<=0.||A<=.0001)return -1.;
 float t=(sqrt(D)-B)/A;
 if(t<0.||t>158.)return -1.;
 float z=start.z+t*dir.z;
 if(z>wall.w*1.07||z<-3.)return -1.;
 return t;
}
vec3 paint(vec2 uv,float lod){
 vec2 q=vec2(uv.x,clamp(uv.y,.003,.997));
 vec3 a=textureLod(qing,q,lod).rgb;
 vec3 b=textureLod(kilnTex,uv*vec2(1.,1.),max(.0,lod-.4)).rgb;
 float value=a.r;
 vec3 cobalt=mix(vec3(.0019,.0113,.051),vec3(.025,.108,.276),sm(.0,.25,value));
 cobalt=mix(cobalt,vec3(.245,.359,.498),sm(.19,.6,value));
 cobalt=mix(cobalt,vec3(.7,.757,.842),sm(.56,1.,value));
 float band=sm(.003,.0016,abs(uv.y-1.006))+sm(.006,.004,abs(uv.y-1.034));
 cobalt=mix(cobalt,vec3(.006,.029,.143),sat(band));
 return cobalt*(1.-.372*b.r-.87*b.b);
}
vec3 walllight(vec3 p,vec3 base,vec3 dir,float lod){
 vec2 u=wallcoords(p);
 float h=sm(-.2,.96,u.y);
 vec2 rad=normalize(p.xy-wall.xy);
 vec3 n=normalize(vec3(-rad,slope-.0056*p.z));
 vec3 v=textureLod(kilnTex,u*vec2(1.27,.95),lod).rgb;
 vec2 wetUV=vec2(u.x*3.3,u.y*.71+tm*.022);
 vec3 fleck=textureLod(foam,wetUV,lod).rgb;
 vec3 n0=textureLod(kilnTex,u*vec2(2.081,1.4)+vec2(.5,0.),lod).rgb;
 n=normalize(n+.002*(n0-vec3(.09,.48,.001))+.017*(v-vec3(.07,.47,.01)));
 float brightness=dot(n,sun);
 float up=sm(-.635,.673,brightness);
 vec3 r=reflect(dir,n);
 float refl=1.-sat(dot(-dir,n));
 float direct=sm(.05,.64,-brightness);
 vec3 az=normalize(vec3(n.xy,0.));
 float gate=.59+.41*cloudShade(p*1.67);
 float ambient=.17+.39*sm(-.178,.854,h);
 vec3 ka=vec3(.414,.609,.835)*(ambient+.21*up);
 vec3 back=vec3(.433,.608,.912)*direct*pow(h,2.15)*.96;
 vec3 spec=viewsky(normalize(vec3(r.xy,abs(r.z))),3.31)*(.059+.55*pow(refl,3.23));
 spec*=sm(-.217,.197,r.z);
 float glaze=.78+.21*fleck.r+.22*fleck.b;
 float darkness=sm(-.2,1.9,p.z);
 // Water-worn crazing and runnels in the glaze. The same thin scar
 // ends underneath the low branch on every pass along this wall.
 vec2 thread=vec2(u.x*8.43,u.y*.243+tm*.014);
 vec3 water=textureLod(foam,thread+vec2(.003*v.y,.09),max(.0,lod-.4)).rgb;
 float ripple=sm(.43,.709,water.b)*sm(.61,.237,water.r);
 float leak=sm(.401,.884,water.r+.164*water.g);
 float scarX=fract(u.x)-(.681+.039*u.y+.007*sin(u.y*23.)+.0025*sin(72.*u.y));
 float scar=sm(.00101,.00014,abs(scarX))*sm(.441,.203,u.y);
 float gash=sm(.004,.0,abs(scarX-.0015))*sm(.46,.286,u.y);
 float wetness=sm(.131,.786,u.y);
 vec3 c=(base*(ka+back)*glaze*gate+spec)*(.367+.63*darkness);
 c*=1.-wetness*(.247*ripple+.226*leak);
 c*=1.-.76*scar;
 c+=vec3(.26,.133,.052)*max(.0,gash-scar)*.327;
 c+=vec3(.118,.172,.21)*sm(.679,.95,water.b)*wetness*(.27+.74*up);
 c*=1.+burst*(.91+.85*h);
 // foam continually washes over the lower glaze
 vec2 wash=vec2(u.x*3.141,sm(-1.,2.,p.z)*.094+tm*.042);
 vec3 spray=textureLod(foam,wash,lod).rgb;
 float z0=-.29+.27*sin(77.*u.x-tm*1.43)+.32*sin(149.*u.x-tm*2.81);
 c+=vec3(.076,.126,.179)*sm(1.3+spray.r*1.62,-.31,p.z-z0)*sm(.33,.76,spray.r+.5*spray.g);
 return c;
}
vec3 bounceWall(vec3 p,vec3 r,vec3 fallback){
 if(wall.w<.01)return fallback;
 float t=wallHit(p,r);
 if(t<.0)return fallback;
 vec3 a=p+t*r;
 vec2 q=wallcoords(a);
 float x=sat(1.35-t/144.);
 float h=sat(1.-abs(q.y-.48));
 vec3 albedo=paint(q,3.2);
 vec3 ss=air(albedo*vec3(.157,.238,.358)*(.52+.61*sat(q.y)),a,r,t);
 return mix(fallback,ss,x*sm(1.061,.943,q.y)*sm(-1.,.0,a.z));
}
