Shader "Shader Forge/DistortAnim" {
	PROPERTIES _DepthColor _FoamColor _SurfaceColor
	SubShader {
		Tags { "IgnoreProjector"="true" "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Blend One OneMinusSrcAlpha ZWrite Off ZTest LEqual Cull Back
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		sampler2D _Color_Tex; float4 _Color_Tex_ST; float4 _FoamColor; float4 _SurfaceColor; float4 _DepthColor; float _EdgeDistance; float _Distortion; sampler2D _Refraction; float4 _Refraction_ST; float _UV_Scale; float _RefractionPower; float _Specular; float _Roughness; float _Opacity; float _Cutoff;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float2 u=i.uv*_UV_Scale; float w=tex2D(_Color_Tex,u*0.1+_Time.x*_Distortion).r; float o=saturate(_Opacity); return float4(lerp(_DepthColor.rgb,_SurfaceColor.rgb,w)*o,o); }
		ENDCG
		}
	}
	Fallback "AG/Shadow Caster"
}
