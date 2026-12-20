Shader "Kruje/Penumbra"{
SubShader{Tags{"Queue"="Transparent" "RenderPipeline"="UniversalPipeline"}
Pass{Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
HLSLPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
struct F{float4 p:SV_POSITION;float2 uv:TEXCOORD0;};
F vert(float3 p:POSITION,float2 uv:TEXCOORD0){F o;o.p=TransformObjectToHClip(p);o.uv=uv*2-1;return o;}
half4 frag(F i):SV_Target{return half4(.096,.042,.116,.61*saturate(1-dot(i.uv,i.uv)));}
ENDHLSL
}}}
