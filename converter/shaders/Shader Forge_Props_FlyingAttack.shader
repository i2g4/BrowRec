Shader "Shader Forge/Props/FlyingAttack" {
	PROPERTIES _Color _InnerColor _OuterColor
	SubShader {
		Tags { "Queue"="Geometry+1" "RenderType"="Opaque" }
		Pass { // outline: the ball a bit bigger, inside out, in the outer colour
			Name "OUTLINE"
			Cull Front
			CGPROGRAM
			#pragma vertex v
			#pragma fragment f
			#include "UnityCG.cginc"
			float _Outline; float4 _OuterColor;
			float4 v(float4 p : POSITION) : SV_POSITION { return UnityObjectToClipPos(p.xyz+p.xyz/length(p)*_Outline); }
			fixed4 f() : SV_Target { return fixed4(_OuterColor.rgb,1); }
			ENDCG
		}
		Cull Back
		CGPROGRAM
		#pragma surface surf Standard fullforwardshadows nofog
		#pragma target 3.0
		sampler2D _BumpMap; float4 _Color, _OuterColor, _InnerColor; half _Metallic, _Gloss, _Fresnel, _Normal;
		struct Input { float2 uv_BumpMap; float3 viewDir; };
		void surf(Input IN, inout SurfaceOutputStandard o) { // glows: inner colour in the middle, outer colour at the edge
			float3 n=normalize(float3(UnpackNormal(tex2D(_BumpMap,IN.uv_BumpMap)).xy,_Normal)); o.Normal=n;
			o.Albedo=_Color.rgb; o.Metallic=_Metallic; o.Smoothness=_Gloss;
			o.Emission=lerp(_InnerColor.rgb,_OuterColor.rgb,pow(max(1-max(0,dot(n,normalize(IN.viewDir))),1e-4),_Fresnel));
		}
		ENDCG
	}
	Fallback "AG/Shadow Caster"
}
