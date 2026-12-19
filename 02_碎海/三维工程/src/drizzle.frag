// Near-surface fog, the backlit vapour among the stacks, and cloud shadows.
in vec2 vUV;
out vec4 color;
uniform sampler2D screen,Z;
float heightfield(vec3 p,out float ridge,out float coarse){
 vec3 q=p*vec3(.0142,.0181,.0231)+vec3(.073,.432,.333)+tm*vec3(.0023,.0007,.000281);
 vec4 a=textureLod(vapor,q,.687);
 float b=.57*a.x+.34*a.y+.17*a.z+.1*a.w;
 coarse=b;
 float zone=sm(.181,.681,b);
 float d=sm(.0,157.,p.y);
 float h=mix(.693,3.43,d)+(b-.53)*(5.197+9.1*d);
 float breadth=1.149+1.256*zone+2.916*d;
 float shore=abs(p.x-.141*p.y-1.37*sin(.181*p.y+.325*tm));
 ridge=sm(.048,.891,(shore-1.13)/(8.579+.129*max(.0,p.y)));
 ridge*=.18+.82*sm(.0,8.7,p.y+4.84);
 if(shot==29)ridge*=.224+.776*sm(-1.91,12.23,p.y);
 if(shot==24)ridge=max(ridge,.89*(1.-curtain));
 return (p.z-h)/breadth;
}
float billow(vec3 p,float normZ,float air,float coarse){
 vec3 q=p*vec3(.029,.031,.051)+vec3(.337,.053,.427)+tm*vec3(.00437,.001343,.000578);
 vec4 b=textureLod(vapor,q,.296);
 vec3 a=textureLod(vapor,q*2.756+.041*b.xyz+vec3(.0,.0,.0023)*tm,.18).xyz;
 float f=.381*coarse+.426*b.r+.256*b.g+.131*b.b+.173*a.r+.126*a.g;
 float z=normZ+(b.x-.531)*.891+(a.y-.5)*.282;
 vec3 c=textureLod(vapor,q*6.479+.071*a+vec3(.0,.0,.0043)*tm,.09).xyz;
 float wisps=.154*(c.x-.47)+.083*(c.z-.49);
 float density=sm(.561,.923,f+wisps-.218*abs(z));
 float filament=sm(.529,.781,.537*b.b+.273*b.x+.254*a.z);
 float bank=density*(.007+.993*air);
 return sm(1.443,.739,abs(z))*(.053*filament*air+bank*(.923+.167*a.y));
}
void main(){
 vec3 c=texelFetch(screen,ivec2(gl_FragCoord.xy),0).rgb;
 vec3 rd=eye_ray(vUV);
 float z=texelFetch(Z,ivec2(gl_FragCoord.xy),0).r;
 float d=.025*1350./(1350.+z*(.025-1350.))/max(.1,dot(rd,-axis[2]));
 float mu=sat(dot(rd,sun));
 float forward=pow(mu,7.);
 float mini=pow(mu,48.);
 float L=min(d,162.);
 float grain=fract(rand(gl_FragCoord.xy)+dot(jitter,vec2(.926,.618)));
 float tau=1.;
 vec3 sum=vec3(.0);
 float end0=.0;
#if QUALITY < 1
 const int N=27;
#elif QUALITY < 2
 const int N=39;
#else
 const int N=54;
#endif
 if(islandMode==1 && L>1.73){
    for(int i=0;i<N;i++){
       float u=(float(i)+grain)/float(N);
       float a=(u*.62+.38)*u;
       float t=L*a;
       float ds=L*(1.24*u+.38)/float(N);
       vec3 p=eye+rd*t;
#ifdef AIR_BOUNDS
       if(t<1.729)continue;
       if(p.z<-.28 || p.z>25.1){
           if((p.z<-.28 && rd.z<.0)||(p.z>25.1 && rd.z>.0))break;
           continue;
       }
#else
       if(p.z<-.28 || p.z>25.1)continue;
#endif
       float air,coarse;
       float h=heightfield(p,air,coarse);
       float mask=sm(1.73,7.73,t)*sm(25.1,17.,p.z)*sm(-.28,.0,p.z);
       float v=abs(h)<2.031?billow(p,h,air,coarse):.0;
       if(shot==29 || shot==24){
           float edge=sm(4.612,13.79,abs(p.x-.127*p.y));
           float y=sm(8.,-4.,p.y);
           float weight=edge*y;
#ifdef AIR_BOUNDS
           if(weight>.0 && p.z<9.0){
#endif
           vec3 g=textureLod(vapor,p*vec3(.038,.049,.068)+tm*vec3(.005,.003,.001),.236).rgb;
           vec3 a=textureLod(vapor,p*vec3(.107,.137,.13)+.11*g+.31+tm*vec3(.013,.002,.006),.021).rgb;
           float height=1.287+1.94*g.g+1.274*g.r;
           float k=sm(.414,.986,.51*g.r+.391*g.g+.284*a.r+.26*a.g);
           v+=k*sm(4.04,.0,abs(p.z-height+.367*a.y))*weight*1.527;
#ifdef AIR_BOUNDS
           }
#endif
       }
       float den=.000517*exp(-p.z*.144)+v*.246/(1.+.0096*max(.0,t-31.));
#ifdef AIR_BOUNDS
       // The two noises affecting the upper height are normalized.
       // Even over the far islands the density is zero above 9.968.
       if(air>.0001 && p.z<(5.99+3.99*sm(14.,119.,p.y))){
#else
       if(air>.0001){
#endif
           vec3 q=p*vec3(.0079,.0091,.024)+tm*vec3(.00171,.001173,.0);
           vec3 e=textureLod(vapor,q,.23).xyz;
           vec3 r=textureLod(vapor,q*vec3(1.427,2.881,2.994)+.016*e,.041).xyz;
           vec3 g=textureLod(vapor,q*vec3(6.14,5.389,6.524)+.133*e+.073*r,.643).xyz;
           float deck=sm(.531,.937,.433*e.x+.291*e.y+.27*r.y+.222*r.x+.153*g.y+.086*g.x);
           float ht=sm(14.,119.,p.y);
           float f=sm(2.193+1.717*ht,.0,abs(p.z-(2.917+2.271*ht-2.947*e.z+.87*g.y)));
           den+=deck*f*air*.067*sm(.0,.942,p.z);
       }
#ifdef AIR_BOUNDS
       if(p.z<4.134 && p.z>-.11 && (shot!=24 || unit>.366) &&
          abs(p.x)<37.02 && p.y>-21.02 && p.y<53.02){
#else
       if(p.z<4.164 && p.z>-.11){
#endif
          float shore=nearShore(p.xy,3.381);
          float cove=sm(4.47,.14,shore);
#ifdef AIR_BOUNDS
          if(cove>.0){
#endif
          vec3 r=textureLod(vapor,p*vec3(.084,.063,.106)+tm*vec3(.012,.003,.002),.11).xyz;
          float whorl=sm(.361,.796,.528*r.x+.234*r.y+.278*r.z+.123*coarse);
          float tide=sm(3.017,.013,abs(p.z-.631+r.g*1.37-r.x*1.871));
          float bank=whorl*tide*sm(4.13,2.843,p.z)*sm(-.11,.257,p.z);
          den+=cove*.232*bank*(shot==24?sm(.367,.89,unit):1.);
#ifdef AIR_BOUNDS
          }
#endif
       }
       if(shot==24)den+=(.401*exp(-t*.17)+.031)*sq(1.-sm(.004,.427,unit));
       den*=mist*mask;
       float alpha=1.-exp(-den*ds);
       float sh=mix(penumbra(p),sunGate(p),.457+.37*sm(1.,9.,p.z));
       float scatter=sm(.79,.0,v)*.624+sm(-.91,.961,h)*.47;
       float occlusion=.0;
       if(v>.017){
          vec3 w=p+sun*1.883;
          float b,k;
          float layer=heightfield(w,b,k);
          occlusion=billow(w,layer,b,k);
       }
       float light=.087+.913*sh*exp(-occlusion*1.997);
       vec3 base=mix(vec3(.034,.094,.216),vec3(.442,.494,.643),sat(.273+.574*scatter+.191*forward));
       vec3 key=vec3(1.223,.676,.267)*light*(.317+.682*scatter)*(.461+.412*forward+.219*mini);
       vec3 s=(base+key)*(.54+.566*sm(-.937,.921,h)+.317*sm(.01,.847,coarse));
       s+=morningFog(rd)*(.034+.043*forward);
       float beam=sh*pow(mu,14.)*(.153+.847*sm(1.34,6.86,p.z));
       sum+=tau*ds*.00243*beam*vec3(1.752,.738,.146)*sm(91.,37.,t)*mask;
       sum+=tau*alpha*s;
       tau*=1.-alpha;
       if(tau<.006)break;
    }
 }
 vec3 result=c*tau+sum;
 if(shot==24){
    float rise=sm(.207,-.052,unit);
    vec3 dawn=vec3(1.218,.881,.542)*(.681+.577*forward);
    result=mix(result,dawn,rise);
 }
 // an unobtrusive veiling flare near the sun
 float sun0=pow(mu,74.);
 float halo=sm(3.93,19.,d)*(1.217*sun0+.16*forward);
 result+=vec3(.057,.019,.006)*halo;
 color=vec4(result,1.);
}
