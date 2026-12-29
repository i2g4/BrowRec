Shader "TextMeshPro/Mobile/Distance Field - Masking" {
	PROPERTIES
	SubShader {
		Tags { "Queue"="Transparent" "IgnoreProjector"="true" "RenderType"="Transparent" }
		Stencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }
		Pass {
		Blend One OneMinusSrcAlpha ZWrite Off ZTest [unity_GUIZTestMode] Cull Off Lighting Off ColorMask [_ColorMask]
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		sampler2D _MainTex; float4 _MainTex_TexelSize; float4 _FaceColor; float4 _OutlineColor; float _FaceDilate; float _OutlineWidth; float _ScaleRatioA; float _GradientScale; float _WeightNormal; float _WeightBold;
		struct a2v { float4 vertex:POSITION; float4 color:COLOR; float2 uv:TEXCOORD0; float2 uv1:TEXCOORD1; };
		struct v2f { float4 pos:SV_POSITION; float4 color:COLOR; float3 uv:TEXCOORD0; };
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.color=v.color; float w=lerp(_WeightNormal,_WeightBold,step(v.uv1.y,0))/4; o.uv=float3(v.uv,(w+_FaceDilate)*_ScaleRatioA*0.5); return o; }
		float4 frag(v2f i) : SV_Target { float d=tex2D(_MainTex,i.uv.xy).a; float2 px=fwidth(i.uv.xy)*_MainTex_TexelSize.zw; float k=max(2*_GradientScale/max(length(px)*0.7071,1e-4),2); float x=d-0.5+i.uv.z; float o=_OutlineWidth*_ScaleRatioA*0.5;
			float4 f=_FaceColor*i.color; f.rgb*=f.a; float4 l=_OutlineColor; l.a*=i.color.a; l.rgb*=l.a; float a=saturate((x-o)*k+0.5); float b=saturate((x+o)*k+0.5); return lerp(l,f,a)*b; }
		ENDCG
		}
	}
}
