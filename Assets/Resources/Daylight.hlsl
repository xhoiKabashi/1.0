// The hour of the day and the weather, set by Valley.SetLight (Daylight.cs). Everything here is zero until
// then, for example in the editor, and zero means the plain afternoon light the scene was made in.
float4 _SunWay;    // towards the sun; w is 1 once it is set
float4 _SunTint;   // its colour against the afternoon, w as above
float4 _SkyTint;   // the same for the light of the sky; it also colours the haze
float4 _Weather;   // how wet the ground is, how strong the lamps are, how strong the wind is
float4 _Lamps[10]; // the torches and fires: place and strength
float3 sunWay(){return _SunWay.w>.5?_SunWay.xyz:normalize(float3(.77,1,-.47));}
float3 sunTint(){return _SunTint.w>.5?_SunTint.rgb:1;}
float3 skyTint(){return _SkyTint.w>.5?_SkyTint.rgb:1;}
// What the torches throw on a surface. Nothing by day.
float3 lampLight(float3 p,float3 n){
    if(_Weather.y<=.001)return 0;
    float sum=0;
    [loop]for(int i=0;i<10;i++){
        float3 to=_Lamps[i].xyz-p;float d2=dot(to,to);
        sum+=_Lamps[i].w/(1+.16*d2)*smoothstep(90,20,d2)*(.45+.55*saturate(dot(n,to*rsqrt(d2+.01))));
    }
    return float3(1,.60,.27)*(sum*_Weather.y*(.95+.05*sin(_Time.y*9+p.x)));
}
