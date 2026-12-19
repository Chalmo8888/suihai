in vec3 worldpos,wn,tex;
flat in float style,i;
out vec4 color;
void main(){
 vec3 p=worldpos;
 vec3 V=normalize(eye-p);
 float distance=length(p-eye);
 vec3 fn=normalize(cross(dFdx(p),dFdy(p)));
 vec3 N=style>.5?fn:normalize(wn);
 N=faceforward(N,-V,N);
 bool old=i<127.;
 float fade=sm(.029,.466,unit);
 float albedo=texture(qing,tex.xy).r;
 vec3 glaze=texture(kilnTex,tex.xy*vec2(1.46,.834)).rgb;
 float scene=sm(.068,.107,tex.z)*sm(.875,.852,tex.z);
 float band=sm(.004,.002,abs(tex.z-.858))+sm(.006,.004,abs(tex.z-.882));
 float value=min(1.-band,mix(1.,albedo,scene));
 vec3 ink=mix(vec3(.006,.025,.116),vec3(.032,.137,.35),sm(.0,.22,value));
 ink=mix(ink,vec3(.206,.362,.56),sm(.22,.51,value));
 ink=mix(ink,vec3(.827,.841,.831),sm(.51,1.,value));
 vec3 tint=style>.5?vec3(.741,.603,.428):ink;
 tint*=1.-glaze.r*.424-glaze.b*.88;
 vec3 aux=normalize(vec3(-.64,-.71,.277));
 float cold=sm(-.633,.554,dot(N,sun));
 float warm=sm(.147,.813,dot(N,aux));
 if(old){
    float rag=.1*glaze.g+.148*noise3(p*.263)+.186*noise3(p*.061);
    if(unit>.135){
       float gate=unit-.414+(rag-.184)+.108*(value-.54)+.097*abs(p.z)-.085*abs(p.x);
       if(i>.5)gate+=.043;
       if(gate>.0)discard;
    }
 }else if(unit<.167)discard;
 vec3 lamp=vec3(.624,.423,.221)*(.347+.957*warm);
 lamp+=vec3(.066,.092,.12)*(.413+.594*N.z+.25*warm);
 vec3 bounce=lamp*tint;
 float facing=sat(dot(V,N));
 float edge=pow(1.-facing,3.);
 vec3 R=reflect(-V,N);
 vec3 gloss=vec3(.531,.384,.153)*pow(sat(dot(R,aux)),27.);
 gloss+=vec3(.147,.196,.261)*(.136+.37*glaze.g);
 bounce+=gloss*(.027+.58*edge);
 float caustic=flicker(p);
 if(i>230.)caustic*=1.91;
 float shimmer=pow(sat(dot(R,sun)),177.);
 vec3 sky=vec3(.093,.317,.423)*(.23+.93*cold)+vec3(.283,.346,.297)*caustic*(.246+.91*cold);
 sky+=vec3(.172,.273,.395)*sm(1.3,6.4,p.z);
 vec3 deep=sky*tint*(.541+.416*sm(-.314,.891,N.z));
 deep+=tint*vec3(1.31,1.073,.681)*sq(caustic)*(.284+.714*cold)*sm(.24,5.841,p.z);
 if(i>230.)deep+=tint*vec3(.137,.284,.447)*(.47+.94*caustic);
 deep+=vec3(.815,.79,.622)*pow(1.-facing,6.4)*sm(-.73,.789,dot(N,sun))*1.714;
 deep+=vec3(.796,.89,.842)*(2.4*shimmer+.35*edge*caustic);
 deep+=bath(R)*(.041+.84*edge);
 float f=1.-exp(-distance*.096);
 deep=mix(deep,bath(-V),f);
 vec3 c=mix(bounce,deep,old?fade:1.);
 if(old && unit<.238)c=c*vec3(1.076,.986,.947)+vec3(.041,.014,.004)*(.3+.8*warm)*sm(.238,.0,unit);
 color=vec4(c,1.);
}
