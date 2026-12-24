Shader "Kruje/Penumbra"{
SubShader{Tags{"Queue"="Transparent" "RenderPipeline"="UniversalPipeline"}
Pass{Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
HLSLPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "LensVeil.hlsl"
struct F{float4 p:SV_POSITION;float2 uv:TEXCOORD0;nointerpolation float veil:TEXCOORD1;};
F vert(float3 p:POSITION,float2 uv:TEXCOORD0){F o;o.p=TransformObjectToHClip(p);o.uv=uv*2-1;
    // The shadow goes with its soldier, judged at his chest.
    o.veil=soldierVeilAt(TransformObjectToWorld(float3(0,0,0))+float3(0,1.8,0));return o;}
// Only the soft contact right under the feet, in the brown of the shaded road. The sun's own
// shadow does the rest, so this must never read as a stain of its own.
half4 frag(F i):SV_Target{float k=saturate(1-dot(i.uv,i.uv));return half4(.115,.092,.070,.50*i.veil*k*k);}
ENDHLSL
}}}
