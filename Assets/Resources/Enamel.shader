Shader "Kruje/Enamel"{
 Properties{ _Surface("Surface",Float)=5 _Tint("Tint",Color)=(1,1,1,1) }
 SubShader{
 Tags{"RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry"}
 HLSLINCLUDE
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float _Surface;float4 _Tint;
 CBUFFER_END
 #include "LensVeil.hlsl"
 #include "Daylight.hlsl"
 // The palette of the ground and the light edge of the cast, set by Valley.Palette.
 float4 _GrassLow,_GrassHigh,_GrassDry,_RoadLow,_RoadHigh,_MudLow,_MudHigh,_CastRim,_Moss;
 // How rough and how weathered stone and earth are, from the Direction asset: relief, weathering.
 float4 _Craft;
 // The stone behind the archers at this hour, w is 1 once it is set.
 float4 _Terrace;
 struct V{float4 p:POSITION;float3 n:NORMAL;float4 c:COLOR;float2 uv:TEXCOORD0;};
 // The tint tells leaves from wood and stone: they are the only green things on Surface 0.
 float3 worldPos(float3 p,float3 tint){
    float3 q=TransformObjectToWorld(p);
    if(_Surface==3){
        float k=saturate(abs(q.x-(q.x>0?8.58:-10.965))*.3);
        q.z+=k*.48*sin(q.x*2.8+_Time.y*4);
        q.y+=k*.2*cos(q.x*2.3-_Time.y*4);
    }else if(_Surface==4){
        q.x+=(.041+.05*_Weather.z)*sin(_Time.y*2.3+q.z*1.2+q.x*.54)*saturate(q.y+.23);
    }else if(_Surface==0&&_Weather.z>0){
        float leaf=step(tint.r*1.04,tint.g)*step(tint.b*1.1,tint.g)*saturate(q.y*.4);
        // A slow gust that crosses the valley, and the flutter of the single leaves in it.
        float gust=.5+.5*sin(_Time.y*.8-q.x*.16-q.z*.11);
        float2 sway=float2(sin(_Time.y*1.7+q.x*.5+q.z*.4),cos(_Time.y*1.3+q.x*.4))*.075+float2(sin(_Time.y*5.1+q.y*3+q.x*4),sin(_Time.y*4.3+q.z*4))*.022;
        q.xz+=sway*leaf*_Weather.z*(.35+gust);
    }
    return q;
 }
 float hash2(float2 p){
    float3 p3=frac(float3(p.xyx)*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return frac((p3.x+p3.y)*p3.z);
 }
 float noise(float2 p){
    float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);
    return lerp(lerp(hash2(i),hash2(i+float2(1,0)),f.x),lerp(hash2(i+float2(0,1)),hash2(i+1),f.x),f.y);
 }
 // The same noise with its slope in y and z, for the light on a rough surface.
 float3 slope(float2 p){
    float2 i=floor(p),f=frac(p),u=f*f*(3.-2.*f),d=6.*f*(1.-f);
    float a=hash2(i),b=hash2(i+float2(1,0)),c=hash2(i+float2(0,1)),e=hash2(i+1);
    return float3(lerp(lerp(a,b,u.x),lerp(c,e,u.x),u.y),d*float2(lerp(b-a,e-c,u.y),lerp(c-a,e-b,u.x)));
 }
 ENDHLSL
 Pass{
 Name "Sunlit"
 Tags{"LightMode"="UniversalForwardOnly"}
 Cull Off
 HLSLPROGRAM
 #pragma target 3.5
 #pragma vertex vert
 #pragma fragment frag
 #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
 #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
 #include "Atmosphere.hlsl"
 struct F {float4 p:SV_POSITION;float3 n:TEXCOORD0;float4 c:COLOR;float3 ws:TEXCOORD1;float2 lane:TEXCOORD2;nointerpolation float veil:TEXCOORD3;};
 F vert(V i){F o;o.ws=worldPos(i.p.xyz,i.c.rgb);o.p=TransformWorldToHClip(o.ws);o.n=TransformObjectToWorldNormal(i.n);o.c=i.c;o.lane=i.uv;o.veil=_Surface<5?1:soldierVeil();return o;}
 // A track of pale dry mud: ruts, clods and the prints of boots and hooves, calmer than the cobbles.
 float3 mud(float2 p,float d,float verge,float3 grass){
    float clod=noise(p*4.3),tread=noise(p*float2(2.9,2.3)+float2(17,5));
    float3 earth=lerp(_MudLow.rgb,_MudHigh.rgb,saturate(.42*noise(p*.83)+.38*noise(p*.36)+.26*clod-.03));
    float rut=min(abs(d-1.74),abs(d-2.93)+.05)+.10*(clod-.5);
    earth*=1-.24*(1-smoothstep(.04,.30,rut))+.05*(noise(p*11)-.5);
    earth*=1-.13*smoothstep(.62,.74,tread)+.07*(1-smoothstep(.28,.40,tread));
    earth*=1-.12*smoothstep(-.5,.1,d-verge);
    return lerp(earth,grass,smoothstep(-.05,.32,d-verge+.25*(clod-.5)));
 }
 // lane: the distance to the middle of the road and, on a mud track, where the grass begins. See Track.cs.
 float3 field(float2 p,float2 lane){
    float d=lane.x;
    float wide=noise(p*.36);
    float speck=noise(p*6);
    // Broad, quiet shapes: small busy detail would compete with the soldiers.
    float patch=.72*wide+.23*noise(p*1.23)+.05*speck;
    float3 grass=lerp(_GrassLow.rgb,_GrassHigh.rgb,smoothstep(.23,.79,patch));
    // Scattered dry patches break up the lawn and blend the meadow into the road.
    grass=lerp(grass,_GrassDry.rgb,smoothstep(.54,.8,noise(p*.19+float2(13.7,4.1)))*.35);
    // Leaning blades between the modelled tufts, some clumps to the left and some to the right. They fade
    // before they get smaller than a pixel, so the battle view stays quiet.
    float reach=max(length(ddx(p)),length(ddy(p)));
    float clump=noise(p*1.7+3.1);
    float left=noise(float2(p.x+p.y*.35,p.y)*float2(13,4.3)),right=noise(float2(p.x-p.y*.3,p.y)*float2(12,4.7)+7.7);
    float blades=.7*lerp(left,right,smoothstep(.35,.65,noise(p*.9+11.3)))+.3*noise(p*21);
    float close=1-smoothstep(.022,.075,reach);
    grass*=1+(.62*(blades-.5)+.34*(clump-.5))*close;
    grass=lerp(grass,_GrassDry.rgb*1.08,.42*close*smoothstep(.64,.86,blades));
    if(lane.y>0)return mud(p,d,lane.y,grass);
    float3 dirt=lerp(_RoadLow.rgb,_RoadHigh.rgb,.45*noise(p*.827)+.1*speck+.45*wide);
    float edge=d+.45*(noise(p*2.56)-.5)+.22*(speck-.5)+.5*(wide-.5);
    // Two pairs of wheel ruts, pressed into the mesh by Art/Road.py, and damp earth between the setts.
    float rut=min(abs(d-1.74),abs(d-2.93)+.05);
    dirt*=1-.17*(1-smoothstep(.05,.25,rut))+.014*noise(p*16);
    dirt*=lerp(float3(.89,.87,.85),1,smoothstep(1.05,1.55,edge));
    // Past the kerb the earth is dark and wet at the bottom of the ditch, and dries up the bank.
    dirt=lerp(dirt,dirt*float3(.50,.45,.40),smoothstep(3.35,3.85,d)*(1-.55*smoothstep(4.25,4.9,d)));
    return lerp(dirt,grass,smoothstep(4.62,5.15,edge));
 }
 // The stream under the road: slow ripples that drift with it, brown where one looks in and sky where one looks along.
 float3 stream(float2 p,float3 v,inout float3 n){
    float2 q=float2(p.x-_Time.y*.55,p.y);
    float a=noise(q*float2(1.7,4.6)),b=noise(q*float2(4.1,9.7)+float2(_Time.y*.3,5));
    float across=noise(q*float2(1.7,4.6)+float2(0,.35))-a,along=noise(q*float2(1.7,4.6)+float2(.35,0))-a;
    n=normalize(float3(-along*.5-.12*(b-.5),1,-across*.7-.12*(b-.5)));
    float mirror=.25+.75*pow(1-saturate(dot(n,v)),2);
    float3 rgb=lerp(float3(.25,.30,.24),float3(.62,.76,.82)*skyTint(),mirror);
    return rgb+.22*skyTint()*smoothstep(.60,.84,.55*a+.45*b);
 }
 half4 frag(F i):SV_Target{
    // Surfaces 1 to 3 are the ground, the far hills and the flags.
    dissolve(_Surface<1||_Surface==4?sceneryVeil(i.ws):i.veil,i.p.xy);
    float3 n=normalize(i.n),even=n,p=i.ws;
    float3 albedo=i.c.rgb*_Tint.rgb;
    float3 v=GetWorldSpaceNormalizeViewDir(p);
    float2 uv=p.xz+p.y*float2(.36,1.29);
    // Relief fades out before it gets smaller than a pixel.
    float reach=max(length(ddx(p)),length(ddy(p)));
    // Art/Road.py marks water with a distance no lawn has.
    bool water=_Surface==1&&i.lane.x>50;
    bool track=_Surface==1&&i.lane.y>0; // see Track.cs
    if(water)albedo=stream(p.xz,v,n);
    else if(_Surface==1){
        // Grass does not hold on a steep face: bare earth in level beds.
        float3 bare=lerp(float3(.44,.36,.27),float3(.60,.51,.40),noise(float2(p.y*7,(p.x+p.z)*.9)));
        albedo=lerp(bare,field(p.xz,i.lane),smoothstep(.52,.78,n.y+.12*(noise(p.xz*3)-.5)));
        // The road is trodden and stony, the lawn soft and hilly.
        float lawn=track?smoothstep(-.1,.4,i.lane.x-i.lane.y):smoothstep(4.3,5.2,i.lane.x),close=1-smoothstep(.05,.13,reach);
        float3 lump=slope(p.xz*lerp(1.5,.85,lawn)),grit=slope(p.xz*5.3+9.1);
        albedo*=1+_Craft.y*lerp(.34*(lump.x-.5)+.22*(grit.x-.5)*close,.26*(lump.x-.5),lawn);
        // Small stones lie in the earth, the most beside the ruts.
        float3 stone=slope(p.xz*3.7+21.3);
        float pebble=smoothstep(.72,.80,stone.x)*close*(1-lawn)*_Craft.y*(track?.35:1);
        albedo=lerp(albedo,lerp(float3(.62,.57,.50),float3(.86,.81,.73),grit.x),.55*pebble);
        n.xz-=_Craft.x*(lump.yz*lerp(.17,.26,lawn)+grit.yz*(.10*close*(1-lawn))+stone.yz*(.22*pebble));
        n=normalize(n);
    }
    if(_Surface==0){
        float wear=noise(uv*3.44)*.095+noise(uv*14.05)*.059+noise(uv*.72)*.114;
        albedo*=.884+wear;
        // Moss on the foot of the walls and the shoulders of the rocks, never up on the
        // terraces where the archers stand. Only bare grey stone takes it.
        float tone=max(albedo.r,max(albedo.g,albedo.b)),dyed=(tone-min(albedo.r,min(albedo.g,albedo.b)))/max(tone,.01);
        float grey=1-smoothstep(.12,.26,dyed),block=1-smoothstep(.26,.38,dyed); // moss likes the grey stones; all of them are hewn
        float damp=noise(uv*.83+5.1)*.62+noise(uv*3.9)*.38+.16*saturate(n.y)-.13*max(p.y,0);
        // Hewn faces: every stone is flat and faces one way, so one projection is enough for it.
        float3 side=abs(n);
        bool level=side.y>max(side.x,side.z),across=side.x>side.z;
        float2 q=level?p.xz:across?p.zy:p.xy;
        // The courtyard and the terraces behind the names stay quieter than the front and the keep.
        block*=1-.55*smoothstep(1.6,3.2,p.z)*(1-smoothstep(17,18.5,p.z));
        float3 hewn=slope(q*1.7),chisel=slope(q*float2(4.6,6.1)+3.7);
        float rough=block*(level?.35:1);
        float2 tilt=_Craft.x*rough*(.21*hewn.yz+.15*chisel.yz*(1-smoothstep(.04,.11,reach)));
        n=normalize(n-(level?float3(tilt.x,0,tilt.y):across?float3(0,tilt.y,tilt.x):float3(tilt,0)));
        albedo*=1+_Craft.y*rough*(.20*(hewn.x-.5)+.16*(chisel.x-.5));
        if(!level){
            // Rain runs down the walls and leaves dark and pale marks; the foot is splashed with earth.
            float run=noise(float2(q.x*2.3,q.y*.20))*.65+noise(float2(q.x*6.1,q.y*.34)+4.4)*.35,where=noise(q*.42+8.8);
            albedo*=1-_Craft.y*block*.42*smoothstep(.48,.72,run)*smoothstep(.35,.65,where);
            albedo*=1+_Craft.y*block*.10*smoothstep(.50,.28,run);
            albedo*=lerp(1,float3(.77,.68,.56),_Craft.y*block*saturate(exp(-1.1*max(p.y,0))*(.55+.8*noise(q*1.3))));
        }
        // Dirt stays in the joints.
        albedo*=lerp(1,float3(.84,.78,.70),_Craft.y*block*(1-smoothstep(.50,.80,i.c.a)));
        albedo=lerp(albedo,_Moss.rgb*(.55+.75*tone),_Moss.a*grey*smoothstep(.40,.62,damp)*(1-smoothstep(3,4,p.y)));
        // The yard, the terraces and every floor the archers stand on take the tone of the hour; the front and the keep do not.
        if(_Terrace.w>.5){
            float yard=smoothstep(1.6,3.2,p.z)*(1-smoothstep(17,18.5,p.z)),deck=smoothstep(.7,.9,even.y)*smoothstep(4.6,5,p.y)*(1-smoothstep(17,18.5,p.z));
            albedo*=lerp(1,_Terrace.rgb,(1-smoothstep(.26,.38,dyed))*max(yard,deck));
        }
    }
    // Snow: deep on the grass, trodden on the road, a cap on every stone, roof and branch.
    if(_Weather.w>0&&!water&&(_Surface<=2||_Surface==4)){
        float trod=_Surface==1?.36+.64*smoothstep(2.5,3.7,i.lane.x+.8*(noise(p.xz*1.3)-.5)):_Surface==0?.80:.9;
        albedo=snowOn(albedo,_Surface==4?float3(0,.62,0):n,trod*(.80+.20*noise(p.xz*2.1)));
    }
    // Rain darkens the ground and stands in puddles in the hollows of the road.
    float puddle=0;
    if(_Weather.x>0&&_Surface<=1&&!water){
        float up=saturate(n.y*2-1);
        albedo*=1-.12*_Weather.x*up; // a dark road would hide the soldiers
        if(_Surface==1){
            puddle=_Weather.x*up*smoothstep(.58,.68,noise(p.xz*.55+31.7)*.88+noise(p.xz*1.9)*.12)*(1-smoothstep(track?2.7:3.2,track?3.2:3.6,i.lane.x));
            float ring=noise(p.xz*9+float2(_Time.y*3.1,-_Time.y*2.3));
            albedo=lerp(albedo,lerp(float3(.33,.31,.28),float3(.60,.60,.58),.35+.30*ring)*skyTint(),puddle*.8);
        }
    }
    float3 sun=sunWay();
    float ndl=saturate(dot(n,sun));
    float shadow=SampleMainLightRealtimeShadow(TransformWorldToShadowCoord(p),false);
    // A fuller sky fill softens the shadow side while the sun keeps its warmth.
    float3 ambient=lerp(float3(.43,.38,.42),float3(.62,.70,.83),n.y*.5+.5)*skyTint();
    // Most walls stand in shade. There the open side of the valley, on the right, draws their relief.
    if(_Surface<=1&&!water)ambient*=max(.4,1+1.1*dot(n-even,float3(.70,.45,-.55)));
    float ao=i.c.a;
    float3 light=ambient*(.78+.22*ao)+ndl*float3(.71,.58,.40)*sunTint()*shadow+lampLight(p,n);
    float3 rgb=albedo*light*(.58+.42*ao);
    float spec=pow(saturate(dot(n,normalize(v+sun))),22);
    if(water||puddle>0)rgb+=(water?1:puddle)*sunTint()*shadow*.5*pow(saturate(dot(n,normalize(v+sun))),90);
    // Cloth, skin, fur and wood of the cast carry a 1 in their coordinate; steel and brass a 0.
    float dull=_Surface==5?saturate(i.lane.x):0;
    rgb+=spec*shadow*(_Surface==5?lerp(.34,.022,dull):.038)*float3(1,.862,.66)*sunTint();
    // A light edge lifts the cast off the scenery, strongest where the sky would catch it.
    if(_Surface>=5){
        float edge=1-saturate(abs(dot(n,v)));
        rgb+=albedo*(.13+.16*edge*edge*edge)*step(_Surface,5.5);
        rgb+=_CastRim.rgb*edge*edge*edge*saturate(.55+.6*n.y);
    }
    if(_Surface==4)rgb=albedo*((.645*skyTint()+.54*shadow*sunTint())*float3(1,.97,.867)+lampLight(p,float3(0,1,0)));
    if(_Surface==2){
        float t=saturate((p.z-30)*.03);
        float3 base=albedo*(.711*skyTint()+.44*ndl*sunTint());
        rgb=lerp(base,lerp(float3(.272,.49,.62),float3(.65,.781,.839),t)*skyTint(),.34+t*.36);
        if(p.z>70){
            float farDepth=saturate((p.z-91)/23);
            rgb=lerp(albedo*float3(.812,.936,1)*(.68+.49*ndl),float3(.796,.854,.913),.35+.39*farDepth);
            rgb=lerp(horizon(i.p.xy).rgb*(_SkyTop.w>.5?1:skyTint()),rgb*skyTint(),smoothstep(4,22,p.y)*(1-smoothstep(.19,.46,abs(UNITY_MATRIX_V[2][1]))));
        }
    }else{
        if(_Surface<5&&_Surface!=3)rgb=grounded(rgb,p);
        rgb=hazed(rgb,p);
    }
    rgb=misted(rgb,p,_Surface>=5?.45:1);
    // The two torches light the ground before the gate, where the wall takes the sun away. The attackers
    // crowd there, dark against it as they are on the road.
    if(_Surface<=1){
        float2 pool=(p.xz-float2(.83,-2.3))*float2(.21,.50);
        float lit=exp(-dot(pool,pool))*saturate(n.y*2-1)*(1-smoothstep(.35,.8,p.y))*(1-shadow*ndl);
        rgb+=albedo*float3(.62,.47,.29)*lit*(.97+.03*sin(_Time.y*7));
    }
    // Torchlight at the arched entrance
    float distToLantern=length(float3(abs(p.x-.833)-3.014,p.y-2.946,p.z+.89));
    rgb+=float3(1,.482,.096)*exp(-distToLantern*2.526)*(.85+.13*sin(_Time.y*11));
    return half4(unglow(rgb),1);
 }
 ENDHLSL
 }
 Pass{
 Name "ShadowCaster"
 Tags{"LightMode"="ShadowCaster"}
 ZWrite On ZTest LEqual Cull Off ColorMask 0
 HLSLPROGRAM
 #pragma vertex shadowVertex
 #pragma fragment shadowFragment
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
 float3 _LightDirection;
 struct S{float4 p:SV_POSITION;float3 ws:TEXCOORD0;nointerpolation float veil:TEXCOORD1;};
 S shadowVertex(V i){
     S o;o.ws=worldPos(i.p.xyz,i.c.rgb);o.veil=_Surface<5?1:soldierVeil();
     o.p=TransformWorldToHClip(ApplyShadowBias(o.ws,TransformObjectToWorldNormal(i.n),_LightDirection));
     return o;
 }
 // What the close cameras dissolve casts no shadow either.
 half4 shadowFragment(S i):SV_Target{
     dissolve(_Surface<1||_Surface==4?sceneryVeil(i.ws):i.veil,i.p.xy);
     return 0;
 }
 ENDHLSL
 }
 }
}
