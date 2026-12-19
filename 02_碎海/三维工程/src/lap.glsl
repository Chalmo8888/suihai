// Local light transport in the dawn close-ups. Distances are fractions
// of one hull. Model & inverseBoat are shared with the actual folded mesh.
// Control vector: paper radiance, contact slope, capillary roughness,
// amount of specular returned through the hull's sky shadow.
uniform vec4 lap;
uniform float curlWater;
vec2 planeCut(vec3 a,vec3 b,float z){
 return mix(a.xy,b.xy,clamp((z-a.z)/(b.z-a.z),.0,1.));
}
void panelDist(vec2 a,vec2 b,vec2 p,inout vec4 best){
 vec2 e=b-a,u=p-a;
 float e2=dot(e,e);
 float t=clamp(dot(e,u)/max(e2,1.e-10),.0,1.);
 vec2 r=u-e*t;
 float s=dot(r,r);
 if(s<best.w && e2>.0000001){
    vec2 n=vec2(-e.y,e.x)*inversesqrt(e2);
    float side=dot(n,r);
    vec2 normal1=r*inversesqrt(max(s,.000000001));
    best=vec4(mix(n,normal1,sm(.0,.001,side)),side,s);
 }
}
// Seven facets, each intersected with the local water plane. Consecutive
// segments share exactly one moving endpoint. No ellipse around the boat.
vec4 section(vec3 b){
 vec2 x=vec2(b.x,abs(b.y));
 vec3 k0=vec3(-.319,0.,-.077),k1=vec3(-.108,.064,-.095);
 vec3 k2=vec3(.11,.064,-.095),k3=vec3(.319,0.,-.077);
 vec3 p0=vec3(-.5,.0,.155),p1=vec3(-.20,.131,.099);
 vec3 p2=vec3(.0,.155,.094),p3=vec3(.20,.131,.099),p4=vec3(.5,.0,.155);
 vec2 a=planeCut(k0,p0,b.z),c=planeCut(k0,p1,b.z),d=planeCut(k1,p1,b.z);
 vec2 e=planeCut(k1,p2,b.z),f=planeCut(k2,p2,b.z),g=planeCut(k2,p3,b.z);
 vec2 h=planeCut(k3,p3,b.z),i=planeCut(k3,p4,b.z);
 vec4 best=vec4(.0,1.,.0,1.);
 panelDist(a,c,x,best);panelDist(c,d,x,best);panelDist(d,e,x,best);
 panelDist(e,f,x,best);panelDist(f,g,x,best);panelDist(g,h,x,best);
 panelDist(h,i,x,best);
 best.y*=mix(-1.,1.,sm(-.00037,.00037,b.y));
 best.w=sqrt(best.w);
 return best;
}
vec3 waterSkin(vec3 P,vec3 N,out vec2 contact){
 contact=vec2(.0);
 vec3 b=inverseBoat*(P-boat)/boatLen;
 if(abs(b.y)>.381 || abs(b.x)>.811 || abs(b.z)>.142)return N;
 vec4 foot=section(b);
 float s=max(.0,foot.w-.00074);
 vec2 dir=normalize((mat3(model)*vec3(foot.xy,.0)).xy+vec2(.00001,.0));
 // A wetting meniscus: surface rises towards paper and the normal
 // rotates away from its face. The falloff is a capillary length.
 float taper=sm(.24,.125,s)*sm(.128,.072,abs(b.z));
 float bow=sm(.071,.394,b.x);
 float warp=dot(b.xy,vec2(12.17,1.34))-.637*tm;
 vec3 q=textureLod(vapor,vec3(P.xy*1.746,tm*.132),.44).rgb;
 float r=.92+.13*q.x+.057*cos(warp*2.063+.217*tm);
 float adhesive=exp(-s/(.0052*r))*(.81+.29*q.g)*taper;
 // Short undulations from the pressure contact are carried past the
 // chine. Advect their phase in world space, let different frequencies
 // cross, and leave the long wake to the evolving Fourier field.
 float train=sm(.002,.037,s)*taper*exp(-s*11.78);
 vec2 m=P.xy/boatLen;
 float u=dot(m,vec2(1.473,.75));
 float v=dot(m,vec2(-.337,1.274));
 float wind=cos(97.*u-13.7*tm+.34*sin(113.*v+3.14*tm));
 float y=sin(187.*v-7.93*tm+1.63*q.g);
 float wave=cos(408.*s+3.617*warp+3.06*tm+.34*q.r);
 float lobe=.78+.49*bow;
 float ripple=.019*wave+.022*wind+.016*y;
 vec2 slope=dir*(lap.y*adhesive+lap.z*ripple*train*lobe);
 slope+=vec2(-dir.y,dir.x)*(.013*wind+.011*y)*train*lap.z;
 // A small steepened bow response. Pressure comes up at the curved
 // end of the keel; shorter ripples slip behind and across the folds.
 float wake=sm(.002,.018,s)*exp(-s*13.8)*taper;
 float rush=.81*b.x+.42*abs(b.y);
 float speed=sm(-.361,.333,b.x);
 float angle=11.51*rush+2.267*tm;
 vec3 thread=textureLod(vapor,vec3(.471*P.xy,tm*.041),.18).rgb;
 float packet=.31+.874*sm(.16,.693,.493*thread.z+.507*q.x);
 // Pressure is displaced and blurred by currents as it radiates.
 // Advance the phase along the folds. Do not stamp identical rings at
 // both ends of the keel.
 float tilt=.517*dot(dir,sun.xy)+.483*sin(7.319*warp+u*8.43);
 float shear=sin(54.13*u+27.91*v-3.2*tm+.93*q.g);
 float scatter=.41*shear+.29*(thread.z-.5)+.81*(q.r-.5);
 float range=s*(1.-.146*speed+.119*tilt*sm(.0,.06,s));
 float phase=256.*range+1.113*sin(angle)+2.51*q.r-4.47*tm+
             (.324+sm(.004,.091,s)*3.17)*scatter+19.4*b.x;
 float sideWave=.137*sin(phase)+.066*cos(2.21*phase+1.87*thread.g);
 float prow=sm(.149,.326,abs(b.x));
 float turn=(.508+.32*speed+.203*prow)*(.862+.193*tilt);
 float release=sm(-.392,-.085,b.x);
 float waterLift=wake*packet*turn*(.53+.47*release)*
     exp(-s*(2.17+11.09*sm(.61,.857,abs(foot.x))));
 slope+=curlWater*waterLift*(dir*sideWave+vec2(dir.y,-dir.x)*(.061*wind+.029*y));
 float push=sm(.33,.89,cos(phase+.3))*sm(.14,.85,q.b)*waterLift;
 contact=vec2(adhesive,push);
 return normalize(N+vec3(slope,.0));
}
// Material-aware indirect view of the paper, including the visible
// through-light and damp lower folds. Sample the same pigment & fibre map.
vec3 paperImage(vec3 lp,vec3 d,vec3 n,float kind,float hit){
 vec3 local=faceforward(n,d,n);
 vec3 N=normalize(mat3(model)*local);
 vec3 ld=inverseBoat*sun;
 vec3 norm1;float kind1;
 float dist=rayboat(lp+local*.00064,ld,norm1,kind1);
 float facing=dot(N,sun);
 float light=sm(.211,.79,dist);
 float shadow=.459+.331*sm(.0,.044,dist)+.21*light;
 float outside=sm(.001,-.009,lp.y)*sm(-.025,-.581,local.y);
 float lx=abs(lp.x);
 float level=1.77+2.12*sm(.05,1.9,hit);
 vec3 a=textureLod(washi,lp.xz*3.26,level).rgb;
 vec3 b=textureLod(washi,lp.xz*1.06,max(.0,level-1.42)).rgb;
 vec3 c=textureLod(washi,lp.xz*6.4+.51,level+.93).rgb;
 float strand=.35*b.g+.54*a.b+.31*c.x;
 vec3 pulp=vec3(.823,.747,.621)*(.393+.52*a.x+.314*c.z+.192*b.z);
 pulp*=1.-sm(.043,-.02,lp.z+strand*.046-.015)*(.23+.19*b.r);
 pulp*=dye(lp.xz,outside);
 float upper=sm(.0,.157,lp.z),edge=sm(.267,.482,lx);
 float inside=sm(.032,-.097,lp.y*local.y);
 float ao=1.-.76*inside*(1.-upper);
 ao*=1.-.29*sm(.082,.012,abs(lp.y))*(1.-edge)*(1.-upper);
 if(kind==2.)ao*=.48+.54*sm(.03,.168,lp.z);
 float wet=sm(.035,-.04,lp.z-.02*(a.r-.53));
 float taper=sm(-.037,.15,lp.z);
 vec3 key=vec3(3.31,1.731,.779);
 vec3 transColor=mix(vec3(1.124,.563,.207),vec3(1.175,.841,.462),.49+.48*N.z);
 float film=(.19+.81*taper)*(.45+.91*sm(.016,.978,-facing))*(.67+.45*edge);
 float folded=sm(.008,.001,abs(lx+.46*(lp.z-.094)-.147));
 float thick=(kind==1.?.843:kind==2.?.876:1.)*(.89+.224*sm(.174,.39,lx));
 vec3 base=vec3(.237,.328,.483)*(.863+N.z*.58+.217*N.x)*(.74+.2*a.z);
 base+=key*(sm(-.069,.889,facing)*(.17+.83*light)+transColor*film*thick*shadow*1.12);
 base+=vec3(.337,.184,.084)*(.4+.63*max(0.,-N.z));
 base*=pulp*(1.-wet*.229)*ao;
 vec3 sp=normalize(mat3(model)*reflect(d,local));
 float spec=.71*pow(sat(dot(sun,sp)),89.)+.12*pow(sat(dot(sun,sp)),14.);
 base+=spec*key*(.56+.88*wet)*shadow;
 base+=key*(.068+.159*taper)*pow(1.-sat(dot(-d,local)),3.)*ao;
 base*=1.-.055*folded;
 base*=1.-.137*sm(.011,.0,abs(lp.z-(.094+pow(lx*2.,2.45)*.061)))*outside;
 base*=vec3(1.014,1.074,1.266)*(.871+.372*taper);
 base+=key*(.028+.261*sm(.029,.122,lp.z))*(.519+.923*sm(.014,.48,lx));
 if(shot==29){
    float top=sm(.0,.046,lp.z)*sm(.091,.174,lp.z);
    base+=key*(.323+.943*top)*ao*max(.471,sm(.0,.31,N.z));
    base*=mix(.48,1.21,taper);
 }
 return base;
}
// Intersect the large, settled lens next to the mark as well as the
// paper. Its very small reflected image is modelled as an ellipsoid.
// The primary camera still sees the fully deformed geometry.
vec3 reflectedLens(vec3 o,vec3 d,float t,vec3 base){
 const float x=.29700003;
 const float z=.015;
 float y=(.429*(x-.319)-.335*(z+.077))/.839;
 vec3 face=normalize(vec3(.429,-.839,-.335));
 vec3 A=normalize(vec3(.839,.429,.0));
 mat3 frame=mat3(A,cross(face,A),face);
 vec3 pos=vec3(x,y,z)+face*.0069;
 vec3 radius=vec3(.01294,.013151,.01124);
 vec3 delta=transpose(frame)*(o-pos)/radius;
 vec3 ray=transpose(frame)*d/radius;
 float k=-dot(ray,delta)/dot(ray,ray);
 vec3 miss=delta+ray*k;
 float gap=1.-dot(miss,miss);
 if(gap<=.0)return base;
 k-=sqrt(gap/dot(ray,ray));
 if(k>t+.00035 || k<=.0)return base;
 vec3 local=normalize(frame*((delta+ray*k)/radius));
 vec3 N=normalize(mat3(model)*local);
 vec3 V=normalize(mat3(model)*-d);
 float nv=sat(dot(N,V));
 vec3 R=reflect(-V,N);
 float spec=pow(sat(dot(R,sun)),143.);
 vec3 sky0=viewsky(normalize(vec3(R.xy,abs(R.z))),1.72);
 vec3 s=mix(vec3(.024,.051,.113),vec3(.454,.65,.833),
             sm(-.59,.89,local.z-.28*local.x));
 vec3 light=mix(s*.764+base*.123,sky0*.78,.073+.85*pow(1.-nv,3.75));
 light+=vec3(.837,.684,.571)*pow(sat(dot(R,normalize(vec3(.892,-.408,.346)))),53.);
 light+=vec3(3.21,1.47,.53)*spec;
 light+=vec3(.79,.635,.51)*pow(sat(dot(R,normalize(vec3(-.62,-.374,.865)))),95.);
 return mix(base,light,sm(.0,.067,gap)*.93);
}
vec3 reflectedHull(vec3 src,vec3 p,vec3 R,out float amount){
 amount=.0;
 vec3 o=inverseBoat*(p-boat)/boatLen;
 vec3 d=inverseBoat*R;
 vec3 nearest=(o+d*max(-dot(d,o),.0))*vec3(1.,1.31,1.);
 if(dot(nearest,nearest)>.368 || dot(o,o)>1024.)return src;
 vec3 n;float type;
 float t=rayboat(o,d,n,type);
 if(t>640.)return src;
 vec3 q=o+d*t;
 vec3 image=paperImage(q,d,n,type,t);
 image=reflectedLens(o,d,t,image);
 amount=exp(-t*.083);
 return mix(src,lap.x*image,amount);
}
