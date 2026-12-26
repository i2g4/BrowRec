Shader "Shader Forge/Particles/PortalFogFresnel" {
	PROPERTIES _Color
	SubShader {
		Tags { "CanUseSpriteAtlas"="true" "IgnoreProjector"="true" "Queue"="Transparent+50" "RenderType"="Transparent" }
		Pass {
		Blend One One ZWrite Off ZTest LEqual Cull Off
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		float4 _Color; float _FadeDistance; float _DistancePower; float _StartDistance; float _EndDistance; float _VValue; float _UValue;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=float4(1,1,1,1)*_Color*i.color; return c; }
		ENDCG
		}
	}
	Fallback "Particles/Additive (Soft)"
}
