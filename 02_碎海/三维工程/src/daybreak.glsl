in vec2 vUV;
out vec4 color;
uniform float progress;
uniform vec2 values;
uniform sampler2D skyExposure,seaExposure;
float Y(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
void main(){
 ivec2 p=ivec2(gl_FragCoord.xy);
 vec3 sea=texelFetch(seaExposure,p,0).rgb*exp2(values.x);
 vec3 sky=texelFetch(skyExposure,p,0).rgb*exp2(values.y);
 // Hold the moving caustics a fraction longer than the unlit water.
 // Isolated reflected sunlight from the new set is already allowed through.
 float sun=smoothstep(1.11,2.2,Y(sky));
 float line=smoothstep(1.,2.6,Y(sea));
 float mid=progress*(1.-progress);
 float v=progress+mid*(.49*sun-.324*line);
 vec3 res=mix(sea,sky,v);
 color=vec4(res,1.);
}
