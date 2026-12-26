Shader "Nature/Terrain/Advanced Bumped (Lite)" {
	PROPERTIES _Color
	SubShader {
		Tags { "Queue"="Geometry-100" "RenderType"="Opaque" "SplatCount"="4" }
		CGPROGRAM
		// written after the original compiled program: four grounds mixed by the control picture and by their own height (alpha)
		#pragma surface surf Lambert vertex:vert
		#pragma target 3.0
		sampler2D _Control, _Splat0, _Splat1, _Splat2, _Splat3; float4 _Control_ST, _Splat0_ST, _Splat1_ST, _Splat2_ST, _Splat3_ST; float _Depth;
		struct Input { float2 tc0; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define T(t) tex2D(t,IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutput o) {
			float4 c=T(_Control), a=T(_Splat0), b=T(_Splat1), d=T(_Splat2), e=T(_Splat3);
			float4 w=c+float4(a.a,b.a,d.a,e.a); w=max(w-max(max(w.x,w.y),max(w.z,w.w))+_Depth,0); w/=dot(w,1);
			o.Albedo=(a.rgb*w.x+b.rgb*w.y+d.rgb*w.z+e.rgb*w.w)*dot(c,1);
		}
		ENDCG
	}
	Dependency "BaseMapShader" = "Diffuse"
	Dependency "Details0" = "Hidden/TerrainEngine/Details/Vertexlit"
	Dependency "Details1" = "Hidden/TerrainEngine/Details/WavingDoublePass"
	Dependency "Details2" = "Hidden/TerrainEngine/Details/BillboardWavingDoublePass"
	Dependency "Tree0" = "Hidden/TerrainEngine/BillboardTree"
	Fallback "Nature/Terrain/Diffuse"
}
