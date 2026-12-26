Shader "Shader Forge/Props/PBR_VertColor" {
	PROPERTIES _Color _Spec_Col
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _MainTex; float4 _MainTex_ST; float4 _Color; sampler2D _SpecTex; float4 _SpecTex_ST; float4 _Spec_Col; float _Gloss; sampler2D _NormTex; float4 _NormTex_ST; float _Norm_Mult;
		struct Input { float2 tc0; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 s=tex2D(_SpecTex,PUV(_SpecTex)); o.Albedo=tex2D(_MainTex,PUV(_MainTex)).rgb*_Color.rgb*IN.color.rgb; // the original multiplies by the paint colour stored in the mesh
		  o.Specular=s.rgb*_Spec_Col.rgb; o.Smoothness=s.a*_Gloss; float3 n=UnpackNormal(tex2D(_NormTex,PUV(_NormTex))); o.Normal=normalize(float3(n.xy*_Norm_Mult,n.z)); }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
