Shader "DrawingSurface" {
	PROPERTIES
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _MainTex; float4 _MainTex_ST; sampler2D _DrawingTex; float4 _DrawingTex_ST;
		struct Input { float2 tc0; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 d=tex2D(_DrawingTex,PUV(_DrawingTex)); o.Albedo=lerp(tex2D(_MainTex,PUV(_MainTex)).rgb,d.rgb,d.a); o.Specular=0.04; o.Smoothness=0; }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
