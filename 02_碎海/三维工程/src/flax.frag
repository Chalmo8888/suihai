in vec3 wp,wn,lp;
in vec2 tex;
flat in int part;
out vec4 color;
vec3 paperGrain(vec2 uv,float outside){
 vec3 f=texture(washi,uv*3.26).rgb;
 vec3 coarse=texture(washi,uv*1.06).rgb;
 vec3 fiber=texture(washi,uv*6.4+.51).rgb;
 vec3 base=vec3(.823,.747,.621)*(.393+.52*f.x+.314*fiber.z+.192*coarse.z);
 if(shot==0){
    vec3 threads=texture(washi,twist(-.515)*uv*vec2(1.12,2.71)).rgb;
    float weave=.68+.51*threads.y+.15*f.z;
    base*=weave;
 }
 // Mottled areas of absorbed moisture below the water line
 float strand=coarse.g*.35+f.b*.54+.31*fiber.x;
 float wet=sm(.043,-.02,uv.y+strand*.046-.015);
 base*=1.-wet*(.23+.19*coarse.r);
 return base*dye(uv,outside);
}
vec3 lenslet(vec3 v,vec3 n,vec3 behind){
 vec3 r=reflect(-v,n);
 float cosR=sat(dot(v,n));
 float f=.02037+.87*pow(1.-cosR,3.68);
 vec3 a=viewsky(normalize(vec3(r.xy,abs(r.z))),.47)*(r.z<0.?.112:1.);
 vec3 t=refract(-v,n,.75018);
 vec2 uv=lp.xz+(inverseBoat*t).xz*(part==7?.026:.0057);
 vec3 tint=behind;
 vec3 key=day==0?vec3(1.261,1.293,1.55):vec3(3.5,2.3,1.29);
 float spec=pow(sat(dot(r,sun)),155.)*3.4;
 vec3 glint=pow(sat(dot(r,normalize(vec3(-.62,-.374,.865)))),182.)*key;
 vec3 skyLens=viewsky(normalize(vec3(t.x,-t.y,-t.z)),1.);
 float edge=pow(1.-cosR,1.87);
 if(part==7){
    vec3 ray=normalize((inverseBoat*t)-(inverseBoat*n)*1.26);
    vec3 norm=inverseBoat*n;
    vec3 A=normalize(vec3(.839,.429,.0));
    vec3 B=normalize(cross(normalize(vec3(.429,-.839,-.335)),A));
    // The deformed water lens reverses the distant landscape
    vec3 vLocal=inverseBoat*v;
    vec3 face=normalize(vec3(.429,-.839,-.335));
    vec3 tangent=normalize(cross(vec3(0.,0.,1.),vLocal));
    vec3 up=cross(vLocal,tangent);
    vec2 uv=-vec2(dot(norm,tangent),dot(norm,up));
    uv*=.916+.194*dot(uv,uv);
    vec2 lens=vec2(.656,.546)+uv*vec2(.313,.805)+vec2(.088*(unit-.18),-.079*(unit-.18));
    lens.y=clamp(lens.y,.006,.998);
    vec3 blue=texture(qing,lens).rgb;
    float height=sm(-.61,.74,dot(norm,B));
    vec3 ink=mix(vec3(.002,.006,.023),vec3(.083,.247,.384),sm(.00,.53,blue.r));
    ink=mix(ink,vec3(.48,.74,.887),sm(.472,.998,blue.r));
    ink=mix(ink,skyLens,.113)*(.17+1.09*height);
    vec3 bend=behind*.73+.13*vec3(.16,.25,.52);
    float slit=pow(sat(dot(r,normalize(vec3(.276,-.468,.831)))),73.);
    float rimBand=sm(.51,.165,cosR);
    tint=mix(bend*.304,ink,.864*sm(.27,.73,cosR));
    tint*=.609+.47*sm(-.24,.82,dot(norm,B));
    tint+=vec3(.977,.903,.76)*1.21*(.673+.57*dot(norm,A))*exp(-sq((cosR-.266)/.077))*sm(.119,-.257,dot(norm,B));
    tint+=vec3(.286,.442,.626)*.433*sm(.009,.386,cosR)*sm(.691,.322,cosR);
    tint+=.053*behind*(1.-cosR);
    tint+=vec3(1.62,1.132,.636)*.35*sm(.37,.941,-dot(norm,B))*sm(.05,.73,cosR);
    tint+=key*(.42*slit+1.16*pow(slit,5.));
    f+=.18*height*(.48+.52*edge);
    tint+=vec3(1.218,1.177,1.093)*1.32*exp(-sq((cosR-.413)/.027))*sm(-.61,-.96,dot(norm,tangent));
    tint+=vec3(.43,.638,.945)*.794*exp(-sq((cosR-.563)/.172))*sm(.41,.91,dot(norm,tangent))*height;
    tint+=key*.831*pow(sat(dot(r,normalize(vec3(-.193,-.631,.759)))),1027.);
    tint+=.211*behind*sm(.731,.493,cosR);
    tint*=1.-.391*sm(.11,.02,cosR);
    if(shot==0){
       // Trace the refracted ray to the actual folded facet. Recover
       // fibres and the red seal on the same moving patch of paper.
       vec3 d=inverseBoat*t;
       float plane=dot(lp-vec3(.319,0.,-.077),face)-.00071;
       float thickness=clamp(-plane/min(-.064,dot(d,face)),.0,.06);
       vec2 hit=(lp+d*thickness).xz;
       vec3 wetPulp=textureLod(washi,hit*3.26,.87).rgb;
       vec3 pigments=dye(hit,1.);
       vec3 paper=(vec3(.387,.221,.109)+vec3(.063,.072,.093))*(.231+1.162*wetPulp.x)*pigments;
       vec2 nn=vec2(dot(norm,tangent),dot(norm,up));
       float b=dot(norm,B);
       float window=sm(.267,-.611,b);
       float band=sm(.055,.311,cosR)*sm(.735,.219,cosR);
       float farRim=sm(.369,.836,abs(nn.x));
       float warm=.71*window+.201*farRim;
       float absorb=1.-exp(-max(.0,thickness)*251.);
       tint=mix(tint,paper*(.63+.63*absorb),sat(.038+.726*window*window+.84*band)*(.785+.215*warm));
       // A thin line of light refracted by the meniscus. The amount of
       // pigment passing through it changes as the bead crosses the seal.
       float arc=.421+.095*nn.x-.113*nn.x*nn.x;
       float caust=exp(-sq((cosR-arc)/(.018+.032*window)));
       float frag=sm(.21,.81,wetPulp.z);
       tint+=vec3(1.006,.794,.622)*mix(vec3(.814),pigments,.63)*(.39+1.01*frag)*window*caust;
       tint+=.46*paper*window*exp(-sq((cosR-.59)/.044));
       tint*=1.-.46*band*window;
       float thickLine=exp(-sq((cosR-(.457-.043*nn.x+.093*nn.x*nn.x))/.051));
       float transfer=sm(-.09,-.72,b);
       tint+=vec3(.33,.613,.859)*.487*transfer*thickLine;
       vec3 white=vec3(1.318,1.051,.681);
       float rayLine=cosR-.358+.102*nn.x-.036*sq(nn.x);
       float slit2=exp(-sq((nn.x-.318-.039*sin(unit*8.42))/.116));
       float slit3=exp(-sq((nn.x+.372-.187*sin(unit*7.86))/.31));
       vec3 streak=exp(-pow(abs((vec3(rayLine)+vec3(-.009,.0,.009))/.041),vec3(2.)));
       tint+=white*streak*transfer*(.237+3.61*slit2+.874*slit3)*(.561+.61*frag);
       tint+=vec3(.643,.719,.891)*transfer*exp(-sq((rayLine+.094)/.018))*.67;
       // Two internal reflections soften into each other as the contact
       // angle changes. Carry the reflected vermilion into the lower lobe.
       vec2 echo=(lp+.0087*(inverseBoat*reflect(t,-n))).xz;
       vec3 ink2=dye(echo,1.);
       float inner=exp(-sq((b+.532+.081*nn.x+.029*sin(unit*15.+7.*nn.x))/.183));
       tint*=vec3(1.)-.232*transfer*sm(.17,.64,cosR);
       tint=mix(tint,vec3(.414,.296,.198)*ink2,.54*inner*sm(.323,.88,cosR)*sm(.03,.826,1.-ink2.g));
       float clouds=sm(.18,.74,cosR)*sm(.84,.473,cosR);
       tint+=.159*paper*clouds*(.31+abs(nn.x));
       float w=sm(.66,.883,abs(nn.x))*sm(-.33,.433,b);
       tint+=w*vec3(.29,.412,.605)*(.14+.851*exp(-sq((cosR-.39)/.041)));
       float hot=pow(sat(dot(r,normalize(vec3(-.142,-.576,.802)))),934.);
       vec3 ice=vec3(.968,1.152,1.413);
       tint+=ice*(3.12*hot+.53*exp(-sq((cosR-.178)/.024))*sm(.49,.711,b));
       // Reflect the soft horizon through a finite angular aperture.
       a=viewsky(normalize(vec3(r.xy,abs(r.z))),.47)*mix(.112,1.,sm(-.067,.067,r.z));
       f*=.823+.225*sm(.024,.42,cosR);
       // Slim cool reflection flanking the bright broad key.
       vec3 card=normalize(vec3(-.556,-.295,.731));
       float distance=dot(r,card);
       vec3 side=normalize(cross(card,vec3(0.,0.,1.)));
       vec3 upright=cross(side,card);
       float sheen=sm(.21,.17,abs(dot(r,upright)))*sm(.051,.034,abs(dot(r,side)))*sm(.66,.98,distance);
       tint+=key*(1.05*sheen+.15*pow(sat(distance),181.));
    }
    spec+=pow(sat(dot(r,normalize(.07*v+vec3(-.311,.819,.61)))),1464.)*14.;
 }
 float top=sm(-.1,.71,n.z);
 float caustic=sm(.0,-.367,n.z)*sm(.4,.92,cosR);
 float sunlit=pow(sat(dot(safe(r+vec3(.16,.43,.112)),vec3(.0,.0,1.))),37.);
 vec3 col=mix(tint*(.966-edge*.85-.47*top),a,f)+key*(.16*caustic+spec);
 col+=top*skyLens*.17+.89*glint+key*sunlit*.58;
 if(part==7)col+=key*.711*pow(sat(dot(r,normalize(vec3(.892,-.408,.346)))),383.);
 return col;
}
float panelOcclusion(vec3 p,vec3 n){
 float inside=sm(.032,-.097,dot(n,vec3(0.,p.y,.0)));
 float upper=sm(.0,.157,p.z);
 float edge=sm(.257,.48,abs(p.x));
 float ao=1.-.76*inside*(1.-upper);
 ao*=1.-.29*sm(.082,.012,abs(p.y))*(1.-edge)*(1.-upper);
 if(part==2)ao*=.48+.54*sm(.03,.168,p.z);
 return ao;
}
void main(){
 vec3 rd=wp-eye;
 float dist=length(rd);
 rd/=dist;
 vec3 n=faceforward(normalize(wn),rd,normalize(wn));
 float outside=sm(.001,-.009,lp.y)*sm(-.025,-.581,(inverseBoat*n).y);
 vec3 albedo=paperGrain(lp.xz,outside);
 bool bead=part>=6;
 vec3 rawN=bead?normalize(mat3(model)*vec3(.429*sign(lp.x),.839*sign(lp.y),-.335)):n;
 vec2 uv=lp.xz*3.26;
 vec3 m=texture(washi,uv).rgb;
 float fheight=m.y*.061+m.z*.024;
 vec3 dx=dFdx(wp),dy=dFdy(wp);
 vec3 s=cross(dy,rawN),t=cross(rawN,dx);
 float det=dot(dx,s);
 vec3 g=s*dFdx(fheight)+t*dFdy(fheight);
 vec3 bumped=safe(abs(det)*rawN-sign(det)*g*.00465);
 vec3 N=normalize(mix(rawN,bumped,.49));
 vec3 local=inverseBoat*rawN;
 float ao=panelOcclusion(lp,local);
 vec3 away,normalhit;float mat;
 float tLight=rayboat(lp+local*.00063,inverseBoat*sun,normalhit,mat);
 float light=sm(.211,.79,tLight);
 float nearlight=sm(0.,.044,tLight);
 float facing=dot(N,sun);
 float sunFacing=sm(-.069,.889,facing);
 float transFacing=sm(.016,.978,-facing);
 vec3 ambient=day==0?vec3(.171,.238,.316):vec3(.237,.328,.483);
 vec3 key=day==0?vec3(1.56,1.673,1.812):vec3(3.31,1.731,.779);
 if(day==0)key*=.79+.36*cloudShade(wp);
 float edge=sm(.267,.482,abs(lp.x));
 float taper=sm(-.037,.15,lp.z);
 float rim=1.-sat(dot(-rd,N));
 float wet=sm(.035,-.04,lp.z-.02*(m.x-.53));
 vec3 transColor=mix(vec3(1.124,.563,.207),vec3(1.175,.841,.462),.49+.48*N.z);
 float film=(.19+.81*taper)*(.45+.91*transFacing)*(.67+.45*edge);
 // Capillary folds; the darker double layer is visible by transmission.
 float folded=sm(.008,.001,abs(lp.x+sign(lp.x)*.46*(lp.z-.094)-sign(lp.x)*.147));
 float flutter=sm(.174,.39,abs(lp.x));
 float thick=(part==1?.843:part==2?.876:1.)*(.89+.224*flutter);
 float halo=max(sm(.006,.0,length(lp.xy-vec2(.5,.0))),sm(.083,.099,lp.z));
 float shadow=.459+.331*nearlight+.21*light;
 vec3 trans=key*transColor*film*thick*shadow*1.12;
 vec3 c=ambient*(.863+rawN.z*.58+.217*rawN.x)*(.74+.2*m.z);
 c+=key*sunFacing*(.17+.83*light)+trans;
 vec3 bounce=mix(vec3(.061,.132,.185),vec3(.337,.184,.084),float(day));
 c+=bounce*(.4+.63*max(0.,-rawN.z));
 c*=albedo*(1.-wet*.229)*ao;
 vec3 sp=reflect(rd,N);
 float spec=.71*pow(sat(dot(sun,sp)),89.)+.12*pow(sat(dot(sun,sp)),14.);
 c+=spec*key*(.56+.88*wet)*shadow;
 c+=key*(.068+.159*taper)*pow(rim,3.)*ao;
 c*=1.-.055*folded;
 // absorption around wet overlapping folds
 float line=abs(lp.z-(.094+pow(abs(lp.x)*2.,2.45)*.061));
 c*=1.-.137*sm(.011,.0,line)*outside;
 c+=vec3(.063,.047,.021)*sm(.014,.009,line)*outside*sm(.362,.487,abs(lp.x));
 if(part==3 || part==4)c+=key*(.121+.317*halo)*(.34+.66*shadow);
 if(shot==0){
    float tt=sm(.149,.861,unit<.02?.01:.01+1.08*sm(.02,.786,unit));
    vec2 d=(lp.xz-vec2(.324-.024*tt+.003*sin(11.*tt)*tt,.113-.098*tt));
    float r=length(d*vec2(1.,.875));
    float tail=sm(.124,.101,lp.z)*sm(-.009,.006,d.y)*sm(.011,.002,abs(d.x-.24*d.y-.003*sin((lp.z-.113)*114.)));
    float cob=sm(.019,.009,r);
    vec3 damp=vec3(.46,.328,.296);
    c*=mix(vec3(1.),damp,sat(.39*tail+.77*cob+.223*sm(.035,.011,r))*outside);
    float stain=sm(.017,.008,length((d+vec2(-.004,.004))*vec2(1.,.831)));
    c*=1.-.718*stain*outside;
    c+=outside*vec3(1.04,.691,.461)*.469*exp(-sq((r-.0134)/.00128))*sm(.003,-.013,d.y)*sm(.01,.001,abs(d.x));
    float rimWet=length((d+vec2(-.0021,.0013))*vec2(1.087,.93));
    float arcPaper=exp(-sq((rimWet-.0159)/.00109))*sm(-.008,-.014,d.y);
    float grad=sm(.016,.0005,abs(d.x-.0008));
    c+=outside*(.019+.249*grad*grad)*vec3(1.314,.907,.483)*arcPaper;
    float twilight=.112+.83*sm(.086,.124,lp.z+.58*(.333-lp.x));
    c*=mix(vec3(.419,.443,.474),vec3(1.01,.912,.76),twilight+sm(.493,.99,unit)*.45);
 }
 if(day==0)c*=1.+burst*1.63;
 if(bead)c=lenslet(-rd,n,c);
 if(day==1 && !bead){
    float e=sm(.441,.546,abs(lp.x));
    c*=vec3(1.014,1.074,1.266)*(.871+.372*taper);
    c+=key*(.028+.261*sm(.029,.122,lp.z))*(.519+.923*sm(.014,.48,abs(lp.x)));
    float up=sm(.0,.046,lp.z)*sm(.091,.174,lp.z);
    if(shot==29){
       c+=key*(.323+.943*up)*ao*max(.471,sm(.0,.31,rawN.z));
       c*=mix(.48,1.21,taper);
    }
 }
 if(shot==10){
    c*=mix(vec3(1.),vec3(1.171,.793,.416),sm(.42,.94,unit));
    float window=sm(.694,.981,unit)*(.14+.86*sm(.341,.0,abs(lp.x)));
    c+=window*vec3(.187,.117,.057)*(.81+.17*ao);
 }
 color=vec4(air(c,wp,rd,dist),1.);
}
