Shader "AG/Ignore Effect" {
	PROPERTIES _TintColor
	SubShader {
		Tags { "IgnoreProjector"="true" "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Tags { "LightMode"="ForwardBase" }
		Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest Less Cull Back
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#pragma multi_compile_fog
		#include "UnityCG.cginc"
		float4 _TintColor; float _SoftParticles; float4 _FadeCenter; float _FadeStartSqDistance; float _FadeCompleteSqDistance; float _MinAlpha; float _Fresnel;
		struct a2v { float4 vertex:POSITION; float3 normal:NORMAL; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float3 n:TEXCOORD0; float3 wpos:TEXCOORD1; UNITY_FOG_COORDS(2) float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.n=UnityObjectToWorldNormal(v.normal); o.color=v.color; UNITY_TRANSFER_FOG(o,o.pos); return o; }
		float4 frag(v2f i) : SV_Target { float3 n=normalize(i.n); float rim=pow(max(1-max(dot(n,normalize(_WorldSpaceCameraPos-i.wpos)),0),1e-5),_Fresnel);
			float3 sh=SHEvalLinearL0L1(float4(n,1))+SHEvalLinearL2(float4(n,1)); float4 c; c.a=1; c.rgb=2*sh*rim*i.color.rgb*_TintColor.rgb; UNITY_APPLY_FOG(i.fogCoord,c);
			float2 d=i.wpos.xz-_FadeCenter.xz; float t=1; if (_FadeStartSqDistance!=_FadeCompleteSqDistance) t=smoothstep(0,1,saturate((dot(d,d)-_FadeCompleteSqDistance)/(_FadeStartSqDistance-_FadeCompleteSqDistance)));
			c.a=max(t*i.color.a*_TintColor.a,_MinAlpha)*rim; return c; }
		ENDCG
		}
	}
}
