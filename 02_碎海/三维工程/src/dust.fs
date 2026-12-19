#version 450
in vec3 light;
in float depth;
in vec2 ray;
in float width;
uniform sampler2D img;
uniform vec2 res;
out vec4 color;
void main(){
 vec2 uv=gl_FragCoord.xy/res;
 float d=textureLod(img,uv,0.).a*20.;
 float edge=1.-smoothstep(1.-width*1.93,1.,length(ray));
 color=vec4(light*edge*smoothstep(-.026,.046,d-depth),0.);
}
