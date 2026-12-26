Shader "Shader Forge/Avatar/Avatar_RGB_Normal_DecalSpec" {
	PROPERTIES _Base_Col _Blue_Col _Decal_Col _Dirt_Col _Emission_Col _Green_Col _Red_Col
	SubShader {
		Tags { "CanUseSpriteAtlas"="true" "RenderType"="Opaque" }
		Cull Off
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _MainTex; float4 _MainTex_ST; float4 _Base_Col; float4 _Red_Col; float4 _Green_Col; float4 _Blue_Col; float4 _Dirt_Col; float _Dirt_Add; sampler2D _Decal_Tex; float4 _Decal_Tex_ST; float4 _Decal_Col; sampler2D _Emission_Tex; float4 _Emission_Tex_ST; float4 _Emission_Col; sampler2D _Spec_Tex; float4 _Spec_Tex_ST; float _Gloss; sampler2D _Norm_Tex; float4 _Norm_Tex_ST; float _Norm_Mult; float _AOStrength; float _DecalGloss;
		struct Input { float2 tc0; float2 tc1; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; o.tc1=v.texcoord1.xy; }
		#define PUV1(t) (IN.tc1*t##_ST.xy+t##_ST.zw)
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 m=tex2D(_MainTex,PUV(_MainTex)); float3 c=lerp(_Base_Col.rgb,_Red_Col.rgb,m.r); c=lerp(c,_Green_Col.rgb,m.g); c=lerp(c,_Blue_Col.rgb,m.b); float4 d=tex2D(_Decal_Tex,PUV1(_Decal_Tex)); c=lerp(_Decal_Col.rgb,c,d.rgb); float3 a=saturate(m.a+_Dirt_Col.rgb); c=lerp(c*a,saturate(_Dirt_Col.rgb*(1-m.a)+c),_Dirt_Add); c*=pow(max(IN.color.rgb,1e-4),_AOStrength); float4 s=tex2D(_Spec_Tex,PUV(_Spec_Tex)); o.Albedo=c; o.Specular=s.rgb; o.Smoothness=saturate(s.a*_Gloss+d.a*_DecalGloss); float3 n=UnpackNormal(tex2D(_Norm_Tex,PUV(_Norm_Tex))); o.Normal=normalize(float3(n.xy*_Norm_Mult,n.z)); o.Emission=tex2D(_Emission_Tex,PUV(_Emission_Tex)).rgb*_Emission_Col.rgb;  }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
