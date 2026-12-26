Shader "AG/AvatarFace" {
	PROPERTIES
	SubShader {
		Tags { "IgnoreProjector"="true" "PreviewType"="Plane" "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Blend Zero SrcColor ZWrite Off ZTest LEqual Cull Back Offset -1, -1
		CGPROGRAM
		// written from the original compiled shader (tools/disasm.py): six layers of one picture sheet, multiplied together
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.5
		#include "UnityCG.cginc"
		UNITY_DECLARE_TEX2DARRAY(_SpriteArray);
		float4 _BrowOffsets; float _BrowIdx; float4 _LeftEye; float4 _RightEye; float _EyeIdx; float4 _Nose; float _NoseIdx; float4 _Mouth; float _MouthIdx;
		struct a2v { float4 vertex:POSITION; float2 uv:TEXCOORD0; };
		struct v2f { float4 pos:SV_POSITION; float3 a:TEXCOORD0; float3 b:TEXCOORD1; float3 c:TEXCOORD2; float3 d:TEXCOORD3; float3 e:TEXCOORD4; float3 f:TEXCOORD5; };
		float3 Part(float2 uv, float2 anchor, float2 scale, float idx) { return float3(anchor+(uv-anchor)/scale, idx); }
		v2f vert(a2v v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex);
			o.a=Part(v.uv,_BrowOffsets.zw+_RightEye.xy,_RightEye.zw,_BrowIdx); o.b=Part(v.uv,_BrowOffsets.xy+_LeftEye.xy,_LeftEye.zw,_BrowIdx);
			o.c=Part(v.uv,_RightEye.xy,_RightEye.zw,_EyeIdx); o.d=Part(v.uv,_LeftEye.xy,_LeftEye.zw,_EyeIdx);
			o.e=Part(v.uv,_Nose.xy,_Nose.zw,_NoseIdx); o.f=Part(v.uv,_Mouth.xy,_Mouth.zw,_MouthIdx); return o; }
		#define S(p) UNITY_SAMPLE_TEX2DARRAY(_SpriteArray,p)
		float4 frag(v2f i) : SV_Target { return S(i.a)*S(i.b)*S(i.c)*S(i.d)*S(i.e)*S(i.f); }
		ENDCG
		}
	}
}
