in vec2 vUV;
out vec4 color;
uniform sampler2D screen,Z,studioCapture;
uniform float studioWeight;
uniform sampler3D pigment,pigmentB;
uniform vec3 origin,span;
uniform float blot;
float density(vec3 p){
 vec3 n=p*span+origin;
 vec3 a=textureLod(vapor,n*.271+vec3(.0,.068,.197)*tm,.0).xyz;
 vec3 b=textureLod(vapor,n*.813+vec3(.014,.137,.236)*tm,.0).xyz;
 vec3 thread=textureLod(vapor,n*1.733+vec3(.011,.494,.302)*tm,.0).xyz;
 vec3 d=p+(.0193*(a-.5)+.0081*(b-.5)+.00214*(thread-.5))*sm(.054,.264,unit);
 float f=mix(textureLod(pigment,d,.0).r,textureLod(pigmentB,d,.0).r,blot);
 return sq(f)*(.61+.534*b.x+.187*a.y)*(.73+.91*thread.r);
}
void main(){
 vec3 rd=eye_ray(vUV);
 vec3 base=texelFetch(screen,ivec2(gl_FragCoord.xy),0).rgb;
 if(studioWeight>.0){
    // The film stage stores the top scanline first.
    ivec2 pix=ivec2(gl_FragCoord.xy);
    pix.y=int(res.y)-1-pix.y;
    vec3 warm=texelFetch(studioCapture,pix,0).rgb;
    base=mix(base,warm,studioWeight);
 }
 float z=texelFetch(Z,ivec2(gl_FragCoord.xy),0).r;
 float depth=.025*1350./(1350.+z*(.025-1350.))/max(.1,dot(rd,-axis[2]));
 float mu=sat(dot(rd,sun));
 float phase=pow(mu,8.);
 float grain=fract(dot(gl_FragCoord.xy+13.11*jitter,vec2(.754877666,.56984029)));
 vec3 a=(origin-eye)/rd;
 vec3 b=(origin+span-eye)/rd;
 vec3 close=min(a,b);vec3 far=max(a,b);
 float t=max(.02,max(close.x,max(close.y,close.z)));
 float stop=min(depth,min(far.x,min(far.y,far.z)));
 float tr=1.;
 vec3 cloud=vec3(0.);
 if(unit>.021&&unit<.734&&stop>t+.004){
#if QUALITY==0
    const int COUNT=76;
#elif QUALITY==1
    const int COUNT=107;
#else
    const int COUNT=162;
#endif
    float ds=(stop-t)/float(COUNT);
    vec3 w=sun/span;
    for(int i=0;i<COUNT;i++){
        float d=t+(float(i)+grain)*ds;
        vec3 p=(eye+rd*d-origin)/span;
        float ink=density(p);
        if(ink<.00037)continue;
        float shadow=density(p+.068*w)*.113+density(p+.223*w)*.21+density(p+.547*w)*.38;
        float lit=exp(-shadow*14.7);
        float absorption=ink*13.1*sm(.039,.262,unit);
        float op=1.-exp(-absorption*ds);
        float edge=1.-sm(.002,.141,ink);
        vec3 light=vec3(.00049,.0026,.0097)+vec3(.0027,.047,.221)*lit*(.34+.751*edge);
        float silver=lit*edge*edge*(.158+.39*phase+.47*flicker(p*span+origin));
        light+=vec3(.061,.226,.469)*silver;
        float t0=textureLod(vapor,3.639*p+vec3(.14,.637,.471)*tm,.0).w;
        float t1=textureLod(vapor,1.231*p+vec3(.04,.17,.121)*tm,.0).x;
        float t2=textureLod(vapor,4.967*p+vec3(.0,.74,.338)*tm,.0).z;
        float tint=sm(.663,.934,t0*.76+t1*.29+t2*.12);
        float glow=pow(lit,.481)*edge;
        light+=vec3(.113,.258,.331)*tint*glow;
        light+=vec3(.37,.515,.607)*exp(-sq((ink-.049)/.024))*glow*sm(.467,.815,t1)*sm(.12,.3,unit);
        cloud+=tr*op*light;
        tr*=1.-op;
        if(tr<.003)break;
    }
 }
 vec3 result=base*tr+cloud;
 if(unit>.091){
    float L=min(depth,14.1);
    float shafts=.0;
#if QUALITY==0
 const int K=21;
#else
 const int K=37;
#endif
    for(int i=0;i<K;i++){
       float d=L*(float(i)+grain)/float(K);
       vec3 p=eye+d*rd;
       vec2 q=p.xy-p.z*sun.xy/sun.z;
       vec3 n=textureLod(vapor,vec3(q*.137,.323+tm*.013),.23).rgb;
       float a=sm(.521,.754,.573*n.x+.413*n.y+.102*n.z);
       float lines=silks(q*.627);
       shafts+=a*(.322+.897*lines)*exp(-.081*d)*sm(8.86,7.71,p.z);
    }
    float veil=(1.-exp(-L*.195))*sm(.183,.591,unit);
    shafts=shafts*L/float(K);
    vec3 scatter=vec3(.018,.094,.133)*(1.+.536*phase);
    vec3 rim=vec3(.326,.462,.475)*(.139+.824*phase+.321*pow(mu,36.))*shafts*.297;
    vec3 mist=(scatter*.261+rim)*(.357+.743*tr);
    result=result*(1.-veil*.287)+mist*veil;
    vec2 whirl=vUV-.5;
    float dapple=noise3(vec3(whirl*1.719,.433+tm*.094));
    result*=1.-sm(.052,.483,length(whirl))*.426*sm(.476,.699,unit)*sm(.984,.84,unit);
    vec3 columndir=normalize(vec3(.372,.47,1.));
    vec3 tang=normalize(cross(columndir,vec3(-.41,.86,-.327)));
    vec3 tangent=cross(tang,columndir);
    float narrow=.0;
    for(int j=0;j<20;j++){
        float d=L*(float(j)+grain)/20.;
        vec3 p=eye+d*rd;
        vec2 a=vec2(dot(p,tang),dot(p,tangent));
        vec3 stripe=vec3(a.x*.074,a.y*.342,tm*.018);
        vec4 b=textureLod(vapor,stripe,.0);
        float l=.78*b.r+.28*b.g+.27*b.b;
        float shaft=sm(.724,.983,l);
        narrow+=shaft*sm(8.84,6.76,p.z)*exp(-.137*d)*.05*L;
    }
    result+=vec3(.123,.196,.207)*narrow*sm(.261,.766,unit)*(.056+.249*phase);
    float deep=sm(.51,.77,unit)*sm(.99,.85,unit);
    result=mix(result,result*vec3(.735,.949,1.113),deep*(1.-sm(.027,.174,lum(result))));
    result+=vec3(.386,.261,.104)*(.051+.257*sm(.947,.996,mu))*sm(.55,.93,unit)*phase;
    float rise=sm(.91,1.028,unit);
    result=mix(result,vec3(1.08,.821,.564)*(.713+.744*phase),rise*.546);
 }
 color=vec4(result,1.);
}
