float skySeed(float2 p){float3 a=frac(float3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return frac((a.x+a.y)*a.z);}
float skyNoise(float2 p){
    float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);
    return lerp(lerp(skySeed(i),skySeed(i+float2(1,0)),f.x),lerp(skySeed(i+float2(0,1)),skySeed(i+1),f.x),f.y);
}
// The sky of the hour, set by Valley.Shine. Until then, w is 0 and it is a plain afternoon.
float4 _SkyTop,_SkyLow,_SkyCloud;
half4 horizon(float2 position):SV_Target{
    float2 st=position/_ScaledScreenParams.xy;
    #if !UNITY_UV_STARTS_AT_TOP
    st.y=1-st.y;
    #endif
    st.y=min(st.y,1-st.y);
    float t=saturate(st.y*(lerp(2.51,4.09,smoothstep(.06,.46,abs(UNITY_MATRIX_V[2][1])))));
    float3 col=_SkyTop.w>.5?lerp(_SkyTop.rgb,_SkyLow.rgb,pow(t,.88)):lerp(float3(.045,.293,.565),float3(1,.919,.777),pow(t,.88));
    float3 cloud=_SkyCloud.w>.5?_SkyCloud.rgb:1;
    float2 u=st*float2(3.64,12.167)+float2(_Time.y*.017,1.836);
    float a=skyNoise(u)*.55+skyNoise(2.2*u)*.247+skyNoise(5*u)*.151+skyNoise(11*u)*.052;
    float glow=saturate(1-length((st-float2(.96,.195))*float2(1.26,3.45)));
    col=lerp(col,float3(1,.933,.724)*cloud,glow*glow*.832);
    col=lerp(col,cloud*lerp(float3(.965,.904,.823),float3(1,.99,.93),smoothstep(.58,.677,a)),smoothstep(.506,.586,a)*.812*smoothstep(0,.144,st.y));
    return half4(col,1);
}
