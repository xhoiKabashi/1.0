Shader "Kruje/Plume" {
SubShader {
 Tags {"Queue"="Transparent" "RenderPipeline"="UniversalPipeline"}
 Pass {
 Blend One OneMinusSrcAlpha ZWrite Off Cull Off
 HLSLPROGRAM
 #pragma target 3.5
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 // kind.x: 0 a soft dot, 1 a flame, 2 to 3 a billow of smoke and its age. kind.y: a number of its own, so that no two
 // look the same. A mesh with a plain uv (dust, snow, footprints) gets 0 there and stays a soft dot.
 struct F {float4 pos:SV_POSITION; float2 uv:TEXCOORD0; half4 color:COLOR; nointerpolation float2 kind:TEXCOORD1;};
 F vert(float3 pos:POSITION,float4 uv:TEXCOORD0,half4 color:COLOR){
    F f; f.pos=TransformObjectToHClip(pos); f.uv=uv.xy*2-1; f.color=color; f.kind=uv.zw; return f;
 }
 float seed(float2 p){float3 a=frac(p.xyx*.1031);a+=dot(a,a.yzx+33.33);return frac((a.x+a.y)*a.z);}
 float noise(float2 p){
    float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);
    return lerp(lerp(seed(i),seed(i+float2(1,0)),f.x),lerp(seed(i+float2(0,1)),seed(i+1),f.x),f.y);
 }
 // Tongues that climb, bend and tear off: wide and pale at the foot, thin and red at the tip.
 half4 flame(float2 q,half4 ink,float own){
    float t=fmod(_Time.y,600)+own*3.7,h=saturate(q.y*.5+.5);
    float slow=noise(float2(q.x*1.3+own*7.3,h*1.9-t*2.1)),quick=noise(float2(q.x*3.4+own*3.1,h*3.6-t*4.3));
    float x=q.x+((slow-.5)*1.5+(quick-.5)*.65)*h;
    float wide=.66*smoothstep(-.06,.22,h)*pow(1-h,.75)+.02;
    float body=1-abs(x)/wide-(quick*1.25+slow*.35)*h*1.15;
    float a=smoothstep(0,.34,body)*smoothstep(1,.8,abs(q.x))*smoothstep(0,.08,h)*smoothstep(1,.78,h);
    float heat=saturate(body*1.15-h*.35-(quick-.4)*.5);
    float3 rgb=lerp(float3(1,.24,.04),ink.rgb,smoothstep(0,.45,heat));
    rgb=lerp(rgb,ink.r*float3(1,.70,.24),smoothstep(.45,1,heat));
    a*=ink.a;
    float fire=saturate(max(rgb.r,max(rgb.g,rgb.b))-1);
    return half4(rgb*a,a*(1-.6*fire));
 }
 // A billow with a torn edge that thins out as it ages, lighter above than below.
 half4 smoke(float2 q,half4 ink,float age,float own){
    float r=length(q),turn=own*6.28+(frac(own*5.7)-.5)*1.6*age,s,c;sincos(turn,s,c);
    float2 p=float2(q.x*c-q.y*s,q.x*s+q.y*c)*1.55+own*41;
    float n=noise(p)*.60+noise(p*2.3+7.1)*.28+noise(p*4.9+3.7)*.12;
    float2 lift=float2(-.6*c-.8*s,-.6*s+.8*c)*.34; // the way to the light, turned with the billow
    float above=noise(p+lift)*.68+noise((p+lift)*2.3+7.1)*.32;
    float a=smoothstep(.02,.52,1-r+(n-.5)*1.5-.22*age)*smoothstep(1,.72,r)*ink.a;
    float lit=1+.75*(n-above)+.20*q.y;
    return half4(min(1,ink.rgb*lit)*a,a);
 }
 half4 frag(F i):SV_Target{
    if(i.kind.x>1.5)return smoke(i.uv,i.color,i.kind.x-2,i.kind.y);
    if(i.kind.x>.5)return flame(i.uv,i.color,i.kind.y);
    float r=dot(i.uv,i.uv);
    float feather=saturate(1-r);
    float a=i.color.a*feather*feather;
    // Smoke covers what is behind it. A colour above 1 is fire: it adds its light, and the bloom picks it up.
    float fire=saturate(max(i.color.r,max(i.color.g,i.color.b))-1);
    return half4(i.color.rgb*a,a*(1-.8*fire));
 }
 ENDHLSL
 }
}
}
