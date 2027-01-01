Shader "Shader Forge/DistortAnimLake" {
	PROPERTIES _DepthColor _FoamColor _SurfaceColor
	SubShader {
		Tags { "IgnoreProjector"="true" "Queue"="Transparent" "RenderType"="Transparent" }
		ZWrite Off
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert
		#pragma target 3.0
		sampler2D _Color_Tex, _Refraction; float4 _Color_Tex_ST, _Refraction_ST, _DepthColor; float _UV_Scale, _RefractionPower, _Specular, _Roughness;
		struct Input { float2 tc0; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) {
			float3 n=UnpackNormal(tex2D(_Refraction,(IN.tc0*_UV_Scale+_Time.y*float2(.006,.003))*_Refraction_ST.xy+_Refraction_ST.zw));
			o.Normal=normalize(lerp(float3(0,0,1),n,_RefractionPower)); o.Specular=_Specular; o.Smoothness=1-_Roughness;
			o.Albedo=_DepthColor.rgb*tex2D(_Color_Tex,IN.tc0*_Color_Tex_ST.xy+_Color_Tex_ST.zw).rgb*(1-_Specular);
		}
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
