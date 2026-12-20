Shader "Kruje/Horizon" {
SubShader { Tags{"Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox"}
Pass { Cull Off ZWrite Off
HLSLPROGRAM
#pragma vertex vert
#pragma fragment sky
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
struct F{float4 p:SV_POSITION;};
F vert(float3 p:POSITION){F o;o.p=TransformObjectToHClip(p);return o;}
#include "Atmosphere.hlsl"
half4 sky(F i):SV_Target{return horizon(i.p.xy);}
ENDHLSL
}
}
}
