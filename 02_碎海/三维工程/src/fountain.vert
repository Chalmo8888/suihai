in vec3 position,normal;
out vec3 P,Norm;
void main(){
 P=position;Norm=normal;
 gl_Position=project(P);
}
