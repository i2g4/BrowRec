Shader "AG/SwordTrail" {
	PROPERTIES _TintColor
	SubShader {
		Tags { "Queue"="Transparent+1" "RenderType"="Transparent" }
		Pass {
		Blend SrcAlpha OneMinusSrcAlpha ZWrite On ZTest LEqual Cull Back
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		sampler2D _MainTex; float4 _MainTex_ST; float4 _TintColor; float _FadeInUTexCoord; float _FadeOutUTexCoord; float _FadeInVTexCoord; float _FadeOutVTexCoord;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }
		float4 frag(v2f i) : SV_Target { float4 c=tex2D(_MainTex,i.uv)*_TintColor*i.color; c.a*=smoothstep(0,_FadeInUTexCoord,i.uv.x)*smoothstep(0,_FadeInVTexCoord,i.uv.y)*(1-smoothstep(_FadeOutUTexCoord,1,i.uv.x))*(1-smoothstep(_FadeOutVTexCoord,1,i.uv.y)); return c; }
		ENDCG
		}
	}
}
