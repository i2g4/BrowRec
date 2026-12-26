Shader "Shader Forge/Props/ScrollingMarquee" {
	PROPERTIES _Color _Emission_Color
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _BumpMap; float4 _BumpMap_ST; float4 _Color; sampler2D _MainTex; float4 _MainTex_ST; float _Metallic; float _Gloss; sampler2D _Emission; float4 _Emission_ST; sampler2D _Emission_Stencil; float4 _Emission_Stencil_ST; float4 _Emission_Color; float _PanningSpeedU; float _PanningSpeedV;
		struct Input { float2 tc0; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 c=tex2D(_BumpMap,PUV(_BumpMap))*_Color; o.Albedo=c.rgb; o.Specular=0.04; o.Smoothness=0.2; }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
