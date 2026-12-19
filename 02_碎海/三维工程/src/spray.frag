in vec2 uv;
flat in vec4 flame;
flat in vec3 view;
flat in float ty,elong,rotation;
out vec4 color;
void main(){
 vec2 v=uv;
 vec2 a=vec2(uv.x,max(.0,(1.+elong)*abs(uv.y)-elong));
 float r2=dot(a,a);
 if(r2>1.)discard;
 vec4 c=flame;
 if(ty==2.){
    c.a*=.88*exp(-3.47*dot(v,v))*sm(1.,.51,r2);
 }else if(ty==1.){
    c.a*=sm(1.,.07,a.x*a.x)*sm(1.,.56,abs(uv.y));
    c.a*=sm(-.955,-.153,v.y)*.53+.47;
    c.rgb*=1.+.351*exp(-sq((v.y-.58)/.191));
 }else{
    c.a*=sm(1.,.438,r2);
    if(ty>2.5){
       vec2 d=twist(-rotation)*v;
       vec3 n=normalize(axis[0]*d.x+axis[1]*d.y+view*sqrt(max(0.,1.-dot(d,d))));
       vec3 refl=reflect(-view,n);
       vec3 l=viewsky(normalize(vec3(refl.xy,abs(refl.z))),.5);
       float spec=pow(sat(dot(sun,refl)),173.);
       float top=sm(-.24,.71,n.z);
       vec3 edge=mix(c.rgb*vec3(.17,.31,.34),l,.79);
       vec3 tint=c.rgb*mix(.081,.56,top);
       float di=length(d);
       c.rgb=mix(tint,edge,sm(.42,.96,di));
       c.rgb+=c.rgb*(exp(-sq((di-.818)/.083))*sm(-.17,-.84,n.z)*7.5);
       c.rgb+=vec3(.71,.84,1.)*(10.*spec+1.538*pow(sat(dot(refl,normalize(vec3(.231,-.682,.811)))),93.));
       c.a=flame.a*sm(1.,.836,r2)*(.53+.42*di);
    }else{
       c.rgb*=.85+.62*exp(-sq((v.x+.39)/.415));
    }
 }
 color=c;
}
