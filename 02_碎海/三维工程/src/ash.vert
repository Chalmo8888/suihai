layout(std430,binding=7) readonly buffer RelativeMotion{vec4 chamber[];};
in vec3 pos,nor,uv,pivot;
in float id,kind;
out vec3 worldpos,wn,tex;
flat out float style,i;
void main(){
 vec3 p=pos;
 vec3 n=nor;
 vec3 ox=pivot;
 vec3 f=hash3(id*8.349+.15);
 vec3 a=normalize(f-.5);
 if(id>=128.){
    float t=tm-1.;
    float theta=(f.y-.5)*1.537*t;
    if(id>230.)theta*=.446;
    p=drift(pos,a,theta);
    n=drift(nor,a,theta);
    ox+=vec3(.152*(f.x-.5),.021*t,-.096-.461*f.y)*t;
 }else if(id>.5){
    int k=3*int(id+.5);
    mat3 M=transpose(mat3(chamber[k].xyz,chamber[k+1].xyz,chamber[k+2].xyz));
    vec3 t0=vec3(chamber[k].w,chamber[k+1].w,chamber[k+2].w);
    float t=unit*unit*sm(.213,.41,unit);
    p=drift(M*pos,a,t);
    n=drift(M*nor,a,t);
    ox=M*ox+t0+vec3(f.x-.5,.31*f.z,.58*f.y-1.2)*t;
 }
 tex=uv;i=id;style=kind;
 worldpos=p+ox;wn=n;
 gl_Position=project(worldpos);
}
