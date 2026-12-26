Shader "Projector/Multiply" {
	PROPERTIES
	SubShader {
		Tags { "Queue"="Transparent" }
		Pass {
		Blend DstColor Zero ZWrite Off ZTest LEqual Cull Back ColorMask RGB Offset -1, -1
		CGPROGRAM
		// from the original: the picture is placed by the projector's own matrices, not by the wall's texture coordinates
		#pragma vertex vert
		#pragma fragment frag
		#pragma multi_compile_fog
		#include "UnityCG.cginc"
		struct v2f { float4 uvShadow:TEXCOORD0; float4 uvFalloff:TEXCOORD1; UNITY_FOG_COORDS(2) float4 pos:SV_POSITION; };
		float4x4 unity_Projector; float4x4 unity_ProjectorClip; sampler2D _ShadowTex; sampler2D _FalloffTex;
		v2f vert(float4 vertex:POSITION) { v2f o; o.pos=UnityObjectToClipPos(vertex); o.uvShadow=mul(unity_Projector,vertex); o.uvFalloff=mul(unity_ProjectorClip,vertex); UNITY_TRANSFER_FOG(o,o.pos); return o; }
		fixed4 frag(v2f i) : SV_Target { fixed4 t=tex2Dproj(_ShadowTex,UNITY_PROJ_COORD(i.uvShadow)); t.a=1-t.a; fixed4 f=tex2Dproj(_FalloffTex,UNITY_PROJ_COORD(i.uvFalloff)); fixed4 r=lerp(fixed4(1,1,1,0),t,f.a); UNITY_APPLY_FOG_COLOR(i.fogCoord,r,fixed4(1,1,1,1)); return r; }
		ENDCG
		}
	}
}
