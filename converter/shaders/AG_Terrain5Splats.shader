Shader "AG/Terrain5Splats" {
	PROPERTIES
	SubShader {
		Tags { "Queue"="Geometry+100" "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		float _Depth; sampler2D _Control; float4 _Control_ST; sampler2D _Splat0; float4 _Splat0_ST; float _Splat0_uvScale; sampler2D _Splat1; float4 _Splat1_ST; float _Splat1_uvScale; sampler2D _Splat2; float4 _Splat2_ST; float _Splat2_uvScale; sampler2D _Splat3; float4 _Splat3_ST; float _Splat3_uvScale; sampler2D _Control2; float4 _Control2_ST; sampler2D _Splat4; float4 _Splat4_ST; float _Splat4_uvScale;
		struct Input { float2 tc0; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 c=tex2D(_Control,PUV(_Control)); o.Albedo=c.rgb; o.Specular=0.04; o.Smoothness=0.2; }
		ENDCG
	}
	Fallback "Diffuse"
}
