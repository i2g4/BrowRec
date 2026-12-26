Shader "AG/WorldFadeScreenFast" {
	PROPERTIES _FadeColor
	SubShader {
		Tags { "Queue"="Transparent" "RenderType"="Opaque" }
		Pass {
		Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest Always Cull Off
		Stencil { Ref 255 ReadMask [_StencilMask] WriteMask 0 Comp NotEqual }
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		float4 _FadeColor; float _StencilMask;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=float4(1,1,1,1)*_FadeColor*i.color; return c; }
		ENDCG
		}
	}
}
