layout(location=0) in vec2 horizontal;
uniform vec2 waterCenter;
uniform vec2 extent;
uniform int showBoat;
uniform float boatLen;
out vec2 param;
out vec3 worldpos;
out vec3 lowX,lowY,shift;
void main(){
 // exponential distribution around the action, constant topology
 vec2 q=horizontal;
 vec2 u=waterCenter+extent.x*sign(q)*(exp(abs(q)*extent.y)-1.);
 float d=max(.1,distance(u,eye.xy));
 worldpos=surfacepos(u,d,lowX,lowY,shift);
 if(day==1 && showBoat!=0){
   vec2 ahead=normalize(model[0].xy);vec2 derivative;
   float crest=kelvin(worldpos.xy-boat.xy,ahead,vec2(-ahead.y,ahead.x),boatLen,derivative);
   worldpos.z+=crest;
 }
 param=u;
 gl_Position=project(worldpos);
}
