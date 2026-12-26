Shader "Shader Forge/Leaf_noClip" {
	PROPERTIES _Color
	SubShader {
		Tags { "DisableBatching"="true" "IgnoreProjector"="true" "Queue"="AlphaTest+50" "RenderType"="TransparentCutout" }
		Cull Off
		CGPROGRAM
		#pragma surface surf StandardSpecular vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		float4 _Color; sampler2D _Texture; float4 _Texture_ST; float _OpacityPower; float _DiffPower; float _Spec; float _Gloss; float _DiffAmbLight; float _Speed; float _Amplitude; float _WaveLength; float _Cutoff;
		struct Input { float2 tc0; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) { float4 c=tex2D(_Texture,PUV(_Texture))*_Color; o.Albedo=c.rgb; o.Specular=0.04; o.Smoothness=0.2; clip(c.a-0.5); }
		ENDCG
	}
	Fallback "Standard"
}
