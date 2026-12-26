Shader "Shader Forge/Leaf(instanced)" {
	// written after the original compiled program (tools/disasm.py)
	PROPERTIES _Color
	SubShader {
		Tags { "DisableBatching"="True" "IgnoreProjector"="True" "Queue"="AlphaTest+50" "RenderType"="TransparentCutout" }
		Cull Off
		Pass {
			Name "FORWARD" Tags { "LightMode"="ForwardBase" }
			CGPROGRAM
			#pragma vertex vert
			#pragma fragment frag
			#pragma multi_compile_fwdbase
			#pragma multi_compile_fog
			#pragma target 3.0
			#pragma multi_compile_instancing
			#include "UnityCG.cginc"
			#include "Lighting.cginc"
			#include "AutoLight.cginc"
			float4 _Color; sampler2D _Texture; float4 _Texture_ST; float _OpacityPower, _DiffPower, _Spec, _Gloss, _DiffAmbLight, _Speed, _Amplitude, _WaveLength;
			// wind, as in the original: the whole vertex moves along a wave that runs over world x
			float4 sway(float4 v) { float x = mul(unity_ObjectToWorld, v).x; v.xyz += sin(x * _WaveLength + _Speed * _Time.y) * _Amplitude; return v; }
			struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 w : TEXCOORD1; half3 n : TEXCOORD2; UNITY_FOG_COORDS(3) UNITY_SHADOW_COORDS(4) };
			v2f vert(appdata_full v) { v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_OUTPUT(v2f, o); v.vertex = sway(v.vertex); o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.texcoord.xy; o.w = mul(unity_ObjectToWorld, v.vertex).xyz; o.n = UnityObjectToWorldNormal(v.normal); UNITY_TRANSFER_SHADOW(o, v.texcoord1.xy); UNITY_TRANSFER_FOG(o, o.pos); return o; }
			fixed4 frag(v2f i) : SV_Target {
				float4 t = tex2D(_Texture, TRANSFORM_TEX(i.uv, _Texture)); { float3 f = cross(normalize(ddx(i.w)), normalize(ddy(i.w))); clip(t.a * _OpacityPower * abs(dot(normalize(_WorldSpaceCameraPos - i.w), f)) - 0.5); }
				float3 n = normalize(i.n), l = normalize(_WorldSpaceLightPos0.xyz), a = t.rgb * _Color.rgb; UNITY_LIGHT_ATTENUATION(at, i, i.w);
				float3 c = a * (max(0, dot(n, l)) * at * _LightColor0.rgb + _DiffAmbLight + max(0, ShadeSH9(half4(n, 1))));
				fixed4 r = fixed4(c, 1); UNITY_APPLY_FOG(i.fogCoord, r); return r;
			}
			ENDCG
		}
		Pass {
			Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
			Offset 1, 1
			CGPROGRAM
			#pragma vertex vert
			#pragma fragment frag
			#pragma multi_compile_shadowcaster
			#pragma target 3.0
			#pragma multi_compile_instancing
			#include "UnityCG.cginc"
			#include "Lighting.cginc"
			#include "AutoLight.cginc"
			float4 _Color; sampler2D _Texture; float4 _Texture_ST; float _OpacityPower, _DiffPower, _Spec, _Gloss, _DiffAmbLight, _Speed, _Amplitude, _WaveLength;
			// wind, as in the original: the whole vertex moves along a wave that runs over world x
			float4 sway(float4 v) { float x = mul(unity_ObjectToWorld, v).x; v.xyz += sin(x * _WaveLength + _Speed * _Time.y) * _Amplitude; return v; }
			struct v2f { V2F_SHADOW_CASTER; float2 uv : TEXCOORD1; float3 w : TEXCOORD2; };
			v2f vert(appdata_base v) { v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_OUTPUT(v2f, o); v.vertex = sway(v.vertex); o.uv = v.texcoord.xy; o.w = mul(unity_ObjectToWorld, v.vertex).xyz; TRANSFER_SHADOW_CASTER_NOPOS(o, o.pos) return o; }
			float4 frag(v2f i) : SV_Target { float4 t = tex2D(_Texture, TRANSFORM_TEX(i.uv, _Texture)); { float3 f = cross(normalize(ddx(i.w)), normalize(ddy(i.w))); clip(t.a * _OpacityPower * abs(dot(normalize(_WorldSpaceCameraPos - i.w), f)) - 0.5); } SHADOW_CASTER_FRAGMENT(i) }
			ENDCG
		}
	}
	Fallback Off
}
