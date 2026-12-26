Shader "Shader Forge/2dramp" {
	PROPERTIES _AmbientColor _Color _FresnelColor _SpecColor
	SubShader {
		Tags { "RenderType"="Opaque" }
		Cull Back
		CGPROGRAM
		#pragma surface surf Ramp vertex:vert fullforwardshadows addshadow noambient nolightmap
		#pragma target 3.0
		sampler2D _Diffuse; float4 _Diffuse_ST; float4 _Color; sampler2D _NormalMap; float4 _NormalMap_ST; float _NormalIntensity; float _Gloss; float _VExponent; sampler2D _2DRamp; float4 _2DRamp_ST; float _FresnelExponent; float _FresnelIntensity; float4 _FresnelColor; float4 _AmbientColor; float _UseSceneColor;
		struct Input { float2 tc0; float3 viewDir; };
		void vert(inout appdata_full v, out Input o) { UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		// toon light from the original: the ramp picture is read by light (across) and by view angle (up)
		struct Out { fixed3 Albedo; fixed3 Normal; fixed3 Emission; half Specular; fixed Gloss; fixed Alpha; };
		half4 LightingRamp(Out s, half3 L, half3 V, half atten) { float d=dot(s.Normal,L); float u=saturate(d*.5+.5),v=pow(max(saturate(dot(s.Normal,V)*.5+.5),1e-4),exp(_VExponent)); d=max(d,0);
			float3 r=tex2D(_2DRamp,float2(u,v)*_2DRamp_ST.xy+_2DRamp_ST.zw).rgb; float h=pow(max(dot(s.Normal,normalize(L+V)),1e-4),exp2(_Gloss*10+1))*d;
			return half4((s.Albedo*d*r+h*_SpecColor.rgb*r)*_LightColor0.rgb*atten,1); }
		void surf(Input IN, inout Out o) { o.Albedo=tex2D(_Diffuse,PUV(_Diffuse)).rgb*_Color.rgb; float3 n=UnpackNormal(tex2D(_NormalMap,PUV(_NormalMap))); o.Normal=normalize(lerp(float3(0,0,1),n,_NormalIntensity)); o.Alpha=1;
			float f=pow(max(1-max(dot(normalize(IN.viewDir),o.Normal),0),1e-4),exp(_FresnelExponent));
			o.Emission=o.Albedo*lerp(_AmbientColor.rgb,2*UNITY_LIGHTMODEL_AMBIENT.rgb,_UseSceneColor)+f*_FresnelColor.rgb*_FresnelIntensity; }
		ENDCG
	}
	Fallback "Diffuse"
}
