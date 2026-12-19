#version 450 core
in vec4 state;
in vec4 light;
in vec4 motionLine;
out vec4 color;
void main(){
 vec2 d=(gl_PointCoord-.5)*vec2(1.,-1.)*state.w;
 float h=length(d)/motionLine.z;
 if(state.x<.0){
    // The short wide streaks are reflections on the gold, never a nova.
    float line=exp(-abs(d.y)/(motionLine.z*.537)-h*.087);
    float wing=exp(-abs(d.x)/(motionLine.z*.327)-h*.27);
    float g=exp(-h*h*.341)*2.14+.323*exp(-h*.141);
    color=vec4(light.rgb*light.a*(g+.787*line+.269*wing),1.);
    return;
 }
 float theta=state.y;
 mat2 R=mat2(cos(theta),sin(theta),-sin(theta),cos(theta));
 vec2 track=motionLine.xy;
 d-=track*clamp(dot(d,track)/(dot(track,track)+.0001),-.5,.5);
 vec2 p=R*d;
 float b=max(.607,state.z);
 float g=max(abs(p.x),abs(p.y)/motionLine.w);
 float hot=1.-smoothstep(.14*b,.813*b+.27,g);
 float blur=exp(-dot(p,p)/(b*b*.843))*.34;
 float outer=exp(-length(p)*1.76/b)*.097;
 float attenuation=1./(1.+length(track)*.269/b);
 color=vec4(light.rgb*(light.a*(hot+blur+outer)*attenuation),1.);
}
