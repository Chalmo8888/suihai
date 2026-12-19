uniform mat4 nearSun,farSun,bottomView;
uniform sampler2DShadow nearMap,farMap;
uniform sampler2D mirror;
uniform sampler2D waterline;
float nearShore(vec2 pos,float level){
 vec2 q=(pos-vec2(-37.,-21.))/74.;
 float d=textureLod(waterline,q,level).r*6.;
 return mix(6.,d,sm(.5,.446,max(abs(q.x-.5),abs(q.y-.5))));
}
uniform int islandMode;
float sunTap(sampler2DShadow field,vec3 s,float w){
 vec2 a=1./vec2(textureSize(field,0));
 vec2 c=w*a;
 float k=texture(field,s)*.211;
 k+=texture(field,s+vec3(c*vec2(.967,.209),.0))*.158;
 k+=texture(field,s+vec3(c*vec2(-.839,.551),.0))*.158;
 k+=texture(field,s+vec3(c*vec2(.079,-.985),.0))*.158;
 k+=texture(field,s+vec3(c*vec2(.613,-.573),.0))*.157;
 k+=texture(field,s+vec3(c*vec2(-.451,-.613),.0))*.158;
 return k;
}
float sunlight(vec3 p,vec3 n,float surfaceBias){
 if(islandMode==0)return 1.;
 vec3 a=(nearSun*vec4(p+n*surfaceBias,1.)).xyz*.5+.5;
 vec3 b=(farSun*vec4(p+n*surfaceBias*3.6,1.)).xyz*.5+.5;
 float inside=sm(.499,.432,max(abs(a.x-.5),abs(a.y-.5)));
 float outer=sm(.499,.438,max(abs(b.x-.5),abs(b.y-.5)));
 float vis=.0;
 if(inside>.0)vis+=inside*sunTap(nearMap,a-vec3(.0,.0,.000116),1.47);
 if(inside<.9999)vis+=(1.-inside)*mix(1.,sunTap(farMap,b-vec3(.0,.0,.000162),1.34),outer);
 return sat(vis);
}
uniform sampler2D penumbraMap;
float penumbra(vec3 p){
   if(islandMode==0)return 1.;
   vec2 q=(p.xy+vec2(67.,47.))/vec2(157.,262.);
   float lod=log2(float(textureSize(penumbraMap,0).x)/704.);
   float nd=sat(.006*length(p.xy));
   float y=textureLod(penumbraMap,q,2.571+lod+1.39*nd).r*.301+
         textureLod(penumbraMap,q,4.17+lod+.82*nd).r*.394+
         textureLod(penumbraMap,q,5.17+lod+.63*nd).r*.305;
   return mix(1.,.094+.906*y,sm(.49,.412,max(abs(q.x-.5),abs(q.y-.5))));
}
float sunGate(vec3 p){
 if(islandMode==0)return 1.;
 vec3 a=(nearSun*vec4(p,1.)).xyz*.5+.5;
 if(max(abs(a.x-.5),abs(a.y-.5))<.497)return texture(nearMap,a);
 a=(farSun*vec4(p,1.)).xyz*.5+.5;
 return max(step(.491,max(abs(a.x-.5),abs(a.y-.5))),texture(farMap,a));
}
vec3 islandRef(vec3 pos,vec3 r,vec3 src,float rough,out float weight){
 weight=.0;
 if(islandMode==0)return src;
 vec4 q=bottomView*vec4(r,0.);
 vec2 st=.5+.5*q.xy/q.w;
 if(q.w<.01||max(abs(st.x-.5),abs(st.y-.5))>.511)return src;
 float w=sm(.517,.464,max(abs(st.x-.5),abs(st.y-.5)));
 float lod=1.63+sm(.0,44.,length(eye-pos))*1.7+rough*13.;
 vec4 m=textureLod(mirror,st,lod);
 weight=m.a*w;
 return src*(1.-weight)+w*m.rgb;
}
vec3 morningFog(vec3 d){
 float mu=sat(dot(d,sun));
 float h=exp(-max(d.z,.0)*3.76);
 vec3 mist=mix(vec3(.184,.239,.418),vec3(1.146,.563,.371),(.076+.924*pow(mu,19.))*h);
 mist+=vec3(.577,.262,.071)*pow(mu,62.)*h;
 return mist;
}
vec3 recede(vec3 c,vec3 p,vec3 d,float dist){
 float l=clamp((p.z+eye.z)*.5,.0,30.);
 float amount=max(.0,dist-4.4)*(.00336+.00671*exp(-l*.168));
 float range=sm(7.,157.,dist);
 float v=pow(sat(dot(d,sun)),16.);
 float low=sm(22.,.721,p.z);
 vec3 fog=morningFog(d);
 vec3 blue=vec3(.056,.114,.212)*(.872+.244*v);
 float wash=sm(13.,115.,dist);
 vec3 rangeBlue=vec3(.102,.181,.329)*(.57+.56*v);
 vec3 attenuation=mix(rangeBlue,vec3(1.36,.736,.347),.057+.84*pow(v,1.47));
 float gild=sm(54.,163.,dist)*sm(23.,.0,p.z);
 c=mix(c*mix(vec3(1.),vec3(.714,.807,1.132),wash),blue,sm(11.,72.,dist)*.31);
 c=mix(c,mix(attenuation,fog,sm(86.,273.,dist)),1.-exp(-amount*mist*.718*sm(7.,77.,dist)));
 float ridge=sm(7.,51.,dist)*sm(123.,83.,dist);
 vec3 turbulence=textureLod(vapor,p*vec3(.009,.012,.019)+.216,1.227).rgb;
 c*=1.+.053*ridge*(turbulence.r*2.-1.);
 c+=vec3(.129,.051,.019)*gild*pow(v,.76);
 return c;
}
