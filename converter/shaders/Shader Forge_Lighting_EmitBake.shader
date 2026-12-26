Shader "Shader Forge/Lighting/EmitBake" {
	PROPERTIES _Emission
	SubShader {
		Tags { "IgnoreProjector"="true" "Queue"="Transparent" "RenderType"="Transparent" }
		Pass {
		Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest LEqual Cull Back
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#include "UnityCG.cginc"
		float4 _Emission; float _EmissionPower; float _Opacity;
		float4 vert(float4 v:POSITION) : SV_POSITION { return UnityObjectToClipPos(v); }
		float4 frag() : SV_Target { return float4(_Emission.rgb*_EmissionPower,_Opacity); }
		ENDCG
		}
		Pass {
		Name "Meta" Tags { "LightMode"="Meta" } Cull Off
		CGPROGRAM
		// the glow these invisible panels give to the room when the light is worked out
		#pragma vertex vert
		#pragma fragment frag
		#pragma shader_feature EDITOR_VISUALIZATION
		#include "UnityCG.cginc"
		#include "UnityMetaPass.cginc"
		float4 _Emission; float _EmissionPower;
		float4 vert(appdata_full v) : SV_POSITION { return UnityMetaVertexPosition(v.vertex,v.texcoord1.xy,v.texcoord2.xy,unity_LightmapST,unity_DynamicLightmapST); }
		float4 frag() : SV_Target { UnityMetaInput o; UNITY_INITIALIZE_OUTPUT(UnityMetaInput,o); o.Albedo=0; o.Emission=_Emission.rgb*_EmissionPower; return UnityMetaFragment(o); }
		ENDCG
		}
	}
	Fallback "Diffuse"
}
