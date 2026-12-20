Shader "Kruje/Plume" {
SubShader {
 Tags {"Queue"="Transparent" "RenderPipeline"="UniversalPipeline"}
 Pass {
 Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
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
    i.color.a*=feather*feather;
    return i.color;
 }
 ENDHLSL
 }
}
}
