in vec2 local;
flat in float glow,temperature;
out vec4 color;
void main(){
    float x=dot(local,local);
    if(x>1.)discard;
    vec3 c=mix(vec3(.85,.326,.084),vec3(1.,.797,.383),temperature);
    color=vec4(c*glow*sm(.92,.0,x),.0);
}
