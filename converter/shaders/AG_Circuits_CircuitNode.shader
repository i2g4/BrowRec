Shader "AG/Circuits/CircuitNode" {
	PROPERTIES
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf Standard vertex:vert fullforwardshadows addshadow
		#pragma target 3.0
		sampler2D _MainTex; float4 _MainTex_ST; sampler2D _IconTex; float4 _IconTex_ST; float _Glossiness; float _Metallic; float4 _PinMask; float _Cutoff; float4 _IconTexScaleOffset;
		struct Input { float2 tc0; float2 tc1; float4 color : COLOR; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; o.tc1=v.texcoord1.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		// every pin of the block carries its own number in the mesh colour; pins this node does not have are left out
		float gone(float mask, float bit) { return bit<.5 ? 0 : saturate(bit-fmod(floor(mask),bit*2)); }
		void surf(Input IN, inout SurfaceOutputStandard o) { float2 b=floor(IN.color.xy*256); clip(gone(_PinMask.x,b.x)+gone(_PinMask.y,b.y)>0 ? -1 : 1);
			float4 c=tex2D(_MainTex,PUV(_MainTex)),i=tex2D(_IconTex,(IN.tc1*_IconTex_ST.xy+_IconTex_ST.zw)*_IconTexScaleOffset.xy+_IconTexScaleOffset.zw); o.Albedo=lerp(c.rgb,i.rgb,i.a); o.Metallic=_Metallic; o.Smoothness=_Glossiness; }
		ENDCG
	}
	Fallback "Diffuse"
}
