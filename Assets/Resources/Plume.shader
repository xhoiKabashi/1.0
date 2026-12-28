Shader "Kruje/Plume" {
SubShader {
 Tags {"Queue"="Transparent" "RenderPipeline"="UniversalPipeline"}
 Pass {
 Blend One OneMinusSrcAlpha ZWrite Off Cull Off
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 struct F {float4 pos:SV_POSITION; float2 uv:TEXCOORD0; half4 color:COLOR;};
 F vert(float3 pos:POSITION,float2 uv:TEXCOORD0,half4 color:COLOR){
    F f; f.pos=TransformObjectToHClip(pos); f.uv=uv*2-1; f.color=color; return f;
 }
 half4 frag(F i):SV_Target{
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
