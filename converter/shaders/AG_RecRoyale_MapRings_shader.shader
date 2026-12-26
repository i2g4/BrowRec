Shader "AG/RecRoyale_MapRings_shader" {
	PROPERTIES _BackgroundColor _InnerRingColor _OuterRingColor _OverlayColor
	SubShader {
		Tags {  }
		Pass {
		Blend One Zero ZWrite On ZTest LEqual Cull Back
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		sampler2D _MainTex; float4 _MainTex_ST; sampler2D _OverlayTex; float4 _OverlayTex_ST; float4 _OverlayColor; float4 _BackgroundColor; float4 _InnerRingColor; float _InnerRingThickness; float4 _OuterRingColor; float _OuterRingThickness;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=tex2D(_MainTex,UV(_MainTex))*_OverlayColor*i.color; return c; }
		ENDCG
		}
	}
}
