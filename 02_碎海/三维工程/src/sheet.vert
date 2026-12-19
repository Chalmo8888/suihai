// A rolled edge and a thinning sheet. Theta indexes launch direction. H
// is distance from its foot to its ballistic leading rim.
in vec2 horizontal;
out vec3 P;
out vec2 st0;
out float age0;
void main(){
 float a=horizontal.x*PI;
 float h=horizontal.y*.5+.5;
 float tau=tm-27.913;
 vec2 ray=vec2(cos(a),sin(a));
 vec2 side=vec2(-ray.y,ray.x);
 float rear=sm(-.822,.216,ray.y);
 float energy=.171+.677*sq(sin(2.*a-1.431))+.091*sq(sin(a*9.));
 float edge=sm(.06,.736,energy);
 float stroke=.42*sin(5.*a+.19)+.26*sin(11.*a+3.441)+.18*sin(17.*a+3.972);
 float start=.021+.033*sin(4.*a)+.023*sin(13.*a+1.)+.012*sin(29.*a);
 float time=max(.0,tau-start);
 float r=.91+.272*stroke+.076*sin(8.*a-2.*time+2.*h)+.024*sin(31.*a+11.*h+time);
 float launch=(.561+(.471+1.036*energy)*(.61+.39*rear))*r;
 float speed=(2.101+2.546*energy+.429*stroke)*(.4+.49*rear+.249*edge);
 float height=.756+stroke*.179+speed*time-4.905*time*time;
 height+=.439*edge*rear*time;
 height-=.68*(1.-rear);
 float curl=-.25*sq(1.-h);
 float push=launch*time*(.183+.876*h*h)+curl;
 vec2 p=vec2(1.44,.279)+ray*(vec2(1.186,.781)*r+push);
 p.x-=time*(.239+.541*h);
 p+=side*.147*sin(9.*a+2.07*h+.97)*h*h;
 float z=mix(-.443,height,h);
 z+=.079*sin(a*26.+h*5.12)*h*h+.051*sin(a*50.-h*8.)*pow(h,5.);
 vec3 q=vec3(p,z);
 float warp=(noise3(q*.092+vec3(.067*time,.01,.23*time))-.5)*.18;
 float threads=(noise3(q*.262)-.5)*.043;
 P=q+vec3(ray*(warp+threads),threads*1.33);
 st0=horizontal;
 age0=time;
 gl_Position=project(P);
}
