in vec3 lowX,lowY,shift,worldpos;
in vec2 param;
out vec4 color;
uniform float stormIntensity,realWindow;
uniform float wakeDist,drift;
uniform sampler3D arcFoam;

vec3 ripples(vec2 xy,float t){
 vec2 u=xy*.871-vec2(.084,.026)*t;
 vec3 d=texture(foam,u*.33).rgb;
 return vec3(d.r-.51,d.g-.246,d.b-.52);
}
float specular(vec3 V,vec3 L,vec3 N,float alpha){
 float a2=alpha*alpha;
 float nh=sat(dot(N,normalize(V+L)));
 float den=sq(nh)*(a2-1.)+1.;
 float D=a2/(PI*den*den);
 float nl=max(.0,dot(N,L)),nv=max(.0,dot(N,V));
 float G=.5/(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2)+.00004);
 return nl*D*G;
}
float fresnel(float viewCos){
 float c=sat(viewCos);
 float g=sqrt(.777+c*c);
 return min(1.,.5*sq((g-c)/(g+c))*(1.+sq((c*(g+c)-1.)/(c*(g-c)+1.))));
}
float whitecaps(vec2 par,vec3 p,vec3 n,float jac,float curve,float d,float alt,out vec3 diffuse){
 vec2 wind=vec2(.228,.083)*tm;
 vec3 a=texture(foam,par*.091+wind*.06).rgb;
 vec3 b=texture(foam,par*.473+wind*.196+a.bg*.046).rgb;
 vec3 c=texture(foam,par*1.426+wind*.54+.043*b.br).rgb;
 vec3 fleck=texture(foam,par*3.72+.106*b.gb).rgb;
 float lacy=.89*a.g+.64*b.g+.487*c.g+.27*fleck.r;
 float turbulence=.34*(a.r-.57)+.24*(b.r-.57)+.093*(c.b-.5)+.128*(b.b-.5);
 float crumble=(.041+curve*.183)+sm(.775,-.23,jac)*.47;
 float crest=sm(.66,.05,jac)+turbulence;
 float coverage=sm(.016,.407,crest+crumble-.343);
 float residual=sm(.355,.679,a.r-.341+crumble*.376);
 float churn=sm(.018,.793,lacy-.271+.12*c.r);
 float micro=sm(.06,.61,.5*(b.b+c.b)-.123*fleck.b+(.62*b.g+.32*c.g-.23)*.291);
 float white=coverage*churn+residual*churn*.296;
 white+=sm(.16,-.32,jac)*sm(.32,.70,a.b)*.367;
 white+=sm(.59,.84,a.r*.42+b.b*.24+c.b*.29)*residual*.096;
 white*=.54+.63*micro;
 white=white*(.71+.29*b.g)*sm(-.001,.116,white);
 white*=sm(.078,.68,ag.x);
 // wake stretching behind a narrow bow
 vec3 B=(inverseBoat*(p-boat))/boatLen;
 if(showBoat!=0){
    vec2 forward=normalize(model[0].xy);
    vec2 side=vec2(-forward.y,forward.x);
    vec2 fromHull=p.xy-boat.xy;
    vec2 loc=vec2(dot(fromHull,forward),dot(fromHull,side));
    float behind=-loc.x/boatLen;
    float along=behind;
    float beam=loc.y/boatLen;
    float wiggle=0.;
    float bow=sm(.96,.0,abs(behind));
    float ts=1.;
    float age=0.;
    if(arc>0.){
       vec2 r=vec2(-loc.x,loc.y+arc);
       float a=atan(r.x,r.y);
       if(a<-.177)a+=TAU;
       age=max(a,.0);
       along=a*arc/boatLen;
       beam=(length(r)-arc)/boatLen;
       ts=sm(arcAge,arcAge-1.82,a)*exp(-.11*max(0.,a));
       wiggle=.047*sin(4.78*a+tm*.46)+.024*sin(14.4*a+.84*tm);
    } else {
       ts=sm(wakeDist*1.27,.41,along);
       wiggle=.037*sin(1.337*along-1.377*tm)+.029*sin(4.861*along-1.77*tm);
    }
    float bw=sm(.0,.93,along);
    float lat=beam+bw*wiggle;
    lat+=bw*(turbulence*.826+.077*(b.g-.32)+.128*(a.b-.5));
    float stem=sm(-.438,-.173,along);
    float s=max(.0,along);
    float gunwale=(.097+.068*stem)+.205*min(1.11,s);
    float wav=abs(lat);
    float w=abs(wav-gunwale+.117*turbulence);
    float ao=smoothstep(.01,.21,wav)+sm(.29,.44,along);
    float curveWeight=.033+.047*min(2.3,s);
    float foil=sm(curveWeight*1.54,.0,w)*(.84+.24*sm(.344,.0,along))*exp(-.391*s);
    float kelvin=sm(.107+.03*min(1.3,s),.0,abs(wav-(.103+.347*s)))*(.62+.27*b.b)*exp(-.79*s);
    float pulse=.072*sin(tm*5.7+along*11.)+.17*(a.g-.249)+.12*(b.g-.25)+.06*(fleck.r-.49);
    float trail=sm(.251+.104*min(1.68,s),.0,wav+pulse*.68)*sm(-.124,.56,along);
    float collar=.31*sm(.16,.0,w)*sm(.427,-.22,along);
    float mask=sm(.413,.057,abs(B.z)+.013)*sm(1.14,.52,along)+sm(.27,.97,along);
    float detail=sm(.167,.731,.637*b.b+.513*c.b+.323*fleck.g-.075+.28*turbulence);
    float wakeMod=day==0?.309:.018*sm(1.873,.481,s);
    if(shot==4 || shot==10)wakeMod*=.57;
    if(arc>0.)wakeMod*=sm(.76,.13,along)*.631;
    if(shot==10)wakeMod*=sm(.994,.312,unit);
    float opacity=(foil*.69+kelvin*.54+collar+trail*(.317+.741*sm(.14,1.29,s)))*stem*sat(mask);
    float lather=sm(.032,.61,.5*b.g+.41*c.g+.276*fleck.g+.23*detail-.056);
    float splashiness=.827*sm(.32,.005,w)*sm(.67,.32,abs(along))*stem*sm(.157,.011,abs(B.z+.025));
    float bubbles=(churn*.29+lather*.82)*(.564+.717*detail);
    white+=((opacity*ts*sat(ao)*bubbles+.78*splashiness*detail)*wakeMod);
    if(day==1){
       // A folded piece of paper stirs fine bubbles at the waterline.
       // They detach into small patches, with no white streak astern.
       float trace=exp(-sq((abs(lat)-.093+.021*churn+.037*turbulence)/.076)-sq((along-.041)/.38));
       float flecks=sm(.356,.923,.59*c.g+.381*b.g+.416*fleck.g+.121*churn);
       white+=.121*trace*flecks*sm(-.44,-.163,along)*sm(.157,.016,abs(B.z+.048));
    }
    if(arc>.0){
       // History in the frame of the water. Curl noise advects foam
       // released at the two shoulders on the preceding lap around the bowl.
       float aa=atan(-p.x,p.y+arc)-(.547-.696*unit);
       if(aa<-.177)aa+=TAU;
       float ax=unit*5.78376-aa*arc;
       float by=length(p.xy+vec2(.0,arc))-arc;
       float blendIn=sm(.0,.55,aa);
       vec2 rotvec=vec2(-sin(aa+.547-.696*unit),cos(aa+.547-.696*unit));
       float wobble=dot(p.xy-par,rotvec);
       vec2 windage=vec2(.054*(b.b-.48)+.123*turbulence,
         .38*wobble+.241*turbulence+.021*(c.b-.47)+.044*(b.g-.32));
       vec2 xy=vec2(ax,by)+windage*(.16+.84*blendIn);
       vec3 uvw=vec3((xy+vec2(49.,2.106))/vec2(58.,4.212),(unit*24.+.5)/25.);
       vec2 particle=textureLod(arcFoam,uvw,0.).rg;
       float presence=sm(arcAge,arcAge-1.21,aa)*sm(-.143,-.04,aa)*sm(2.09,1.62,abs(by));
       float memory=sm(.32,3.85,age);
       vec2 haze=textureLod(arcFoam,uvw+vec3(.00051,.016,0.),0.).rg+
          textureLod(arcFoam,uvw-vec3(.00051,.016,0.),0.).rg;
       float edgefoam=.25*particle.g+.76*particle.r;
       float oldfoam=memory*(.397*haze.r+.066*haze.g+.518*particle.r);
       edgefoam+=min(.252,oldfoam);
       float patchValue=sm(.056,.42,edgefoam+(.114*turbulence-.021)*(1.+.32*blendIn));
       float streaks=sm(.04,.74,.27*churn+.29*detail+.86*lather+.123*c.g+.211*turbulence);
       float bright=.26+.233*exp(-age*1.23)-.039*memory;
       float turbidity=presence*.032*memory*sm(.0,.192,oldfoam)*(.39+.574*churn);
       white*=.446+.218*presence;
       white+=turbidity+presence*bright*(.319+.69*patchValue)*edgefoam*(.257+.991*streaks);
    }
 }
 float cosLight=dot(sun,n);
 float bl=sm(-.64,.61,cosLight);
 vec3 q=day==0?mix(vec3(.093,.166,.239),vec3(.527,.724,.887),bl*.6+.19):mix(vec3(.271,.314,.42),vec3(1.74,1.12,.657),bl*.74+.219);
 diffuse=q*(.573+.722*micro+.363*b.g)*(.72+.4*n.z);
 return sat(white);
}
void main(){
 vec3 p=worldpos;
 vec3 rd=normalize(p-eye),V=-rd;
 float d=length(p-eye);
 vec2 u0=fftUV(param,period.x,textureSize(n0,0));
 vec2 u1=fftUV(param,period.y,textureSize(n1,0));
 vec2 u2=fftUV(param,period.z,textureSize(n2,0));
 vec2 u3=fftUV(param,period.w,textureSize(n3,0));
 vec4 a=texture(n0,u0),b=texture(n1,u1),c=texture(n2,u2),e=texture(n3,u3);
 vec3 low=cross(lowX,lowY);
 vec3 nl=normalize(low);
 vec2 grad=a.xy/max(.32,a.z)+b.xy/max(.39,b.z)+c.xy/max(.43,c.z)+e.xy/max(.4,e.z);
 vec3 n=normalize(nl+vec3(grad,0.));
 float waveThread=0.;
 if(showBoat!=0){
   vec2 forward=normalize(model[0].xy);
   vec2 side=vec2(-forward.y,forward.x);
   vec2 u=p.xy-boat.xy;
   float along=-dot(u,forward)/boatLen;
   float lat=dot(u,side)/boatLen;
   if(day==1){
       vec2 derivative;
       waveThread=kelvin(u,forward,side,boatLen,derivative);
       n=normalize(n+vec3(derivative,.0));
   }
   if(day==0 && along>-.47 && along<6. && abs(lat)<2.){
      float w=abs(lat)-.132-.22*along;
      float hull=exp(-sq(w)/.0083-sq((along-.04)/.43))*sm(.207,.061,abs(p.z-boat.z)/boatLen);
      float r=length(vec2(along+.39,lat*1.18));
      float p0=sin(79.*w-6.58*tm)*exp(-sq((w+.081)/.129)-max(along,0.)*.66);
      float p1=sin(64.*r-tm*8.87)*exp(-sq(w/.279)-max(along,0.)*.716);
      float spec=sm(-.48,-.23,along)*(day==1?.721:1.);
      n=normalize(n+vec3((sign(lat)*side*(.19*hull+.105*p0)+forward*.034*p1)*spec,.0));
   }
 }
#ifdef WET_PAPER
 vec2 neck;
 n=waterSkin(p,n,neck);
#endif
 float jac=low.z*.89+.11-.88*(1.-a.w)-.55*(1.-b.w)-.22*(1.-c.w);
 float curve=texture(d0,u0).w+.616*texture(d1,u1).w+.241*texture(d2,u2).w;
 vec3 nb=normalize(nl+vec3(a.xy+b.xy*.42,0.));
 vec3 nOrg=n;
 float nv=dot(n,V);
 n=normalize(n+V*max(.0,-nv+.004));
 float coverage=clamp(1.-dot(nOrg,nb),0.,1.);
 float rough=.052+.085*coverage+.043*smoothstep(5.,81.,d);
 if(day==1)rough=.0167+.0173*sm(4.,63.,d)+coverage*.022;
 nv=sat(dot(n,V));
 vec3 R=reflect(rd,n);
 float f=fresnel(max(.019,nv));
 // Reduce horizon leakage into the backs of steep waves
 float occ=sm(-.21,.083,dot(R,nb))*sm(-.37,.081,R.z);
 float visible=sm(-.59,.174,dot(V,nb));
 vec3 ir=normalize(vec3(R.xy,max(.005,R.z)));
 vec3 ref=viewsky(ir,1.3+rough*11.);
 vec3 dark=day==0?vec3(.0005,.0019,.0046):vec3(.022,.03,.046);
 ref=bounceWall(p,ir,ref);
 float ridge=.0;
 if(day==1)ref=islandRef(p,R,ref,rough,ridge);
 ref=mix(dark,ref,occ*.893+.054);
 float reflection=0.;
#ifdef WET_PAPER
 ref=reflectedHull(ref,p,R,reflection);
#else
 ref=inwater(ref,p,R,reflection);
#endif
 float key=cloudShade(vec3(p.xy,0.));
 float strength=day==0?.48+.67*key:mix(penumbra(p),sunlight(p,n,.026),.103);
 vec3 reflectSun=day==0?vec3(.123,.178,.279):vec3(1.,.488,.081)*.772;
 float broad=specular(V,sun,n,rough*.66)*fresnel(sat(dot(V,normalize(V+sun))));
 vec3 spec=reflectSun*(broad*strength);
 float glow=pow(sat(dot(R,sun)),day==1?138.:54.);
 float high=sm(-.339,1.26,p.z);
 float slope=sm(.5,-.25,dot(sun,nb));
 float forward=pow(sat(dot(rd,sun)),5.);
 float transmit=high*(.91*slope+.22)*(.28+1.12*forward)*sm(.91,.15,jac+.03);
 vec3 waveCol=mix(vec3(.00048,.00266,.0052),vec3(.0038,.0208,.0258),sat(.124+.495*nb.z+.36*high));
 waveCol+=vec3(.007,.201,.198)*transmit*strength;
 if(day==1)waveCol=vec3(.026,.046,.061)*(.43+.58*strength)+.36*waveCol;
 vec3 skyReflection=ref*max(f,reflection*.39);
 if(day==1)skyReflection=ref*max(.287*reflection,f+.238*(1.-f)*sm(.793,.0,nv));
#ifdef WET_PAPER
 float paperF=f+.109*(1.-f)*sm(.841,.0,nv);
 skyReflection=mix(skyReflection,ref*paperF,reflection);
#endif
 vec3 water=waveCol*(1.-f)+skyReflection+spec;
 water+=glow*vec3(.079,.021,.003)*float(day);
 if(day==1)water+=vec3(.014,.034,.046)*sat(1.-nv)*.44;
 water*=mix(.66,1.,visible);
 // shadow under the damp keel
 vec3 B=inverseBoat*(p-boat)/boatLen;
 float contact=showBoat!=0?exp(-max(0.,abs(B.y)-.063)*9.-max(0.,abs(B.x)-.239)*11.-max(0.,abs(B.z)-.12)*13.):0.;
 water*=1.-contact*(day==1?.417:.67);
#ifdef WET_PAPER
 // The paper blocks the incident sky below it. It does not cast its own
 // shadow on rays leaving its lit surface after a specular reflection.
 float recover=1.-contact*.417;
#endif
 // The pressure field catches the sky and sun via its normal.
 vec3 sunDir=inverseBoat*sun;
 if(showBoat!=0 && dot(B,B)<256.&&dot(sunDir,B)<.15){
   vec3 surfaceN;float material;
   if(day==1){
     vec2 j=gl_FragCoord.xy+jitter*393.91;
     vec2 p=(vec2(rand(j),rand(j.yx+343.77))-.5)*vec2(.166,.074);
     sunDir=normalize(sunDir+p.x*vec3(-sunDir.y,sunDir.x,.0)+vec3(.0,.0,p.y));
   }
   float t=rayboat(B,sunDir,surfaceN,material);
   if(day==0)water*=mix(vec3(1.),vec3(.467,.469,.477),sm(4.33,1.34,t));
   else water*=mix(vec3(1.),vec3(.671,.641,.629),sm(1.89,.067,t));
#ifdef WET_PAPER
   recover*=1.-.354*sm(1.89,.067,t);
#endif
 }
#ifdef WET_PAPER
 water+=skyReflection*(1.-recover)*reflection*lap.w;
 // Very small forward-scattered glints on the curved, illuminated
 // side of the contact ripples. No colour is added in the far wake.
 water+=curlWater*neck.y*mix(vec3(.043,.073,.116),vec3(.293,.154,.056),strength)*(.46+.66*forward);
#endif
 vec3 diffuse;
 float scum=whitecaps(param,p,n,jac,curve,d,high,diffuse);
 if(day==1 && islandMode==1){
    float sd=nearShore(p.xy,sm(12.,108.,d)*1.861+.257);
    if(sd<2.634){
       float s=textureLod(foam,p.xy*.33+.003*tm,sm(17.,63.,d)).x;
       vec3 a=textureLod(foam,vec2(p.x+.08*p.y,p.y)*.941-tm*.0147,sm(8.,37.,d)*1.261).rgb;
       float bank=sm(.637,.0,sd-.091*(s-.32));
       float foam0=sm(.269,.0,sd-.13*(s-.32))*(.221+.779*sm(.28,.829,a.g+.39*a.r));
       float ring=sm(.061,.0,abs(sd-(.537+.27*s+.08*a.r+.083*sin(2.41*tm+p.x))));
       float layer=shot==24?sm(.672,.991,curtain):1.;
       float occluded=sm(1.572,.0,sd)*.56+bank*.21;
       water*=1.-occluded*layer;
       water+=vec3(.083,.154,.188)*bank*layer*(.19+.47*strength);
       scum+=layer*(.361*foam0+.173*ring*a.g*sm(.31,.77,s));
    }
 }
 diffuse*=max(day==1?.337:.0,strength);
 vec3 col=mix(water,diffuse,scum*(1.-contact*.91));
 if(day==0)col*=1.+burst*(.73+.57*sat(dot(n,vec3(.5,.40,.7))));
 if(shot==10){
    float end=sm(.49,.999,unit);
    // The last two tenths of a second look through a calmer layer.
    // Broad reflection of the warm timber frame, broken by cool mullions.
    float level=sm(.699,.978,unit);
    vec2 S=(p.xy-boat.xy);
    float flick=dot(grad,vec2(.32,.13));
    vec2 band=textureLod(foam,p.xy*.097+vec2(.083,-.047)*tm,2.824).rb;
    vec2 bend=.094*(band-.5)+.012*sin(vec2(3.91,3.07)*p.y+1.811*p.x-tm);
    vec3 nplane=normalize(mix(n,nl,level*.819)+vec3(bend*(.083+.57*level),0.));
    float side=sm(-4.1,3.8,S.x);
    vec3 rip=mix(vec3(.017,.048,.089),vec3(.053,.077,.081),side);
    rip+=nplane.x*vec3(.032,.049,.053)+nplane.y*vec3(.022,.016,.008);
    float fleck=sm(.07,.45,R.z)*pow(sat(dot(R,safe(vec3(-.66,.01,.79)))),3.);
    rip+=vec3(.088,.076,.073)*fleck*(.33+.561*ripples(p.xy,tm).x);
    // The lattice and skylight lie on a ceiling six scene units above
    // the water. Their perspective, angle and spacing are those of the
    // opening of the following shot. Only reflected rays see the windows.
    vec2 ripple=vec2(sin(2.14*p.y+.741*p.x+.473*tm)+.614*cos(4.71*p.x-4.37*p.y+.319*tm),
                     cos(2.193*p.x+.913*p.y-.23*tm)+.713*sin(3.917*p.y+1.87*p.x-.573*tm));
    vec2 wire=vec2(sin(8.116*p.x-6.731*p.y+1.13*tm),cos(6.781*p.x+8.61*p.y+1.31*tm));
    float wrinkle=sin(3.917*p.x-1.347*p.y+tm*.714);
    vec3 reflecting=normalize(nl+vec3(ripple*.0313+.167*bend+wire*(.0041+.0034*wrinkle),0.)+(.011+(1.-level)*.22)*(n-nl));
    vec3 ray=reflect(rd,reflecting);
    vec2 pane=p.xy+ray.xy*(6.-p.z)/max(.17,ray.z);
    vec4 rp=vec4(pane,-6.,1.);
    float clipW=dot(rp,vec4(-.000047,.28357,-.95895,15.75642));
    vec2 win=.5+.5*vec2(dot(rp,vec4(2.67531,.47328,.13982,-5.61565)),
                          dot(rp,vec4(-.987,5.13097,1.51733,-1.02969)))/max(2.,clipW);
    vec2 grid=win-vec2(.415,.546);
    grid.y*=.5;
    float bar=grid.x*.568-grid.y*.823;
    float slide=grid.x*.823+grid.y*.568;
    float slot=sm(.0134,.0081,abs(bar))*sm(.253,.044,abs(slide+.061));
    float gap=sm(.0078,.0031,abs(bar-.024))*sm(.18,.033,abs(slide-.166));
    float hole=sm(.0074,.0044,abs(bar+.036))*sm(.19,.04,abs(slide-.249));
    float farSlat=sm(.0141,.0062,abs(bar+.0851))*sm(.227,.017,abs(slide+.323));
    float highSlat=sm(.0184,.0062,abs(bar+.301))*sm(.237,.047,abs(slide+.103));
    vec2 crossbar=(win-vec2(.273,.618))*vec2(1.,.5);
    float sash=sm(.0049,.0027,abs(crossbar.x+.117*crossbar.y))+
               sm(.0043,.0024,abs(crossbar.y-.16*crossbar.x));
    float white=sm(1.,.68,length(crossbar*vec2(42.,41.)))*(.067+.814*sat(sash))+
                sm(1.,.721,length((win-vec2(.854,.438))*vec2(66.,25.)))+
                sm(1.,.7,length((win-vec2(.196,.88))*vec2(48.,34.)))+
            .37*sm(1.,.67,length((win-vec2(.221,.107))*vec2(24.,9.)));
    float halfLight=sm(.023,.009,abs(bar+.178))*sm(.19,.067,abs(slide+.43));
    float bars=sm(.961,.631,abs(sin(49.8*slide+.66)));
    vec3 reflection=vec3(.719,.416,.189)*((slot+gap+hole)*(.196+.715*bars)+farSlat*(.14+.67*bars)+highSlat*bars);
    reflection+=vec3(.511,.829,1.11)*(white+halfLight*.373);
    rip+=reflection*sm(.61,.21,abs(bar))*(.83+.24*band.x)*(1.-realWindow);
    col=mix(col,rip*(1.-contact*.66)+col*.39,end*.86);
 }
 color=vec4(day==1?recede(col,p,rd,d):air(col,p,rd,d),1.);
}
