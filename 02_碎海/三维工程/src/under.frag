in vec2 vUV;
out vec4 color;
void main(){
 color=vec4(environmentBelow(vUV),1.);
}
