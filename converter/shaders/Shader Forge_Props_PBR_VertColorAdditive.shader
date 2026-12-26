Shader "Shader Forge/Props/PBR_VertColorAdditive" {
	PROPERTIES _Color _Spec_Col
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _MainTex; float4 _MainTex_ST; float4 _Color; sampler2D _SpecTex; float4 _SpecTex_ST; float4 _Spec_Col; float _Gloss; sampler2D _NormTex; float4 _NormTex_ST; float _Norm_Mult; float _VertColorPower;
		struct Input { float2 tc0; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { // as in the original: the picture's alpha says where the paint goes, the paint colour stored in the mesh is ADDED
			float4 c=tex2D(_MainTex,PUV(_MainTex)),s=tex2D(_SpecTex,PUV(_SpecTex)); o.Albedo=lerp(c.rgb,(IN.color.rgb*_VertColorPower+c.rgb)*_Color.rgb,c.a);
			o.Specular=s.rgb*_Spec_Col.rgb; o.Smoothness=s.a*_Gloss; float3 n=UnpackNormal(tex2D(_NormTex,PUV(_NormTex))); o.Normal=normalize(float3(n.xy*_Norm_Mult,n.z)); }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
