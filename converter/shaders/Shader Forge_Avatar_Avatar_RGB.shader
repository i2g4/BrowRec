Shader "Shader Forge/Avatar/Avatar_RGB" {
	PROPERTIES _Base_Col _Blue_Col _Decal_Col _Dirt_Col _Green_Col _Red_Col
	SubShader {
		Tags { "CanUseSpriteAtlas"="true" "RenderType"="Opaque" }
		Cull Off
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _Mask_Tex; float4 _Mask_Tex_ST; float4 _Base_Col; float4 _Red_Col; float4 _Green_Col; float4 _Blue_Col; float4 _Dirt_Col; float _Dirt_Add; sampler2D _Decal_Tex; float4 _Decal_Tex_ST; float4 _Decal_Col; float _Spec; float _Gloss;
		struct Input { float2 tc0; float2 tc1; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; o.tc1=v.texcoord1.xy; }
		#define PUV1(t) (IN.tc1*t##_ST.xy+t##_ST.zw)
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 m=tex2D(_Mask_Tex,PUV(_Mask_Tex)); float3 c=lerp(_Base_Col.rgb,_Red_Col.rgb,m.r); c=lerp(c,_Green_Col.rgb,m.g); c=lerp(c,_Blue_Col.rgb,m.b); float4 d=tex2D(_Decal_Tex,PUV1(_Decal_Tex)); c=lerp(_Decal_Col.rgb,c,d.rgb); float3 a=saturate(m.a+_Dirt_Col.rgb); c=lerp(c*a,saturate(_Dirt_Col.rgb*(1-m.a)+c),_Dirt_Add); o.Albedo=c; o.Specular=_Spec; o.Smoothness=_Gloss;  }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
