Shader "Shader Forge/Props/PBR_Sin_AlphaBlend" {
	PROPERTIES _Color _EmissionColor _SPECGLOSSMAP
	SubShader {
		Tags { "IgnoreProjector"="true" "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest LEqual Cull Back
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		sampler2D _MainTex; float4 _MainTex_ST; float4 _Color; sampler2D _SpecTex; float4 _SpecTex_ST; float4 _SPECGLOSSMAP; float _Gloss; sampler2D _NORMALMAP; float4 _NORMALMAP_ST; float _Norm_Mult; sampler2D _Emission; float4 _Emission_ST; float4 _EmissionColor; float _Amplitude; float _Speed; float _WaveLength; float _Cutoff;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=tex2D(_MainTex,UV(_MainTex))*_Color*i.color; return c; }
		ENDCG
		}
	}
	Fallback "AG/Shadow Caster"
}
