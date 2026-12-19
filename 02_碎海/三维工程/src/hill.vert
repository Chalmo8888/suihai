in vec3 position,normal;
in vec2 uv;
in float material,ao,bend;
out vec3 P,N;
out vec2 tex;
out float contact;
flat out int k;
uniform mat4 sunView;
uniform int shadowPass;
void main(){
 vec3 p=position;
 k=int(material+.5);
 // Greater deflection at the ends of slender twigs than at the trunk.
 if(bend>.000003){
    float a=dot(position,vec3(.77,.217,.31));
    float gust=.721+.34*sin(tm*.971+a*.171)+.243*sin(tm*1.73-.314*a);
    float ripple=.46*sin(2.13*tm+1.673*a)+.16*sin(4.21*tm+8.1*a+position.y*4.);
    vec2 wave=vec2(-1.,-.26)*(gust+ripple);
    p+=vec3(wave*bend,bend*(.511*ripple-.319*gust))*wind;
 }
 if(shot==24){
    // A distant ridge precedes the islands. The remnants become mountains.
    float rise=sm(.153,.961,curtain+.063*position.x*.079+.621*sm(28.,131.,position.y));
    float width=sat(.471+.331*sin(position.y*.239)+.21*cos(position.x*.391));
    p.z-=(1.-rise)*(.71+.383*width)*(9.3+5.171*sm(11.,41.,position.y));
 }
 N=normal;P=p;tex=uv;contact=ao;
 gl_Position=shadowPass==1?sunView*vec4(p,1.):project(p);
}
