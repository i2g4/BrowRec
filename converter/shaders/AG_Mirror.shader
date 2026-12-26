Shader "AG/Mirror" {
	PROPERTIES
	SubShader {
		Tags { "RenderType"="Opaque" }
		Pass {
		Blend One Zero ZWrite On ZTest LEqual Cull Back
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		sampler2D _MainTex; float4 _MainTex_ST; sampler2D _LeftReflectionTex; float4 _LeftReflectionTex_ST; sampler2D _RightReflectionTex; float4 _RightReflectionTex_ST;
		float4x4 _LeftMirrorCameraViewProj; float4x4 _RightMirrorCameraViewProj;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; float4 c=mul(unity_StereoEyeIndex==0?_LeftMirrorCameraViewProj:_RightMirrorCameraViewProj,mul(unity_ObjectToWorld,v.vertex)); o.spos=float4((c.xy+c.w)*0.5,c.zw); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float2 s=i.spos.xy/i.spos.w; float4 r=unity_StereoEyeIndex==0?tex2D(_LeftReflectionTex,s):tex2D(_RightReflectionTex,s); return tex2D(_MainTex,UV(_MainTex))*r; }
		ENDCG
		}
	}
}
