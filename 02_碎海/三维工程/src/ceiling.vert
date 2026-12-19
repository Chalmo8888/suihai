in vec2 horizontal;
out vec2 u;
out vec3 point,dx,dy;
void main(){
 vec2 p=horizontal;
 u=vec2(0.,eye.y+3.)+2.641*sign(p)*(exp(abs(p)*3.84)-1.);
 vec3 off;
 point=surfacepos(u,length(u-eye.xy),dx,dy,off);
 point.z+=8.87;
 gl_Position=project(point);
}
