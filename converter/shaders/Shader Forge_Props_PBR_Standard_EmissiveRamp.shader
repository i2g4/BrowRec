Shader "Shader Forge/Props/PBR_Standard_EmissiveRamp" {
	PROPERTIES _Color _DecalColor _EmissionColor _SPECGLOSSMAP
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _MainTex; float4 _MainTex_ST; float4 _Color; sampler2D _DecalTex; float4 _DecalTex_ST; float4 _DecalColor; sampler2D _SpecTex; float4 _SpecTex_ST; float4 _SPECGLOSSMAP; float _Gloss; sampler2D _NORMALMAP; float4 _NORMALMAP_ST; float _Norm_Mult; sampler2D _Emission; float4 _Emission_ST; float4 _EmissionColor; float _EmissionScale; sampler2D _EmissionRamp; float4 _EmissionRamp_ST; float _EmissionCutoff;
		struct Input { float2 tc0; float2 tc1; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; o.tc1=v.texcoord1.xy; }
		#define PUV1(t) (IN.tc1*t##_ST.xy+t##_ST.zw)
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 d=tex2D(_DecalTex,PUV1(_DecalTex)); float4 s=tex2D(_SpecTex,PUV(_SpecTex)); float4 c=tex2D(_MainTex,PUV(_MainTex)); o.Albedo=lerp(c.rgb*_Color.rgb,d.rgb*_DecalColor.rgb,d.a*_DecalColor.a); o.Specular=s.rgb*_SPECGLOSSMAP.rgb; o.Smoothness=s.a*_Gloss; float3 n=UnpackNormal(tex2D(_NORMALMAP,PUV(_NORMALMAP))); o.Normal=normalize(float3(n.xy*_Norm_Mult,n.z)); o.Emission=tex2D(_Emission,PUV(_Emission)).rgb*_EmissionColor.rgb;  }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
