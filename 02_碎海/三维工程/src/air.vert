out vec2 tc;
flat out vec4 lumens;
flat out float large;
const vec2 card[6]=vec2[6](vec2(-1.,-1.),vec2(1.,-1.),vec2(1.,1.),vec2(1.,1.),vec2(-1.,1.),vec2(-1.,-1.));
void main(){
 float j=float(gl_VertexID/6);
 vec3 a=hash3(j+231.);
 vec3 b=hash3(3.138*j+7.923);
 vec3 d=hash3(1.431*j+5.741);
 float ring=step(.844,b.x);
 vec3 p=mix(vec3(-7.,-4.71,-4.16)+a*vec3(14.263,24.61,13.67),
            vec3(-3.726,-3.6,-2.41)+a*vec3(7.416,16.63,10.97),ring);
 float bead=step(.884,b.z);
 p+=vec3(.49*sin(2.73*tm+b.y*81.),.641*cos(tm+b.y*5.76),tm*(.426+.093*a.z+1.612*bead))*vec3(.17,.21,.72+.336*b.x);
 bool isGold=j>=26001.;
 if(isGold){
    float tau=sm(.087,.766,unit);
    p=vec3(-1.611,-3.227,-1.321)+vec3(3.661,3.2,2.956)*a;
    vec3 k=textureLod(vapor,p*.183+vec3(.11,.228,.043)*tm,.11).rgb;
    float order=k.x*.51+.61*k.y+.083*k.b;
    p.z+=.69*sin(5.67*a.x+1.961*a.y+tm)*(.36+.86*tau);
    p.y-=.49*tau;
    p.x+=.24*tau+1.33*tau*(order-.5);
    bead=.0;
 }
 float dist=length(p-eye);
 vec3 v=normalize(p-eye);
 tc=card[gl_VertexID%6];
 float size=mix(.0011+.0069*pow(b.y,4.),.006+.069*pow(d.x,7.),bead);
 if(isGold)size=.00019+.00311*pow(b.y,4.);
 vec4 c=project(p);
 if(c.w<.12||p.z>8.63)c=vec4(4.,4.,4.,1.);
 float px=size*res.y*zoom/c.w;
 c.xy+=2.*tc*max(.829,px)*c.w/res;
 gl_Position=c;
 float mask=sm(.02,.361,unit)*sm(.194,1.34,dist)*sm(21.,4.32,dist)*sm(8.61,7.27,p.z);
 float gloss=pow(sat(dot(v,sun)),9.);
 large=bead;
 vec3 light=mix(vec3(.731,1.033,1.317),vec3(1.971,1.291,.741),sm(.526,.88,unit)*(.32+.681*gloss));
 float sparkle=.368+flicker(p)*2.851+3.43*pow(d.y,21.);
 if(isGold){
    light=mix(vec3(.376,.778,1.633),vec3(1.516,.859,.352),sm(.46,.761,b.y));
    mask=sm(.123,.25,unit)*sm(.547,.396,unit)*sm(.128,1.08,dist)*sm(6.96,3.426,dist);
    sparkle=.171+2.78*pow(sat(.521+.46*sin(tm*12.71-32.91*b.z)+.021*sin(19.4*p.z)),12.);
 }
 lumens=vec4(light*sparkle,mask*(.34+.61*b.y)*sat(px/.713));
}
