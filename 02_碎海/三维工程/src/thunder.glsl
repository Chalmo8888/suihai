in vec2 vUV;
out vec4 color;
uniform sampler2D vault;
uniform float cover;
float cloud(vec3 p,float soft){
 vec3 q=p*vec3(.246,.246,.314);
 vec4 v=textureLod(vapor,q,.2+soft);
 float h=sm(.004,.198,p.z)*sm(1.,.532,p.z);
 vec3 w=p*1.071+vec3(.0024,.001,.003)*tm;
 float f=dot(v,vec4(.76,.26,.14,.065));
 float detail=textureLod(vapor,w,.15+soft).y;
 f+=.234*detail;
 if(soft<.55)f+=.11*(textureLod(vapor,w*3.82,.0).z-.49);
 float condense=(f+cover-.73)+.262*(h-1.);
 return sat(condense*6.1)*h;
}
vec3 gale(vec3 rd,vec3 env){
 float elevation=rd.z;
 float inverse=1./max(.054,elevation+.041);
 vec3 lightDir=normalize(vec3(sun.xy,.74));
 float mu=sat(dot(sun,rd));
 float lit=pow(mu,12.);
 float edge=pow(mu,44.);
 float hot=pow(mu,128.);
 vec3 haze=mix(vec3(.036,.051,.086),vec3(.352,.517,.762),.19+.81*lit);
 float e=min(6.3,lum(env));
 vec3 distant=mix(vec3(.014,.032,.081),vec3(.221,.368,.508),min(e,1.5)*.52+.14);
 distant+=vec3(.68,.85,1.00)*(.525*lit+1.79*edge+2.35*hot);
 distant+=.077*env;
 vec3 bg=mix(haze,distant,smoothstep(.0,.193,elevation));
 if(elevation<.011)return mix(haze,bg,sm(0.,.078,elevation));
 float len=min(inverse,3.4);
 vec3 origin=vec3(.62,-1.24,0.)+vec3(.033,.011,0.)*tm;
 vec3 a=origin+vec3(rd.xy*.61*inverse,0.);
 float tau=1.;
 vec3 sum=vec3(0.);
 float l=.0;
 const int steps=CLOUD_STEPS;
 float dx=len/float(steps);
 // deterministic sequence in sky space, integrated in linear light
 float jitter=rand(gl_FragCoord.xy);
 for(int i=0;i<steps;i++){
    vec3 p=a+rd*(float(i)+.27+.49*jitter)*dx;
    float f=cloud(p,.0);
    if(f>.002){
       float depth=cloud(p+lightDir*.041,.63)*.054+cloud(p+lightDir*.128,.84)*.145+cloud(p+lightDir*.323,1.)*.275+cloud(p+lightDir*.641,1.2)*.316;
       float light=(exp(-depth*8.23)+exp(-depth*2.19)*.16);
       float silver=(.45+.55*exp(-f*3.83))*(.32+lit*.889+edge*1.47);
       vec3 key=vec3(.667,.802,.958)*light*silver;
       vec3 fill=vec3(.022,.045,.076)*(.68+.38*f+1.67*p.z)*(.31+.69*exp(-depth*1.8));
       vec3 source=key+fill;
       float w=1.-exp(-f*dx*12.15);
       sum+=source*tau*w;
       tau*=1.-w;
       l+=f*dx;
       if(tau<.012)break;
    }
 }
 // Breaks above the weather
 vec3 r=bg*tau+sum;
 r+=vec3(.59,.733,1.)*(.046*edge+.34*hot)*(.14+.86*exp(-l*4.));
 r=mix(r,haze,.51*exp(-.413+(-8.4)*elevation));
 vec3 flash=vec3(.51,.785,1.1)*(.049+.648*pow(sat(dot(rd,normalize(vec3(.837,1.,.381)))),14.))*burst;
 return r+flash;
}
vec3 dawn(vec3 rd,vec3 env){
 float h=rd.z;
 float toward=sat(dot(rd,sun));
 float nearSun=length(rd-sun);
 float halo=exp(-nearSun*5.23);
 float mu=pow(toward,8.);
 float warm=exp(-h*5.79);
 float mid=sm(.017,.321,h);
 vec3 zenith=mix(vec3(.754,.429,.532),vec3(.333,.443,.739),sm(.2,.676,h));
 vec3 bank=vec3(1.032,.613,.464)+mu*vec3(.531,.112,.016);
 vec3 clear=mix(bank,zenith,mid);
 clear*=.924+.127*clamp(lum(env),.0,1.13);
 clear+=vec3(1.371,.351,.052)*halo+vec3(.131,.018,.012)*mu;
 clear+=vec3(1.,.591,.137)*.811*exp(-nearSun*18.);
 // Grey-blue at the zenith, with warm streaks of higher cirrus.
 vec3 d=vec3(rd.xy/(.137+h),h+.003*tm);
 vec3 cir=textureLod(vapor,d*vec3(.148,.394,.41)+.471,1.).xyz;
 float silk=sm(.508,.791,.57*cir.x+.457*cir.y+.14*cir.z);
 clear+=vec3(.237,.128,.126)*silk*sm(.12,.481,h);
 if(h<.005)return clear;
 float inv=1./(h+.082);
 vec3 start=vec3(rd.xy*.81*inv,.132)+vec3(-.419,.823,.0)+vec3(.0031,-.001,.00041)*tm;
 // Low ribbons of backlit alto-stratus
 float tr=1.;
 vec3 sum=vec3(0.);
 int samples=CLOUD_STEPS/2;
 float dt=.331*inv/float(samples);
 float rnd=rand(gl_FragCoord.xy);
 for(int i=0;i<samples;i++){
    vec3 p=start+rd*(float(i)+.547+.37*rnd)*dt;
    float y=(float(i)+.37)/float(samples);
    vec3 q=(p+vec3(.0,.0,.13*y))*vec3(.116,.208,.429);
    vec4 a=textureLod(vapor,q,.37);
    vec3 b=textureLod(vapor,q*vec3(3.13,2.417,2.781)+tm*vec3(.00084,.0031,.001),.31).xyz;
    float coarse=.723*a.x+.191*a.y+.126*a.z;
    float detail=.271*b.x+.106*b.y-.197;
    float profile=sm(.0,.21,y)*sm(1.,.62,y);
    float band=coarse+detail*.68+.081*profile;
    float dens=sm(.573,.752,band)*profile;
    if(dens>.016){
       vec4 m=textureLod(vapor,q+.019*normalize(sun+vec3(.0,.0,.561)),.714);
       float shade=.623*m.x+.261*m.y+.19*m.z;
       float light=exp(-sm(.341,.719,shade)*3.11)*(1.+.381*mu);
       float rim=sm(.79,.536,band)*(.264+.736*mu);
       vec3 base=mix(vec3(.331,.249,.389),vec3(.672,.273,.143),.123+.713*mu);
       vec3 bright=vec3(2.113,.873,.236)*light*(.734+.491*mu);
       vec3 color=base*(.723+.433*y)+bright+vec3(.918,.326,.112)*rim;
       color+=vec3(1.245,.581,.073)*halo;
       float opacity=1.-exp(-dt*dens*2.891);
       sum+=tr*opacity*color;
       tr*=1.-opacity;
    }
 }
 vec3 result=clear*tr+sum;
 result=mix(clear,result,sm(.011,.064,h)*(.963-.352*halo));
 // Horizontal, wind-torn clouds lit along their lower edges
 vec3 pos=vec3(rd.x*.637+tm*.0018,rd.z*4.718,rd.y*.731+.073)+vec3(.317,.57,.04);
 vec4 a=textureLod(vapor,pos,.0);
 vec4 b=textureLod(vapor,pos*2.314+.031*a.yxw+.0041*tm,.0);
 vec3 detail=textureLod(vapor,pos*5.781+.023*b.xyz,.46).xyz;
 float f=.491*a.x+.317*a.y+.264*b.x+.135*b.y+.086*detail.x+.083*detail.z;
 float veil=sm(.616,.774,f);
 float lint=sm(.648,.754,.517*a.x+.362*b.x+.321*detail.y);
 float edge=sm(.523,.723,textureLod(vapor,pos-vec3(.0,.036,.0),.21).x);
 vec3 cloud=mix(vec3(.429,.219,.327),vec3(1.481,.51,.174),mu*.87);
 cloud+=vec3(2.64,1.383,.457)*(1.-edge)*(.214+.547*halo);
 cloud+=vec3(.27,.121,.062)*lint;
 cloud+=vec3(1.36,.391,.038)*halo;
 result=mix(result,cloud,(.773*veil+.093*lint)*sm(.016,.068,h)*sm(.018,.139,nearSun));
 result+=vec3(1.453,.823,.224)*(.721*sm(.479,.717,f)*sm(.793,.516,f)*sm(.08,.96,1.-edge))*(.443+.557*mu);
 // Photograph-derived incoming illumination, re-exposed for a lower sun.
 float a0=(latlong(rd).x-latlong(sun).x);
 float dz=latlong(rd).y-latlong(sun).y;
 float yy=.0518+dz*1.683;
 vec2 value=vec2(.61185+a0*1.49+.000073*(tm-32.),clamp(1.-yy,.007,.995));
 vec3 iris=textureLod(vault,value,.063).rgb;
 float y0=lum(iris);
 float field=lum(textureLod(vault,value,4.162).rgb);
 float shadow=sm(.089,.964,clamp(y0/max(field,.13),.0,1.27));
 vec3 tint=vec3(1.119,.432,.133);
 vec3 shade=vec3(.357,.217,.333)+.31*zenith;
 float g=sm(.31,4.61,y0);
 float outer=sm(.11,.641,nearSun);
 vec3 photo=mix(shade,tint*(1.033+.64*g)+vec3(.163,.236,.187)*g,sm(.461,2.731,y0)*.881+.118);
 photo*=.547+.483*shadow+.176*g;
 photo+=vec3(1.082,.562,.167)*max(.0,pow(max(.001,y0),.891)-1.51)*.316;
 photo+=vec3(.419,.266,.091)*sm(2.337,1.,y0)*max(.0,shadow-.538);
 photo=mix(photo,photo*vec3(.57,.676,1.11),outer*.69+mid*.187);
 photo+=vec3(1.177,.387,.036)*pow(halo,1.12);
 result=mix(result,photo,.798*sm(-.003,.026,yy)*sm(.711,.361,yy));
 return result;

}
void main(){
 float theta=(vUV.s-.5)*TAU;
 vec3 rd=vec3(sin(theta)*cos(vUV.t*.5*PI),cos(theta)*cos(vUV.t*.5*PI),sin(vUV.t*.5*PI));
 float center=latlong(sun).x;
 vec3 env=textureLod(vault,vec2(vUV.s-center+.60+tm*.00003,1.-vUV.t),.3).rgb;
 if(day==0)color=vec4(max(gale(rd,min(env,vec3(8.))),vec3(.001)),1.);
 else color=vec4(dawn(rd,min(env,vec3(6.))),1.);
}
