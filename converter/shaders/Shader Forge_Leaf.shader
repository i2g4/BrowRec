Shader "Shader Forge/Leaf" {
	PROPERTIES _Color
	SubShader {
		Tags { "IgnoreProjector"="True" "Queue"="AlphaTest+50" "RenderType"="TransparentCutout" }
		Cull Off
		Pass {
			Name "FORWARD" Tags { "LightMode"="ForwardBase" }
			CGPROGRAM
			#pragma vertex vert
			#pragma fragment frag
			#pragma target 3.0
			#pragma multi_compile_fwdbase
			#pragma multi_compile_fog
			#include "UnityCG.cginc"
			#include "Lighting.cginc"
			#include "AutoLight.cginc"
			float4 _Color; sampler2D _Texture; float4 _Texture_ST; float _OpacityPower, _EmitPower, _Spec, _Gloss, _DiffAmbLight, _Speed, _Amplitude, _WaveLength;
			float4 sway(float4 v) { float x = mul(unity_ObjectToWorld, v).x; v.xyz += sin(x * _WaveLength + _Speed * _Time.y) * _Amplitude; return v; }
			void edge(float a, float3 w) { float3 f = cross(normalize(ddx(w)), normalize(ddy(w))); clip(a * _OpacityPower * abs(dot(normalize(_WorldSpaceCameraPos - w), f)) - 0.5); }
			float p5(float x) { float y = x * x; return y * y * x; }
			struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 w : TEXCOORD1; float3 n : TEXCOORD2; UNITY_FOG_COORDS(3) UNITY_SHADOW_COORDS(4) };
			v2f vert(appdata_full v) { v2f o; UNITY_INITIALIZE_OUTPUT(v2f, o); v.vertex = sway(v.vertex); o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.texcoord.xy; o.w = mul(unity_ObjectToWorld, v.vertex).xyz; o.n = UnityObjectToWorldNormal(v.normal); UNITY_TRANSFER_SHADOW(o, v.texcoord1.xy); UNITY_TRANSFER_FOG(o, o.pos); return o; }
			fixed4 frag(v2f i) : SV_Target {
				float4 t = tex2D(_Texture, TRANSFORM_TEX(i.uv, _Texture)); edge(t.a, i.w); UNITY_LIGHT_ATTENUATION(at, i, i.w);
				float3 n = normalize(i.n), l = normalize(_WorldSpaceLightPos0.xyz), v = normalize(_WorldSpaceCameraPos - i.w), h = normalize(l + v), a = t.rgb * _Color.rgb, sp = a * _Spec, lc = _LightColor0.rgb * at;
				float nl = max(0, dot(n, l)), nv = max(0, dot(n, v)), nh = max(1e-4, dot(n, h)), lh = max(0, dot(l, h)), fd = 2 * lh * lh * _Gloss - 0.5;
				float d = nl * (1 + fd * p5(1.00001 - nl)) * (1 + fd * p5(1.00001 - nv));
				float k = _Gloss * 0.797885, r4 = max(_Gloss * _Gloss * _Gloss * _Gloss, 1e-4), q = max(2 / r4 - 2, 1e-4);
				float s = nl * 0.25 / ((nl * (1 - k) + k) * (nv * (1 - k) + k) + 1e-5) * (q + 2) * 0.159155 * pow(nh, q) * 0.785398 * pow(nh, exp2((1 - _Gloss) * 10 + 1));
				float3 c = (d * lc + _DiffAmbLight) * a * (1 - max(sp.r, max(sp.g, sp.b))) + s * lc * _LightColor0.rgb * (sp + (1 - sp) * p5(1 - lh)) + a * _EmitPower;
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
			#pragma target 3.0
			#pragma multi_compile_shadowcaster
			#include "UnityCG.cginc"
			#include "Lighting.cginc"
			#include "AutoLight.cginc"
			float4 _Color; sampler2D _Texture; float4 _Texture_ST; float _OpacityPower, _EmitPower, _Spec, _Gloss, _DiffAmbLight, _Speed, _Amplitude, _WaveLength;
			float4 sway(float4 v) { float x = mul(unity_ObjectToWorld, v).x; v.xyz += sin(x * _WaveLength + _Speed * _Time.y) * _Amplitude; return v; }
			void edge(float a, float3 w) { float3 f = cross(normalize(ddx(w)), normalize(ddy(w))); clip(a * _OpacityPower * abs(dot(normalize(_WorldSpaceCameraPos - w), f)) - 0.5); }
			float p5(float x) { float y = x * x; return y * y * x; }
			struct v2f { V2F_SHADOW_CASTER; float2 uv : TEXCOORD1; float3 w : TEXCOORD2; };
			v2f vert(appdata_base v) { v2f o; UNITY_INITIALIZE_OUTPUT(v2f, o); v.vertex = sway(v.vertex); o.uv = v.texcoord.xy; o.w = mul(unity_ObjectToWorld, v.vertex).xyz; TRANSFER_SHADOW_CASTER_NOPOS(o, o.pos) return o; }
			float4 frag(v2f i) : SV_Target { float4 t = tex2D(_Texture, TRANSFORM_TEX(i.uv, _Texture)); edge(t.a, i.w); SHADOW_CASTER_FRAGMENT(i) }
			ENDCG
		}
	}
	Fallback Off
}
