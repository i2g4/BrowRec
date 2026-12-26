Shader "AG/RecRoyale/Bee Wall" {
	PROPERTIES _TintColor
	SubShader {
		Tags { "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest LEqual Cull Off
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		sampler2D _MainTex; float4 _MainTex_ST; sampler2D _HologramScanline1; float4 _HologramScanline1_ST; float _HologramMoveSpeed1; sampler2D _HologramScanline2; float4 _HologramScanline2_ST; float _HologramMoveSpeed2; float _HologramFadeMin; float _HologramFadeMax; float _HologramFlickerSpeed; float _EdgeWidth; float _EdgeHardness; float4 _TintColor; float _FadeStartViewDistance; float _FadeEndViewDistance; float _BeeFogPower; float _BeeFogDistance; float _DepthModePC; float _DepthModePS4;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=tex2D(_MainTex,UV(_MainTex))*_TintColor*i.color; return c; }
		ENDCG
		}
	}
}
