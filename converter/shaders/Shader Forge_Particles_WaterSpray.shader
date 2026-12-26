Shader "Shader Forge/Particles/WaterSpray" {
	PROPERTIES
	SubShader {
		Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _mainTexture; float4 _mainTexture_ST; float _node_5580; float _EmissivePower; float _Cutoff;
		struct Input { float2 tc0; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 c=tex2D(_mainTexture,PUV(_mainTexture)); o.Albedo=c.rgb; o.Specular=0.04; o.Smoothness=0.2; clip(c.a-0.5); }
		ENDCG
	}
	Fallback "Particles/Alpha Blended"
}
