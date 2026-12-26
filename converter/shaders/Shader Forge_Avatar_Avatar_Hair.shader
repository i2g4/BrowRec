Shader "Shader Forge/Avatar/Avatar_Hair" {
	PROPERTIES _Color
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Off
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _Col_Tex; float4 _Col_Tex_ST; float4 _Color; float _Dirt_Mult; float _Dirt_Exp; sampler2D _Spec_Tex; float4 _Spec_Tex_ST; float _Gloss; sampler2D _BumpMap; float4 _BumpMap_ST; float _Normal_Mult; sampler2D _BumpMap2; float4 _BumpMap2_ST; float _Normal_Detail_Mult;
		struct Input { float2 tc0; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float3 c=lerp(_Color.rgb*_Dirt_Mult,_Color.rgb,pow(max(IN.color.rgb,1e-4),_Dirt_Exp))*tex2D(_Col_Tex,PUV(_Col_Tex)).rgb; o.Albedo=c; o.Specular=tex2D(_Spec_Tex,PUV(_Spec_Tex)).rgb; o.Smoothness=_Gloss; float3 a=UnpackNormal(tex2D(_BumpMap,PUV(_BumpMap))),b=UnpackNormal(tex2D(_BumpMap2,PUV(_BumpMap2))); a=float3(a.xy*_Normal_Mult,a.z+1); b=float3(-b.xy*_Normal_Detail_Mult,b.z); o.Normal=normalize(a*dot(a,b)/a.z-b); }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
