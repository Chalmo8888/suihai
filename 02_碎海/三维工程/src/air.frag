in vec2 tc;
flat in vec4 lumens;
flat in float large;
out vec4 color;
void main(){
 float r=length(tc);
 if(r>.997)discard;
 vec4 k=lumens;
 if(large>.5){
    float cap=exp(-sq((r-.829)/.093));
    float punct=exp(-sq(length(tc-vec2(.21,.57))/.169));
    float facet=sm(.29,-.86,tc.y);
    k.rgb*=.029+.261*cap+.137*facet+1.863*punct;
    k.a*=sm(.99,.831,r)*(.284+.591*cap+.11*facet+.68*punct);
 }else{
    k.a*=exp(-r*r*3.6)*.447;
 }
 color=k;
}
