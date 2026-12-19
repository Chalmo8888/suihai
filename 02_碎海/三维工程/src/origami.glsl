// Flat folded facets act as a compact local-space ray scene for reflections
// and transmission. Ray lengths here are in units of boat length.
layout(std430,binding=4) readonly buffer BoatScene {vec4 tri[];};
uniform int faceCount;
uniform mat3 inverseBoat;
uniform float boatLen;
uniform int showBoat;
uniform sampler2D washi,seal;
float rayboat(vec3 pos,vec3 dir,out vec3 normalHit,out float material){
 float t=1.e4;
 normalHit=vec3(0.);material=0.;
 for(int i=0;i<faceCount;i++){
    vec4 x=tri[3*i];vec3 b=tri[3*i+1].xyz;vec3 c=tri[3*i+2].xyz;
    vec3 p=cross(dir,c);
    float det=dot(p,b);
    vec3 delta=pos-x.xyz;
    float s=dot(delta,p)/det;
    if(s<0. || s>1.)continue;
    vec3 q=cross(delta,b);
    float r=dot(dir,q)/det;
    if(r<0. || s+r>1.)continue;
    float k=dot(c,q)/det;
    if(k>.00145 && k<t){
      t=k;
      normalHit=normalize(cross(b,c));
      material=x.w;
    }
 }
 return t;
}
vec3 dye(vec2 uv,float outside){
 vec2 tc=twist(-.112)*(uv-vec2(.334,.066))/vec2(.086,.087)+.5;
 float alpha=(1.-textureLod(seal,tc,1.02).g)*sm(.505,.483,max(abs(tc.x-.5),abs(tc.y-.5)));
 return mix(vec3(1.),vec3(.562,.022,.009),outside*sm(.04,.94,alpha));
}
vec3 inwater(vec3 src,vec3 p,vec3 R,out float amount){
 amount=0.;
 vec3 o=inverseBoat*(p-boat)/boatLen;
 vec3 d=inverseBoat*R;
 float q=max(-dot(d,o),.0);
 vec3 nearest=o+d*q;
 nearest*=vec3(1.,1.31,1.);
 if(showBoat!=0 && dot(nearest,nearest)<.368 && dot(o,o)<1024.){
    vec3 n;float type;
    float hit=rayboat(o,d,n,type);
    if(hit<640.){
       vec3 a=o+d*hit;
       vec3 normalW=normalize(mat3(model)*n);
       float f=mix(.42,.91,sm(-.84,.59,dot(normalW,sun)))*(.74+.25*sm(-.1,.18,a.z));
       amount=min(1.,exp(-hit*.083));
       vec3 paper=day==0?vec3(.55,.446,.311):vec3(.88,.495,.156);
       vec3 reflectance=f*dye(a.xz,step(a.y,-.001))*paper;
       return mix(src,reflectance,amount);
    }
 }
 return src;
}
