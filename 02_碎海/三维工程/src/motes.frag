in vec2 offset;
flat in float hot;
flat in float hue;
out vec4 color;
void main(){
 float r=dot(offset,offset);
 if(r>1.)discard;
 float e=exp(-12.*r)+exp(-3.1*r)*.134;
 vec3 c=mix(vec3(1.836,.881,.223),vec3(2.374,1.67,.737),hue);
 color=vec4(c*hot*e,0.);
}
