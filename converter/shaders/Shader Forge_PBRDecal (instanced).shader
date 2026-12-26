Shader "Shader Forge/PBRDecal (instanced)" {
	PROPERTIES _Color _EmissionColor
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		float4 _Color; sampler2D _MainTex; float4 _MainTex_ST; float _Gloss; sampler2D _DecalTex; float4 _DecalTex_ST; sampler2D _SpecTex; float4 _SpecTex_ST; sampler2D _NormalTex; float4 _NormalTex_ST; float _Normal; float4 _EmissionColor;
		struct Input { float2 tc0; float2 tc1; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; o.tc1=v.texcoord1.xy; }
		#define PUV1(t) (IN.tc1*t##_ST.xy+t##_ST.zw)
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 d=tex2D(_DecalTex,PUV1(_DecalTex)); o.Albedo=lerp(tex2D(_MainTex,PUV(_MainTex)).rgb,d.rgb,d.a)*_Color.rgb; float4 s=tex2D(_SpecTex,PUV(_SpecTex)); o.Specular=s.rgb; o.Smoothness=_Gloss; float3 n=UnpackNormal(tex2D(_NormalTex,PUV(_NormalTex))); o.Normal=normalize(float3(n.xy*_Normal,n.z));  }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
