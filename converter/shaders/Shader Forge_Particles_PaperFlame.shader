Shader "Shader Forge/Particles/PaperFlame" {
	PROPERTIES _Color_Inner _TintColor
	SubShader {
		Tags { "IgnoreProjector"="true" "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Blend One One ZWrite Off ZTest LEqual Cull Off
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#pragma multi_compile_fog
		#include "UnityCG.cginc"
		sampler2D _MainTex; float4 _MainTex_ST; float4 _TintColor; float _Speed; float _Amplitude; float _Wavelength; float4 _Color_Inner;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; };
		struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; UNITY_FOG_COORDS(2) float4 color:COLOR; };
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) { v2f o; // the flame wiggles: the vertex colour says how much each corner moves
			o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; v.vertex.xyz+=sin(o.wpos*_Wavelength+_Speed*_Time.y)*_Amplitude*v.color.rgb;
			o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.color=v.color; UNITY_TRANSFER_FOG(o,o.pos); return o; }
		float4 frag(v2f i) : SV_Target { float4 c=float4(2*tex2D(_MainTex,UV(_MainTex)).rgb*(_Color_Inner.rgb*(1-i.color.rgb)+_TintColor.rgb),1); UNITY_APPLY_FOG_COLOR(i.fogCoord,c,fixed4(0,0,0,0)); return c; }
		ENDCG
		}
	}
}
