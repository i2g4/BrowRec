Shader "Shader Forge/Props/LensRender" {
	PROPERTIES _Color
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _MainTex; float4 _MainTex_ST; sampler2D _Mask; float4 _Mask_ST; float4 _Color; float _Gloss; sampler2D _Specular; float4 _Specular_ST; float _Power;
		struct Input { float2 tc0; float3 viewDir; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { // the scope camera's picture glows, darker towards the rim
			float3 c=pow(max(dot(normalize(IN.viewDir),o.Normal),1e-4),_Power)*tex2D(_Mask,PUV(_Mask)).rgb*tex2D(_MainTex,PUV(_MainTex)).rgb*_Color.rgb;
			o.Albedo=0; o.Emission=c; o.Specular=tex2D(_Specular,PUV(_Specular)).rgb; o.Smoothness=_Gloss; }
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
