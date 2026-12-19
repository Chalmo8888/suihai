// A single character written on a lightly sized sheet.
// Incident light glides over the laid paper, reflects on liquid black ink,
// then dwindles as the pigment is absorbed into the fibres.
in vec2 vUV;
out vec4 color;
float exposure(float t){
    float dawn=sm(-.181,.384,t);
    float close=1.-sm(6.081,6.949,t);
    return dawn*close;
}
float seaInk(vec2 q,float level){
    return mark(q,level)*((layoutMode==3)?sm(.49491,.49662,q.x):1.);
}
void main(){
    vec2 uv=vUV;
    vec2 xy=(uv-.5)*vec2(2.,1.);
    vec3 eye=vec3(.017-.0041*sec,-.033+.0031*sec,2.46+.056*sm(.0,6.84,sec));
    vec3 aim=vec3(.0,.0,.0);
    vec3 dir=normalize(aim-eye);
    vec3 right=normalize(cross(dir,vec3(.0,1.,.0)));
    vec3 up=normalize(cross(right,dir));
    vec3 rd=normalize(dir+.201*xy.x*right+.201*xy.y*up);
    vec3 p=eye-rd*(eye.z/rd.z);
    vec3 V=-rd;
    vec2 pos=p.xy;
    bool opening=layoutMode==3;
    float k=scaleTitle();
    vec2 q=opening?(pos-vec2(.002,.0))/vec2(.774,.387)+vec2(.737,.492):(uv-titleOrigin())/k+.5;
    vec2 paper=(pos*.721)+.31;
    vec3 fibre=texture(washi,paper*vec2(1.85,2.263)).rgb;
    vec3 grain=texture(washi,paper*vec2(4.773,5.174)).rgb;
    vec3 streak=texture(washi,paper*vec2(.674,.441)).rgb;
    vec3 clump=texture(washi,paper*vec2(.31,.337)).rgb;
    float size=clamp(log2(1774./((opening?.777:k)*res.x))-.151,.0,6.);
    vec2 slope=(fibre.xy-.47)*.76+(grain.xy-.49)*.31+(streak.zy-.51)*.57;
    vec3 N=normalize(vec3(slope*.246,1.));
    vec3 L=normalize(vec3(.314+.061*sec,.471,.171+.149*sin(sec*.33))-p*.31);
    float lambert=max(.0,dot(N,L));
    float ao=sm(.03,.73,fibre.g+.251*streak.g);
    float salt=.593*fibre.x+.426*streak.y+.347*grain.z;
    float pulp=.229*grain.z+.249*fibre.z+.252*streak.z+.27*clump.z;
    float fabric=1.+.074*(pulp-.49)+.041*(salt-.781)+.039*(ao-.873);
    float spot=1.-.066*sq(uv.x-.61)-.071*sq(uv.y-.531);
    vec3 sheet=vec3(.983,.975,.944)*fabric*spot;
    sheet*=.984+.141*(lambert-.319);
    sheet+=vec3(.023,.016,.013)*(uv.x-.41+uv.y-.61);
    float flutter=.52+.51*sm(.11,.83,uv.y);
    float wave=sin(12.43*pos.y+2.271*pos.x+sec*.43)*.0037+cos(21.11*pos.x-sec*.053)*.0021;
    sheet*=.997+.011*flutter+wave;
    // The plate stores brush shape, while the independent pressure field
    // deposits each of the ten strokes at a different velocity.
    vec4 clock=textureLod(timeMap,q,.0);
    float ink=seaInk(q,size);
    float halo=seaInk(q,size+1.941);
    float margin=seaInk(q,size+3.453);
    float speck=rand(floor(q*vec2(1774.,887.)));
    float bristle=sin(clock.w*113.+.43*fibre.z+streak.y*1.22)*.49+.5;
    float age=sec-(opening?clock.x:clock.y)-(fibre.g-.543)*.041-(streak.g-.53)*.017-(bristle-.5)*.008;
    float cover=sm(-.0127,.0127,age);
    float wet=exp(-3.14*max(.0,age));
    float density=sm(-.021,.14,age);
    vec3 tint=mix(vec3(.012,.022,.027),vec3(.061,.069,.067),.21+.45*clock.z);
    tint=mix(tint,vec3(.013,.03,.046),wet);
    float shimmer=pow(sat(dot(N,normalize(vec3(.043+.047*sin(sec+q.x*11.3),.016+.03*cos(3.33*q.y),1.)))),1071.);
    float tintGrain=clamp((.471-pulp)*.351+(speck-.5)*.034,-.032,.084);
    tint+=vec3(.567,.736,.877)*tintGrain;
    tint+=vec3(.071,.131,.173)*shimmer*wet*(.62+.481*bristle);
    tint+=vec3(.136,.178,.207)*(1.-sm(.0,.137,age))*pow(bristle,3.)*salt;
    float edge=sm(.96,.0,ink);
    float stain=(.291*halo+.034*margin)*edge*density*(.73+.41*ao);
    float bloom=.47*sm(.086,.93,halo)*sm(.237,.969,salt)*density;
    vec3 staining=vec3(.133,.216,.259);
    vec3 result=mix(sheet,staining,stain+.103*bloom);
    result=mix(result,max(vec3(.0),tint),ink*cover);
    float grain0=(rand(gl_FragCoord.xy+vec2(17.876,41.26)*tick)-.5)*.009;
    result+=grain0;
    if(opening){
        color=vec4(sat(result*exposure(sec)),1.);
        return;
    }
    vec3 source=texelFetch(plate,ivec2(gl_FragCoord.xy),0).rgb;
    // The last sea shot continues in real time through every stroke.
    vec3 lakeInk=mix(tint,vec3(.008,.019,.032),.416);
    lakeInk+=.021*(1.-sm(.0,.108,age))*source;
    float capillary=stain+.093*bloom;
    result=mix(source,lakeInk*.917,sm(.0,.73,capillary)*.49);
    result=mix(result,lakeInk,ink*cover);
    vec3 foil=metal(q,k,size,ink);
    if(sec<=7.24){
        color=vec4(sat(result),1.);
        return;
    }
    if(sec>=10.48){
        color=vec4(sat(foil*endFade()),1.);
        return;
    }
    // Black ink drawn into the moving sea. Break down the clear water
    // unevenly, keeping a few translucent fingers ahead of the plume.
    vec4 plume=textureLod(imbibe,uv,.0);
    float lift=sec-7.5-plume.x;
    float silt=sec-7.5-plume.y;
    vec2 wind=vec2(-plume.a*.011,(plume.b-.51)*.032);
    float drift=textureLod(imbibe,uv+wind*clamp(lift,-.16,.23),.0).r;
    float wash=mix(lift,sec-7.5-drift,.646);
    float transfer=sm(-.067,.098,wash);
    float dye=sm(-.119,.059,silt)*(1.-transfer)*(.358+.371*plume.b);
    float film=sm(-.097,.013,wash)*sm(.096,.0,wash);
    vec3 reflected=mix(vec3(.047,.136,.171),vec3(.055,.069,.112),plume.b);
    vec3 tide=mix(result,reflected,dye);
    tide=mix(tide,vec3(.0),transfer);
    tide+=reflected*film*(.19+.683*plume.b);
    // Quenching the stroke edges first gives a narrow white-hot front
    // inside the soot. Gold coalesces over the advancing capillary veins.
    vec4 fg=textureLod(gildClock,q,.0);
    float t=sec-7.5-fg.r;
    float signedDist=fg.g;
    float onSheet=sm(.55,.491,max(abs(q.x-.5),abs(q.y-.5)));
    float edgeLight=exp(-.246*abs(signedDist));
    float dustTime=t+.034*(speck-.5)+.014*fg.w;
    float alloy=sm(-.035,.084,dustTime);
    float flow=sm(-.202,-.01,dustTime)*sm(.31,.053,dustTime);
    float strands=sm(.44,.962,.417*speck+.381*bristle+.418*fibre.x+.162*fg.w);
    float line=sm(-.084,-.008,dustTime)*sm(.046,-.001,dustTime+.011*fg.w);
    float burn=sm(-.096,-.04,t)*sm(.061,-.033,t);
    float ash=sm(-.233,-.042,dustTime)*sm(.13,-.041,dustTime);
    float hollow=sm(-.179,.0,dustTime+.073*edgeLight)*edgeLight;
    vec3 ember=vec3(1.,.421,.066);
    vec3 mercury=vec3(1.,.897,.596);
    vec3 rim=ember*(.273*flow+.48*ash*strands+1.13*hollow*(1.-alloy));
    rim+=mix(ember,mercury,sm(.014,.396,line))*line*(.693+.73*strands);
    float farGlow=flow*onSheet*exp(-abs(signedDist)*.037);
    float darkInk=sm(-.043,.143,lift)*ink;
    tide*=1.-darkInk;
    // Gold collects on the edges of the unlit ink the instant the dark
    // plume reaches it, keeping 每 legible before the stroke fills in.
    float linework=sm(-.027,.107,wash+.044)*(1.-sm(-.091,.02,dustTime));
    float trace=exp(-abs(signedDist)*.239);
    vec3 bronze=mix(vec3(.159,.079,.027),vec3(.941,.492,.097),trace);
    bronze+=vec3(.869,.561,.099)*(.37*pow(strands,2.)+.126*trace);
    tide+=ink*linework*bronze*(.773+.31*sm(-.81,.77,fg.w));
    tide+=ember*farGlow*(.183+.036*fg.w)*(1.-ink);
    result=tide*(1.-ink*alloy)+foil*(1.-ink)*sm(.01,.24,t);
    result+=ink*alloy*foil+ink*rim*.813+mercury*ink*burn*(.517+.396*strands);
    // Two levels of halation. The HDR texture also carries free flakes far
    // beyond the printed bounds of the title.
    vec3 particles=textureLod(sparkles,uv,0.).rgb;
    vec3 lightNear=textureLod(sparkles,uv,2.3).rgb;
    vec3 lightFar=textureLod(sparkles,uv,4.97).rgb;
    vec3 dust=particles*.614+lightNear*.579+lightFar*.974;
    result+=dust*(1.-.39*ink);
    color=vec4(sat(result*endFade()),1.);
}
