in vec3 P,N;
in vec2 tex;
in float contact;
flat in int k;
out vec4 color;
uniform sampler2D stone,sand,moss,bark,granite,strata;
uniform int reflection;
vec3 triplanar(sampler2D map,vec3 p,vec3 n){
 vec3 w=pow(abs(n),vec3(4.18));
 w/=max(.0001,w.x+w.y+w.z);
 vec3 a=texture(map,p.yz).rgb;
 vec3 b=texture(map,p.xz).rgb;
 vec3 c=texture(map,p.xy).rgb;
 return a*w.x+b*w.y+c*w.z;
}
vec3 glaze(vec2 uv,out float wet,out float fine){
 vec2 a=uv;
 a.y=clamp(a.y,.002,.998);
 vec3 p=texture(qing,a).rgb;
 vec3 v=texture(kilnTex,uv*vec2(1.612,.857)).rgb;
 vec3 crack=texture(kilnTex,uv*vec2(.881,.483)+vec2(.12,.36)).rgb;
 float val=pow(max(.0,p.r),.714);
 vec3 ink=mix(vec3(.001,.019,.086),vec3(.014,.094,.269),sm(.0,.18,val));
 ink=mix(ink,vec3(.147,.289,.477),sm(.183,.679,val));
 ink=mix(ink,vec3(.861,.874,.897),sm(.483,1.,val));
 float veins=.83*sm(.024,.493,crack.x)+.46*sm(.026,.317,v.x);
 float mote=sm(.021,.84,v.b);
 ink*=clamp(.919-.311*veins-.74*mote+.128*v.g,.31,1.061);
 fine=v.g+.41*veins; wet=.069+.098*veins+.027*v.g;
 return ink;
}
vec3 glints(vec3 h,vec3 n,float r){
 float w=sat(dot(n,h));
 float a=r*r;
 float d=a/(PI*sq(w*w*(a-1.)+1.));
 return vec3(d);
}
void main(){
 if(reflection==1 && P.z<-.09)discard;
 vec3 v=normalize(eye-P);
 float dist=length(eye-P);
 vec3 raw=normalize(N);
 bool leaf=k==4;
 bool rock=k==0;
 bool body=k==1;
 bool edge=k==2;
 vec3 n=dot(raw,v)<.0 && !leaf?-raw:raw;
 vec3 c=vec3(.16,.162,.154);
 float gloss=.531;
 float ao=contact;
 float wet=sm(.843,.0,P.z);
 vec3 auxN=n;
 if(rock){
    vec3 u=P*vec3(.278,.29,.213);
    vec3 al=triplanar(stone,u,n);
    vec3 stain=triplanar(moss,u*1.887,n);
    vec3 rock0=triplanar(granite,u*.461,n);
    float m=.39*al.r+.39*al.g+.22*al.b;
    float band=tex.y;
    vec3 strat=triplanar(strata,u*vec3(.436,.451,.366),n);
    vec3 base=mix(al,rock0,.193+.16*band);
    base*=.561+.837*sm(.0,.52,strat.g);
    vec3 pitted=triplanar(sand,u,n)*2.-1.;
    n=normalize(n+.311*vec3(pitted.x,pitted.y,pitted.z-.82));
    float height=sat(.54+.561*n.z);
    float weighted=sm(.671,.968,.65*height+.17*band+tex.x*.21+.092*stain.g);
    vec3 mineral=base*vec3(.393,.587,.912)*(.43+.65*band);
    vec3 vines=stain*vec3(.176,.313,.175);
    c=mix(mineral*vec3(1.06,1.12,1.17),vines,weighted*.816)*mix(1.,.682,wet);
 c*=1.491;
    gloss=.378+.34*weighted;
 }else if(body){
    float detail;
    c=glaze(tex,gloss,detail);
    float seam=sm(1.49,.0,distance(P,vec3(-9.87,-1.836,11.816)));
    c*=1.-.56*seam;
    vec3 bump=triplanar(sand,P*.317,n)*2.-1.;
    n=normalize(n+.044*(bump-vec3(.0,.0,.84))+.031*(detail-.5));
 }else if(edge){
    vec3 q=triplanar(strata,P*.37,n);
    vec3 p=triplanar(sand,P*.73,n);
    c=vec3(.666,.539,.361)*(.59+.62*sat(q.r*2.42)+.064*p.x);
    n=normalize(n+.316*vec3(p.xy-.5,p.z-.81));
    gloss=.397;
 }else if(k==3){
    vec3 a=texture(bark,tex*vec2(1.62,1.21)).rgb;
    vec3 b=texture(bark,tex*vec2(4.192,2.74)+.24).rgb;
    float channel=sm(.023,.296,b.r);
    float grain=.11*channel+.051*sm(.0,.34,a.r);
    vec3 da=dFdx(P),db=dFdy(P);
    vec3 ua=cross(db,n),ub=cross(n,da);
    vec3 perturb=dFdx(grain)*ua+dFdy(grain)*ub;
    float determinant=dot(da,ua);
    n=safe(abs(determinant)*n-sign(determinant)*perturb*.082);
    c=a*vec3(.828,.664,.481)*(.533+.823*channel);
    c+=vec3(.011,.007,.004);
    gloss=.627;
 }else if(k==4){
    c=mix(vec3(.016,.041,.037),vec3(.112,.181,.067),sat(tex.x*.62+tex.y*.256));
    c*=.614+.976*tex.y;
    gloss=.483;
 }
 float nl=sat(dot(n,sun));
 float transmission=leaf?sm(-.234,.774,-dot(n,sun)):0.;
 float slope=sat((n.z+1.)*.5);
 float key=sunlight(P,auxN,leaf?.0027:body?.016:.041);
 float gate=key*(.93+.067*sm(-.192,.616,dot(raw,sun)));
 float mu=sat(dot(sun,-v));
 vec3 h=normalize(v+sun);
 float nh=sat(dot(n,h));
 float nv=sat(dot(n,v));
 float facing=pow(1.-nv,3.91);
 float fres=.04+.811*pow(1.-sat(dot(v,h)),5.);
 vec3 lamp=vec3(5.721,2.704,.856);
 vec3 hemi=mix(vec3(.133,.149,.196),vec3(.633,.688,.872),slope);
 vec3 bounce=vec3(.429,.233,.086)*(.38+.51*sm(.731,-.123,n.z))*(.431+.61*pow(mu,3.));
 vec3 skyColor=hemi*ao;
 float cavity=(1.-exp(-max(.0,P.z)*.816));
 float contactShadow=body?.773+.221*cavity:.589+.411*cavity;
 vec3 penumbra=(skyColor+bounce)*contactShadow;
 float edgeZ=sm(.0,.937,-n.y)*sm(4.,14.,P.z);
 vec3 ambient=c*penumbra;
 vec3 direct=c*lamp*nl*gate;
 vec3 R=reflect(-v,n);
 if(body){
    float lit=sm(.12,.713,-dot(raw,sun));
    vec3 ss=vec3(.346,.162,.038)*(.167+.744*edgeZ+.096*lit);
    ambient+=ss*c;
 }
 if(edge){
    ambient+=c*vec3(.39,.189,.043)*.38;
    direct+=lamp*vec3(.361,.309,.197)*pow(sat(dot(-v,sun)),7.)*key;
 }
 if(leaf){
    vec3 through=vec3(.247,.197,.047)*(.43+.571*tex.x);
    direct+=through*gate*transmission*lamp*(.29+1.42*pow(mu,4.));
    ambient*=.966;
    ambient+=vec3(.018,.027,.019)*sm(-.3,.936,n.z)*ao;
    direct+=vec3(.684,.467,.169)*pow(1.-sat(dot(n,v)),2.37)*pow(mu,9.)*key*(.31+tex.x);
 }
 float guard=sm(-.24,.061,nl);
 vec3 glossCol=lamp*glints(h,n,gloss)*(fres*gate*sat(dot(n,sun))*.46);
 float top=sat(.5+.65*R.z);
 vec3 refl=viewsky(normalize(vec3(R.xy,max(.006,R.z))),2.+gloss*5.)*top;
 float rf=.031+.76*facing;
 float mask=body?.93:edge?.056:leaf?.031:.123;
 vec3 skySpec=rf*mask*refl;
 if(rock||k==3){
    float flank=sm(-.541,.801,dot(n,normalize(vec3(.678,-.38,.813))));
    vec3 cool=vec3(.369,.55,1.031)*.76;
    vec3 fill=mix(cool,vec3(1.23,.836,.389),flank)*flank;
    ambient+=c*fill*(.491+1.04*ao);
    direct+=c*vec3(.449,.515,.741)*sm(-.12,.994,-n.y)*ao*.619;
 }
 if(edge){
    float g=sm(.063,.911,ao);
    ambient+=vec3(1.86,.693,.081)*(.146+.46*sm(.779,.974,mu))*(.074+.493*g+.311*nl);
    ambient*=.593+.47*ao+.16*sm(.01,.47,n.z);
 }
 if(body){
    float rib=pow(1.-sat(dot(n,v)),1.61);
    float fres0=sm(.41,.998,dot(-v,sun));
    float lip=sm(.0,.14,dot(-n,sun))*sm(9.,16.,P.z);
    float cloud=textureLod(vapor,P*vec3(.056,.056,.062)+.761,1.261).r;
    float win=sm(-.141,.931,dot(n,normalize(vec3(.913,-.323,.61))));
    float ceiling=sm(1.12,.0,abs(P.z-7.41+.41*(P.x+9.)));
    float silver=sm(-.627,.923,n.z+dot(n,normalize(vec3(-.83,-.39,.43))));
    float shade=.329+.447*win+.263*sm(4.,12.,P.z)+.197*cloud;
    float silhouette=sm(.361,.921,nv);
    float vein=textureLod(kilnTex,tex*vec2(.881,.483)+vec2(.12,.36),.392).r;
    float peak=sm(.222,.033,abs(R.x+.846*R.y-.32+.084*R.z));
    ambient*=shade*vec3(.796,.876,.993)+.117*silhouette+.16*silver;
    ambient*=.873+.147*cloud+.037*ceiling;
    skySpec+=vec3(.13,.173,.217)*(.12+.71*silver)*(.036+.064*peak);
    skySpec+=vec3(.278,.331,.351)*(.382+.588*silver)*.187*peak*sm(11.37,1.53,P.z);
    skySpec+=vec3(.281,.157,.039)*.024*(.21+.367*vein);
    direct+=c*vec3(.31,.147,.038)*pow(sat(n.x+.17),4.)*sm(.214,.98,mu);
    ambient*=mix(vec3(.849,.934,1.17),vec3(.946,.977,.982),sm(5.17,14.,P.z));
    ambient+=c*vec3(.117,.102,.091)*lip;
    vec2 ht=P.xz+vec2(.712*P.y,.034*P.y)+vec2(-.08,.127)*tm;
    vec3 shimmer=textureLod(sand,ht*.14,1.).xyz;
    float line=sm(.11,.0,abs(shimmer.x-.43+.242*shimmer.y));
    float streak=sm(.062,.0,abs(shimmer.y-.618))*.53;
    ambient+=vec3(.36,.281,.191)*fres0*(line+streak)*.377*c*sm(4.31,.0,P.z);
    ambient+=vec3(.132,.207,.316)*c*sm(.0,.856,contact)*.531;
    direct+=vec3(.65,.331,.081)*rib*sm(.57,.997,mu)*.381;
 }
 vec3 lit=ambient+direct+skySpec+glossCol;
 if(rock){
    vec3 crosslight=normalize(vec3(.419,-.799,.481));
    float face=sat(dot(n,crosslight));
    float broken=.334+.676*sm(.121,.831,contact);
    vec3 side=vec3(.294,.283,.271)*pow(face,2.56)*broken*tex.y;
    float bounce=sm(.319,.911,dot(n,vec3(.837,.183,.517)));
    vec3 patina=triplanar(stone,P*vec3(.321,.278,.104),n);
    float stain=sm(.011,.46,patina.x);
    float rim=sm(.033,.937,dot(n,sun))*(.533+.421*sm(-.417,.41,n.z));
    lit+=side*(.37+.53*stain)+bounce*vec3(.21,.081,.016)*ao*(.34+.657*stain);
    lit+=vec3(.44,.217,.042)*rim*broken*(.31+.61*stain);
    float slope=sm(-.353,.891,dot(n,sun));
    vec3 weft=textureLod(strata,P.xz*vec2(.196,.126)+.163*P.y,clamp(log2(dist*.023),.0,7.)).rgb;
    float striation=sm(.0,.553,weft.g);
    float ridge=pow(1.-nv,3.2)*sm(.231,.926,mu);
    lit*=mix(.342,1.087,sm(.144,1.08,contact))*(.639+.539*striation);
    lit+=key*(vec3(1.341,.521,.081)*ridge*(.101+.666*slope)+vec3(.211,.079,.017)*nl);
    lit*=mix(1.,.671,sm(3.671,.0,P.z));
 }
 lit*=1.-.24*wet;
 lit=mix(lit,lit*vec3(.611,.773,.886),.58*sm(21.,126.,dist));
 lit=recede(lit,P,-v,dist);
 color=vec4(lit,1.);
}
