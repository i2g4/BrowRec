Shader "Standard (No Culling)" {
	PROPERTIES _Color
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Off
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		float4 _Color; sampler2D _MainTex; float4 _MainTex_ST; float _Glossiness; float _Metallic;
		struct Input { float2 tc0; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 c=tex2D(_MainTex,PUV(_MainTex))*_Color; o.Albedo=c.rgb*(1-_Metallic*0.96); o.Specular=lerp(0.04,c.rgb,_Metallic); o.Smoothness=_Glossiness; }
		ENDCG
	}
	Fallback "Diffuse"
}
