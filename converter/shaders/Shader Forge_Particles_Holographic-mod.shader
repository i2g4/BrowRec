Shader "Shader Forge/Particles/Holographic-mod" {
	PROPERTIES _LargeScanlineColor _MainColor _NoiseColor _ScanlineColor
	SubShader {
		Tags { "IgnoreProjector"="true" "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest LEqual Cull Off
		Stencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		float4 _MainColor; sampler2D _MainTex; float4 _MainTex_ST; float4 _ScanlineColor; sampler2D _LargeScanline; float4 _LargeScanline_ST; float4 _LargeScanlineColor; float4 _NoiseColor; float _Metallic; float _Gloss; float _StencilComp; float _Stencil; float _StencilOp; float _StencilWriteMask; float _StencilReadMask; float _Cutoff;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=tex2D(_MainTex,UV(_MainTex))*_MainColor*i.color; return c; }
		ENDCG
		}
	}
	Fallback "Shader Forge/Additive"
}
