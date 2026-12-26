Shader "Shader Forge/Nature/Waterfall" {
	PROPERTIES _Color _FoamColor
	SubShader {
		Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" }
		Cull Off
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		float _Metallic; float _Gloss; float4 _Color; sampler2D _MainTex; float4 _MainTex_ST; sampler2D _FoamTex; float4 _FoamTex_ST; float4 _FoamColor; float _Oscillation; float _EmissivePower; float _Cutoff;
		struct Input { float2 tc0; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 c=tex2D(_MainTex,PUV(_MainTex))*_Color; o.Albedo=c.rgb; o.Specular=0.04; o.Smoothness=0.2; clip(c.a-0.5); }
		ENDCG
	}
}
