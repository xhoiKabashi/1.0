// The hour of the day and the weather, set by Valley.SetLight (Daylight.cs). Everything here is zero until
// then, for example in the editor, and zero means the plain afternoon light the scene was made in.
float4 _SunWay;    // towards the sun; w is 1 once it is set
float4 _SunTint;   // its colour against the afternoon, w as above
float4 _SkyTint;   // the same for the light of the sky; it also colours the haze
float4 _Weather;   // how wet the ground is, how strong the lamps are, how strong the wind is, how deep the snow is
float4 _Mist;      // the colour of the fog and how thick it is
float4 _Glow;      // the light that a hero or a firework throws: place and strength
float4 _GlowTint;  // and its colour
float4 _Lamps[10]; // the torches and fires: place and strength; the first two are at the gate
float4 _Gate;      // the torches at the gate by day
float4 _Haze;      // the haze behind the castle: from, to, strength, and 1 once it is set
float4 _HazeTint;  // its colour
float4 _Fore;      // the darker ground near the camera: from, to, how much, and 1 once it is set
float3 sunWay(){return _SunWay.w>.5?_SunWay.xyz:normalize(float3(.77,1,-.47));}
float3 sunTint(){return _SunTint.w>.5?_SunTint.rgb:1;}
// Only fire may be brighter than white: above it the bloom starts, and polished steel that turns in the sun
// would flash. The colour keeps its hue; a broken pixel (NaN) becomes black instead of a white square.
float3 unglow(float3 c){
    c=max(c,0);
    float top=max(c.r,max(c.g,c.b));
    return top<1000?c*min(1,1/max(top,.001)):(top>=1000?1:0);
}
// The brightest parts of a soldier bend softly towards .88 instead of jumping to white. The hue stays.
float3 quiet(float3 c){
    float top=max(c.r,max(c.g,c.b));
    return top>.66?c*((.88-.22*exp((.66-top)/.22))/top):c;
}
// A direction that stays valid where a triangle has no area.
float3 unit(float3 v){return v*rsqrt(max(dot(v,v),1e-12));}
float3 skyTint(){return _SkyTint.w>.5?_SkyTint.rgb:1;}
// What the torches throw on a surface. By day only those at the gate.
float3 lampLight(float3 p,float3 n){
    float3 glow=0;
    if(_Glow.w>.001){
        float3 way=_Glow.xyz-p;float far=dot(way,way);
        glow=_GlowTint.rgb*(_Glow.w/(1+.045*far)*smoothstep(520,60,far)*(.35+.65*saturate(dot(n,way*rsqrt(far+.01)))));
    }
    float gate=max(_Gate.x,_Weather.y);
    if(gate<=.001)return glow;
    float sum=0;int count=_Weather.y>.001?10:2;
    [loop]for(int i=0;i<count;i++){
        float3 to=_Lamps[i].xyz-p;float d2=dot(to,to);
        sum+=(i<2?gate:_Weather.y)*_Lamps[i].w/(1+.16*d2)*smoothstep(90,20,d2)*(.45+.55*saturate(dot(n,to*rsqrt(d2+.01))));
    }
    return glow+float3(1,.60,.27)*(sum*(.95+.05*sin(_Time.y*9+p.x)));
}
// Snow lies on whatever looks up. Fog fills the valley from the far end; the cast, at half its share, stays clear.
float3 snowOn(float3 albedo,float3 n,float share){return lerp(albedo,float3(.86,.90,.97),_Weather.w*share*smoothstep(.30,.72,n.y));}
// Haze parts the town and the hills from the castle.
float3 hazed(float3 rgb,float3 p){
    float4 h=_Haze.w>.5?_Haze:float4(11,39,.49,1);
    float3 tint=_HazeTint.w>.5?_HazeTint.rgb:float3(.62,.758,.83);
    return lerp(rgb,tint*skyTint(),smoothstep(h.x,h.y,p.z)*h.z);
}
// The scenery sinks into shade towards the camera, which leaves the light on the gate.
float3 grounded(float3 rgb,float3 p){return _Fore.w>.5?rgb*(1-_Fore.z*smoothstep(_Fore.x,_Fore.y,p.z)):rgb;}
float3 misted(float3 rgb,float3 p,float share){
    return lerp(rgb,_Mist.rgb,_Mist.a*share*(.20+.80*smoothstep(-30,24,p.z))*exp(-.035*max(p.y,0)));
}
