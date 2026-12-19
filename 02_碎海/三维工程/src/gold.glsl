// The title, its reflection, and a cinnabar seal. Composition and lettering
// stay registered across the membrane where white and black trade places.
float pressedStamp(vec2 q,float k,out vec3 paste){
    float t=sec-9.667;
    float a=layoutMode!=0?1.:sm(-.046,.032,t);
    float press=layoutMode!=0?0.:exp(-sq((t-.029)/.051));
    float scale=.091*(1.+.049*press);
    vec2 s=(q-vec2(1.047,.326))*vec2(1.,.5)/scale+.5;
    vec2 uv=twist(-.031-.012*press)*(s-.5)+.5;
    float cover=sm(.497,.478,max(abs(uv.x-.5),abs(uv.y-.5)));
    vec3 vermilion=textureLod(seal,uv,clamp(log2(1254./(k*scale*res.x))-.356,.0,7.3)).rgb;
    float ink=sm(.031,.86,1.-vermilion.g);
    float fibre=textureLod(washi,uv*.874,.816).g;
    float pressure=sat(.19+.341*uv.x+.318*(1.-uv.y)+.193*vermilion.g+.11*fibre);
    float impact=sm(pressure-.236,pressure+.114,a);
    float mark=(.071+.93*ink)*impact*cover*ink;
    float wet=layoutMode==0?sm(.512,.061,t):0.;
    paste=vec3(.923,.162,.081)*(.904+.236*(fibre-.383)+.41*press+.107*wet);
    paste+=vec3(.073,.077,.021)*sm(.0,.547,vermilion.g);
    return mark;
}
vec3 metal(vec2 q,float k,float lod,float brush){
    vec3 a=textureLod(washi,q*vec2(1.451,.728),.416+lod).xyz;
    vec3 b=textureLod(washi,q*vec2(3.873,1.971)+.137,1.24+lod).xyz;
    vec3 c=textureLod(washi,vec2(.174,.258)+q*vec2(.243,.171),.476+lod).xyz;
    float rough=(.48*a.r+.251*b.r+.074*b.b+.181*c.b)-.5;
    float foil=rand(floor(q*vec2(2051.,1028.)));
    float light=clamp(.23+.61*q.y+.18*sin(6.23*q.x-4.12*q.y)+rough*1.078+.151*(foil-.51),.0,1.);
    float leaf=sm(.387,.644,.821*a.b+.127*foil+.142*b.g);
    float contour=mark(q,lod+2.714);
    float zone=sm(.41,.923,contour);
    float flicker=layoutMode==0?.046*cos(sec*2.71-3.42*q.x)+.023*sin(sec*3.14-2.14*q.y):0.;
    float glint=sm(.227,.0,abs(q.x+.126*q.y-((sec-8.451)*1.289-.152)));
    float face=sat(light+.176*leaf+.051*glint+flicker);
    vec3 deep=vec3(.627,.409,.137);
    vec3 light0=vec3(.97,.812,.448);
    vec3 shine=vec3(1.,.957,.774);
    vec3 gold=mix(deep,light0,sm(.016,.741,face));
    gold=mix(gold,shine,sm(.614,1.16,face));
    gold+=vec3(.073,.12,.211)*glint*(.6+.61*leaf);
    gold+=vec3(.056,.031,.017)*rough+vec3(.017,.008,.002)*flicker;
    vec2 d=vec2(.000713,-.001437);
    float ridge=mark(q+d,lod+.31)-mark(q-d,lod+.31);
    gold+=ridge*vec3(.186,.167,.082);
    gold*=.919+.084*zone+.124*(b.g-.426);
    vec3 paste;
    float imprint=pressedStamp(q,k,paste);
    return mix(gold*brush,paste,imprint);
}
