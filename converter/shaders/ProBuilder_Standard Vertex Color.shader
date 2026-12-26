Shader "ProBuilder/Standard Vertex Color" {
	PROPERTIES _Color
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		float4 _Color; sampler2D _MainTex; float4 _MainTex_ST; float _Glossiness; float _Metallic;
		struct Input { float2 tc0; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 c=tex2D(_MainTex,PUV(_MainTex))*_Color; o.Albedo=c.rgb; o.Specular=0.04; o.Smoothness=0.2; }
		ENDCG
	}
	Fallback "Standard"
}
