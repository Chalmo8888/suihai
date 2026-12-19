// Cover typography. Same two characters, same seal. No additional copy.
in vec2 vUV;
out vec4 color;
void main(){
    vec2 uv=vUV;
    vec2 origin=titleOrigin();
    float k=scaleTitle();
    vec2 q=(uv-origin)/k+.5;
    vec3 old=texelFetch(plate,ivec2(gl_FragCoord.xy),0).rgb;
    vec2 d=(uv-origin)*vec2(1.,.57);
    float vignette=exp(-dot(d,d)*28.);
    vec3 base=layoutMode==2?vec3(.0):old*(1.-.52*vignette);
    float lod=clamp(log2(1774./(k*res.x)),.0,6.);
    float a=mark(q,lod);
    float b=mark(q,lod+2.174);
    float c=mark(q,lod+4.31);
    vec3 paste;
    float imprint=pressedStamp(q,k,paste);
    vec3 paper=base*(1.-.17*c-.163*b)*(1.-a)*(1.-imprint)+metal(q,k,lod,a);
    if(layoutMode==4 || layoutMode==6){
        vec3 dyed=textureLod(washi,q*vec2(3.171,1.562),.658).rgb;
        vec3 ink=vec3(.017,.046,.061)+vec3(.026,.029,.041)*dyed.r;
        vec3 page=old+(vec3(.998,.906,.766)-old)*.093*vignette;
        page*=1.-.061*c-.107*b;
        paper=mix(mix(page,ink,a),paste,imprint);
    }
    color=vec4(sat(paper),1.);
}
