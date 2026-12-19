in vec2 vUV;
out vec4 color;
uniform vec2 res;
uniform sampler2D ocean,room;
uniform float amount,exposure;
void main(){
  ivec2 p=ivec2(gl_FragCoord.xy);
  vec3 A=texelFetch(ocean,ivec2(p.x,int(res.y)-1-p.y),0).rgb*exp2(exposure);
  vec3 B=texelFetch(room,p,0).rgb;
  // Keep continuity of the exposure and avoid harsh highlights in a
  // reflection arriving from a new light source at grazing incidence.
  vec3 soft=mix(sqrt(max(A,vec3(0.))),sqrt(max(B,vec3(0.))),amount);
  vec3 linear=mix(A,B,amount);
  color=vec4(mix(linear,soft*soft,.66),1.);
}
