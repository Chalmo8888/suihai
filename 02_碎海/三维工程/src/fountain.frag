in vec3 P,Norm;
out vec4 color;
uniform sampler2D bufferA;
vec2 clampedge(vec2 d){return clamp(d,vec2(.0),vec2(1.));}
vec3 sampleGlass(vec3 o,vec3 dir,float dist){
 vec4 c=project(o+dir*dist);
 vec2 p=.5+.5*c.xy/c.w;
 return textureLod(bufferA,clampedge(p),.0).rgb;
}
void main(){
 vec3 V=normalize(eye-P);
 vec3 N=normalize(Norm);
 vec3 iris=textureLod(vapor,P*.264+vec3(.0,.0,-.1*tm),.0).rgb-.5;
 vec3 lace=textureLod(vapor,.786*P+vec3(.147,.0,-.207*tm),.63).rgb-.5;
 N=normalize(N+.229*iris+.32*lace);
 N=faceforward(N,-V,N);
 vec3 bend=refract(-V,N,.7501);
 vec3 refl=reflect(-V,N);
 float ct=sat(dot(N,V));
 float fresnel=.0521+.941*pow(1.-ct,2.172);
 vec3 rd=normalize(vec3(refl.xy,abs(refl.z)));
 float fall=sm(-.21,.057,refl.z);
 vec3 sky=viewsky(rd,.58);
 vec3 key=vec3(.85,.945,1.)*pow(sat(dot(sun,rd)),147.)*2.27;
 vec3 bounce=mix(vec3(.002,.009,.024)+sky*.074,sky+key,fall);
 float rim=pow(sat(dot(reflect(-V,N),normalize(vec3(.384,.82,.477)))),97.);
 bounce+=vec3(.723,.897,1.017)*rim;
 vec3 background=textureLod(bufferA,gl_FragCoord.xy/res,.0).rgb;
 float thickness=.237+.119*sm(.0,.711,P.z)+.48*sq(1.-ct);
 thickness*=.767+.498*abs(N.z)+.31*iris.x;
 vec3 col=sampleGlass(P,bend,thickness);
 col+=sampleGlass(P,bend,thickness*1.781)*.36;
 col*=vec3(.472,.58,.613);
 float line=sat(.68*N.z-.1);
 float height=sm(.43,1.671,P.z);
 vec3 edgeLight=vec3(.482,.771,1.)*pow(sat(dot(rd,normalize(vec3(.38,.53,.76)))),18.);
 float ice=sm(.018,.987,dot(refl,normalize(vec3(-.44,1.,.8))));
 col+=vec3(.012,.047,.058)*(.329+.64*line+.48*height);
 col+=vec3(.124,.219,.299)*(.31+height*.72)*pow(1.-ct,1.37);
 col+=edgeLight*(.073+.416*height);
 col+=vec3(.219,.376,.471)*.231*ice*height;
 col+=vec3(1.,1.17,1.34)*exp(-sq((rd.z+.19*rd.y-.386)/.027))*sm(.1,.78,abs(rd.x))*.892;
 col+=vec3(.492,.677,.891)*exp(-sq((rd.x-.20*rd.y-.61)/.041))*sm(.12,.76,rd.z)*1.105;
 col+=vec3(.594,.724,.924)*sm(.531,.954,rd.z)*pow(sm(.11,.92,rd.z),6.)*sm(-.17,.74,rd.y);
 col=mix(col,bounce*(.957+.614*line),fresnel);
 float mask=sm(.008,.592,flurries)*sm(27.946,28.036,tm);
 float curve=max(.0,1.-ct);
 col+=vec3(.62,.836,1.)*(.039*pow(curve,2.3)+.22*rim+pow(sat(dot(sun,rd)),532.)*1.721);
 col+=vec3(.612,.812,.931)*exp(-sq((ct-.137)/.071))*(.183+.241*line+.209*height);
 col+=vec3(.776,.877,1.)*.496*pow(sat(dot(rd,normalize(vec3(-.634,.334,.681)))),56.)*(.17+height);
 col=mix(background,col,mask*.937);
 color=vec4(col,1.);
}
