Shader "UI/Default-Depth" {
	PROPERTIES _Color
	SubShader {
		Tags { "CanUseSpriteAtlas"="true" "IgnoreProjector"="true" "PreviewType"="Plane" "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Blend SrcAlpha OneMinusSrcAlpha ZWrite On ZTest [unity_GUIZTestMode] Cull Off ColorMask [_ColorMask]
		Stencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#pragma multi_compile __ UNITY_UI_ALPHACLIP
		#include "UnityCG.cginc"
		#include "UnityUI.cginc"
		float4 _ClipRect;
		sampler2D _MainTex; float4 _TextureSampleAdd; float4 _MainTex_ST; float4 _Color; float _StencilComp; float _Stencil; float _StencilOp; float _StencilWriteMask; float _StencilReadMask; float _ColorMask; float _UseUIAlphaClip;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=v.vertex.xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=(tex2D(_MainTex,UV(_MainTex))+_TextureSampleAdd)*_Color*i.color; c.a*=UnityGet2DClipping(i.wpos.xy,_ClipRect);
		#ifdef UNITY_UI_ALPHACLIP
		clip(min(c.a-0.001,tex2D(_MainTex,UV(_MainTex)).a-0.25)); // original cuts at 0.001; the blurred edge of small pictures still blocked what is behind them
		#endif
		return c; }
		ENDCG
		}
	}
}
