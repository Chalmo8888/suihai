in vec3 wp;
uniform sampler2D zeus;
out vec4 color;
void main(){
 vec3 dir=normalize(wp-eye);
 vec2 uv=wallcoords(wp);
 vec2 x=dFdx(uv),y=dFdy(uv);
 float lod=clamp(.5*log2(max(.0001,2097152.*max(dot(x,x),dot(y,y)))),.0,5.);
 vec3 blue=paint(uv,lod);
 vec3 collar=walllight(wp,blue,dir,lod);
 float distance=length(wp-eye);
 float top=sm(.5,1.12,uv.y);
 float atten=sm(18.,59.,distance);
 float az=pow(sat(dot(sun,dir)),9.);
 vec3 a=airColor(dir);
 float low=1.-sm(0.,5.6,wp.z);
 float f=.032+.195*top+.134*low+.126*az;
 vec3 c=air(collar,wp,dir,distance);
 c=mix(c,a,sat(atten*.291+f*.56));
 float brink=sm(1.033,1.064,uv.y);
 vec3 sky=viewsky(dir,.64);
 c=mix(c,sky,sm(.895,1.025,uv.y)*(.126+.172*atten));
 c+=vec3(.723,.849,1.)*sm(.004,.0005,abs(uv.y-1.056))*(.12+.87*az+.16*burst);
 c=mix(c,sky,brink*.146);
 if(shot==8||shot==9){
    vec2 st=(uv-vec2(.344,.0))/vec2(.578,.84);
    vec4 gate=textureLod(zeus,st,.16);
    float progress=shot==8?sm(.327,.926,unit):1.01;
    float appear=sm(gate.y-.076,gate.y+.044,progress);
    float w=gate.z;
    float dx=gate.x*25.;
    float line=sm(3.9*w+.94,.69*w,dx);
    float glow=sat(gate.w);
    float spread=exp(-sq(dx/(.53+w*4.29)));
    float flair=sm(.27,.02,abs(progress-gate.y));
    float flash=shot==8?.309+2.61*burst+.73*flair:1.028*exp(-unit*5.19);
    float on=appear*sm(.005,.113,uv.y)*sm(.0,.05,st.x)*sm(1.,.98,st.x);
    if(shot==9)on*=sm(.646,.028,unit);
    vec3 lightning=mix(vec3(.667,.923,1.14),vec3(1.162,.813,.336),sm(.137,.851,progress)*.738);
    c*=1.-on*sm(.0,.137,w)*sm(4.45*w+1.79,1.,dx)*.734;
    vec3 k=lightning*(glow*.132+spread*.163+line*1.97)*flash;
    k*=clamp(w*3.894,.046,1.);
    c+=on*k;
 }
 color=vec4(c,1.);
}
