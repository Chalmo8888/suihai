in vec3 position,normal;
in vec2 st;
in float kind;
out vec3 wp,wn,lp;
out vec2 tex;
flat out int part;
uniform float slider;
void main(){
 vec3 p=position;
 vec3 n=normal;
 part=int(kind+.5);
 if(part==7){
    float tt=sm(.149,.861,slider);
    float x=.324-.024*tt+.003*sin(11.*tt)*tt;
    float z=.113-.098*tt;
    float y=(.429*(x-.319)-.335*(z+.077))/.839;
    vec3 dir=normalize(vec3(.429,-.839,-.335));
    vec3 a=normalize(cross(vec3(0.,0.,1.),dir));
    vec3 b=cross(dir,a);
    vec3 base=vec3(x,y,z)+dir*.0069;
    mat3 basis=mat3(a,b,dir);
    vec3 scale=vec3(.01294,.0146+.0016*sin(24.*tt),.01124);
    vec3 q=position;
    float bloat=1.-.084*q.y-.26*q.y*q.y+.036*q.x;
    q.x*=bloat;
    q.z=q.z*bloat-.142*min(q.y,.0);
    q.x+=.087*sin(5.*q.y+10.*tt)*sm(.31,.83,q.y);
    vec3 nor=vec3(normal.x/bloat,normal.y+(.084+.52*q.y)*(1.-q.y*q.y),normal.z/bloat);
    if(shot==0){
       // Transport the sphere normals with the inverse transpose of
       // the asymmetric bulge and the sway at the top of the droplet.
       float x=position.x,y=position.y,z=position.z;
       float u=sat((y-.31)/.52);
       float phase=5.*y+10.*tt;
       float sway=.087*(5.*cos(phase)*u*u*(3.-2.*u)+sin(phase)*6.*u*(1.-u)/.52);
       float by=-.084-.52*y;
       float mz=normal.z/bloat;
       float mx=(normal.x-.036*z*mz)/(bloat+.036*x);
       float my=normal.y-(by*x+sway)*mx-(by*z-.142*sm(.196,-.196,y))*mz;
       nor=mix(nor,vec3(mx,my,mz),.68);
    }
    p=base+basis*(q*scale);
    n=normalize(basis*(nor/scale));
 }
 tex=st;lp=p;
 wp=(model*vec4(p,1.)).xyz;
 wn=normalize(mat3(model)*n);
 gl_Position=project(wp);
}
