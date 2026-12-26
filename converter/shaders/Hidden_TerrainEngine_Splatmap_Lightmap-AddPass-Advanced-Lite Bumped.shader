Shader "Hidden/TerrainEngine/Splatmap/Lightmap-AddPass-Advanced-Lite Bumped" {
	PROPERTIES
	SubShader {
		Tags { "IgnoreProjector"="true" "Queue"="Geometry-99" "RenderType"="Opaque" "SplatCount"="4" }
		Pass {
		Blend One One ZWrite Off ZTest LEqual Cull Back
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		float _Depth; sampler2D _Control; float4 _Control_ST; sampler2D _Splat3; float4 _Splat3_ST; sampler2D _Splat2; float4 _Splat2_ST; sampler2D _Splat1; float4 _Splat1_ST; sampler2D _Splat0; float4 _Splat0_ST; sampler2D _Normal3; float4 _Normal3_ST; sampler2D _Normal2; float4 _Normal2_ST; sampler2D _Normal1; float4 _Normal1_ST; sampler2D _Normal0; float4 _Normal0_ST;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=tex2D(_Control,UV(_Control))*i.color; return c; }
		ENDCG
		}
	}
}
