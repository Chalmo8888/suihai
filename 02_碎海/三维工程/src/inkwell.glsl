uniform sampler2D plate,letters,timeMap,washi,seal,imbibe;
uniform sampler2D gildClock,sparkles;
uniform float sec,tick;
uniform int layoutMode;
float advance(){
    return sec;
}
float scaleTitle(){
    if(layoutMode==1)return .249;
    if(layoutMode==2)return .284;
    if(layoutMode==4)return .264;
    if(layoutMode==5)return .245;
    if(layoutMode==6)return .239;
    if(layoutMode==7)return .203;
    if(layoutMode==8)return .222;
    if(layoutMode==9)return .244;
    if(layoutMode==10)return .265;
    if(layoutMode==11)return .23;
    return .374;
}
vec2 titleOrigin(){
    if(layoutMode==1)return vec2(.229,.732);
    if(layoutMode==2)return vec2(.488,.563);
    if(layoutMode==4)return vec2(.218,.743);
    if(layoutMode==5)return vec2(.498,.768);
    if(layoutMode==6)return vec2(.756,.754);
    if(layoutMode==7)return vec2(.147,.556);
    if(layoutMode==8)return vec2(.766,.773);
    if(layoutMode==9)return vec2(.18,.527);
    if(layoutMode==10)return vec2(.193,.503);
    if(layoutMode==11)return vec2(.169,.431);
    return vec2(.4992,.50135);
}
float mark(vec2 q,float level){
    float mask=sm(.499,.492,max(abs(q.x-.5),abs(q.y-.5)));
    return mask*sm(.017,.972,1.-textureLod(letters,q,level).r);
}
float track(vec2 q){return textureLod(timeMap,q,.0).g;}
float endFade(){
    return layoutMode!=0?1.:1.-sm(11.519,12.351,sec);
}
