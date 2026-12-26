Shader "AG/Terrain3Splats" {
	// written after the original compiled program: three grounds mixed by the control picture and by their own height (alpha)
	PROPERTIES
	SubShader {
		Tags { "Queue"="Geometry+100" "RenderType"="Opaque" }
		CGPROGRAM
		#pragma surface surf Lambert vertex:vert
		#pragma target 3.0
		sampler2D _Control, _Splat0, _Splat1, _Splat2; float4 _Control_ST; float _Depth, _Splat0_uvScale, _Splat1_uvScale, _Splat2_uvScale;
		struct Input { float2 tc0; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input, o); o.tc0 = v.texcoord.xy * _Control_ST.xy + _Control_ST.zw; }
		void surf(Input IN, inout SurfaceOutput o) {
			float4 c = tex2D(_Control, IN.tc0), a = tex2D(_Splat0, IN.tc0 * _Splat0_uvScale), b = tex2D(_Splat1, IN.tc0 * _Splat1_uvScale), d = tex2D(_Splat2, IN.tc0 * _Splat2_uvScale);
			float3 w = c.rgb + float3(a.a, b.a, d.a); w = max(w - max(w.x, max(w.y, w.z)) + _Depth, 0); w /= dot(w, 1);
			o.Albedo = (a.rgb * w.x + b.rgb * w.y + d.rgb * w.z) * dot(c, 1);
		}
		ENDCG
	}
	Fallback "Diffuse"
}
