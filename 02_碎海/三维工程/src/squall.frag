// Cold air, driven sea fog and shafts of backlight between cloud and sea.
in vec2 vUV;
out vec4 color;
uniform sampler2D screen,Z;
uniform vec4 wall;
float layer(vec3 pos){
 vec3 q=vec3(pos.xy, max(-.6,pos.z)*1.93)*.034+vec3(.042,.011,.0032)*tm;
 vec4 a=textureLod(vapor,q,.57);
 return sm(.314,.779,.59*a.x+.38*a.y+.207*a.z);
}
void main(){
 vec3 rd=eye_ray(vUV);
 vec3 base=texelFetch(screen,ivec2(gl_FragCoord.xy),0).rgb;
 float z=texelFetch(Z,ivec2(gl_FragCoord.xy),0).r;
 float d=.025*1350./(1350.+z*(.025-1350.))/max(.1,dot(rd,-axis[2]));
 float L=min(d,67.);
 float mu=sat(dot(rd,sun));
 float flash=pow(mu,23.);
 float halo=pow(mu,132.);
 float shafts=0.;
 float w=.0;
#if QUALITY < 1
 const int N=14;
#elif QUALITY < 2
 const int N=19;
#else
 const int N=26;
#endif
 vec3 scatter=vec3(0.);
 float tr=1.;
 float dt=L/float(N);
 float seed=fract(dot(gl_FragCoord.xy+13.66*jitter,vec2(.754877666,.56984029)));
 float column=0.;
 if(L>1.74 && mist>.001){
    for(int i=0;i<N;i++){
       float t=(float(i)+seed)*dt;
       vec3 p=eye+t*rd;
       float co=sm(1.4,4.9,t);
       float inCloud=sm(6.11,1.24,p.z);
       float wallD=wall.w<.01?0.:sm(wall.z-7.,wall.z-.52,distance(p.xy,wall.xy));
       float h=sm(3.76+wallD*6.3,-.114,p.z);
       float lo=layer(p);
       vec3 coord=vec3(p.xy*.016,p.z*.039)+vec3(.63,.11,.39)+vec3(.017,.0041,.00094)*tm;
       vec4 a=textureLod(vapor,coord,.897);
       float v=sm(.337,.719,.588*a.x+.44*a.y+.11*a.w);
       float beams=0.;
       if(mu>.357){
          vec2 shear=(p.xy-p.z*sun.xy/max(.23,sun.z));
          vec3 q=vec3(shear*.013+.016*tm,.432);
          vec4 m=textureLod(vapor,q,.741);
          beams=sm(.41,.622,.512*m.x+.338*m.y+.152*m.z);
       }
       float f=(.00087+.0017*lo+.0028*v)+(h*.034+.007*inCloud)*(.14+.86*v)*(.056+.944*lo);
       f+=wallD*sm(7.,.2,p.z+lo)*(.003+.053*lo)*(.27+.73*v);
       f*=co*mist;
       float alpha=1.-exp(-dt*f);
       float cool=sm(.0,3.,p.z);
       vec3 low=mix(vec3(.029,.053,.084),vec3(.128,.194,.271),cool+.11*v);
       vec3 forward=vec3(.34,.53,.764)*(.18*pow(mu,7.)+.52*flash+.27*halo);
       vec3 key=vec3(.364,.531,.779)*beams*(.19+.51*flash+1.3*halo)*(.17+.83*sm(.51,.97,mu));
       vec3 silver=vec3(.168,.253,.325)*sm(.25,.83,lo)*h*(.701+.628*wallD);
       vec3 light=(low+forward+key+silver)*(1.+burst*.711);
       scatter+=light*alpha*tr;
       tr*=1.-alpha;
       shafts+=beams*tr*dt;
    }
 }
 vec3 air=base*tr+scatter;
 air+=vec3(.331,.514,.769)*(.007+.137*flash+.43*halo)*sm(1.7,14.,L)*sat(shafts*.047)*mist;
 // a cold bloom towards a break in the cloud cover
 float alt=sm(-.19,.257,rd.z);
 air+=vec3(.174,.32,.47)*(.094*flash+.14*halo)*alt*sm(3.7,16.,L)*mist;
 color=vec4(air,1.);
}
