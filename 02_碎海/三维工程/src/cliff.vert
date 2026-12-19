in vec2 horizontal;
out vec3 wp;
void main(){
 float a=PI*horizontal.x;
 float z=mix(-5.,wall.w*1.06-.917,horizontal.y*.5+.5);
 wp=vec3(wall.xy+vec2(sin(a),cos(a))*wallradius(z),z);
 gl_Position=project(wp);
}
