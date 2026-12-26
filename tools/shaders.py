"""Rewrite the extracted placeholder shaders: same name, properties and draw state as the original; new shader code for the web."""
import sys, os, re, glob; sys.path.insert(0, 'C:/RebornRec/web/tools/lib')
import UnityPy
R = 'C:/RebornRec/port2018/'; G = R + 'game/Recroom_Release_Data/'; OUT = R + 'ripped/ExportedProject/Assets/Shader/'
BL = {0:'Zero',1:'One',2:'DstColor',3:'SrcColor',4:'OneMinusDstColor',5:'SrcAlpha',6:'OneMinusSrcColor',7:'DstAlpha',8:'OneMinusDstAlpha',9:'SrcAlphaSaturate',10:'OneMinusSrcAlpha'}
CMP = {1:'Never',2:'Less',3:'Equal',4:'LEqual',5:'Greater',6:'NotEqual',7:'GEqual',8:'Always'}; CULL = {0:'Off',1:'Front',2:'Back'}
orig = {}
for o in UnityPy.load(G + 'globalgamemanagers.assets', *[G + f'sharedassets{i}.assets' for i in range(5) if os.path.exists(G + f'sharedassets{i}.assets')], G + 'resources.assets').objects:
    if o.type.name == 'Shader':
        p = o.read_typetree()['m_ParsedForm']; orig.setdefault(p['m_Name'], p)
def num(v): return f'{v:.6g}'
def props(p):
    out = []; tex = {0:'"white"',}
    for q in p['m_PropInfo']['m_Props']:
        t = q['m_Type']; d = [q.get(f'm_DefValue[{i}]', q['m_DefValue'][i] if 'm_DefValue' in q else 0) for i in range(4)]; f = q['m_Flags']
        a = ''.join('[' + x + '] ' for x in q['m_Attributes']) + ''.join(n for b, n in ((1,'[HideInInspector] '),(2,'[PerRendererData] '),(4,'[NoScaleOffset] '),(8,'[Normal] '),(16,'[HDR] '),(32,'[Gamma] ')) if f & b)
        if t == 0: v = 'Color) = (%s)' % ','.join(map(num, d))
        elif t == 1: v = 'Vector) = (%s)' % ','.join(map(num, d))
        elif t == 2: v = 'Float) = ' + num(d[0])
        elif t == 3: v = f'Range({num(d[1])}, {num(d[2])})) = {num(d[0])}'
        else: v = '%s) = "%s" {}' % ({2:'2D',3:'3D',4:'Cube',5:'2DArray',6:'CubeArray'}.get(q['m_DefTexture']['m_TexDim'], '2D'), q['m_DefTexture']['m_DefaultName'])
        out.append(f'\t\t{a}{q["m_Name"]} ("{q["m_Description"]}", {v}')
    return '\n'.join(out)
LIT = {  # surface body per shader; IN.uv is the first UV set
 'Shader Forge/Props/PBR_Standard': '''float4 d=tex2D(_DecalTex,uv(_DecalTex)); float4 s=tex2D(_SpecTex,uv(_SpecTex)); o.Albedo=lerp(tex2D(_MainTex,uv(_MainTex)).rgb*_Color.rgb,d.rgb*_DecalColor.rgb,d.a*_DecalColor.a);
   o.Specular=s.rgb*_SPECGLOSSMAP.rgb; o.Smoothness=s.a*_Gloss; float3 n=UnpackNormal(tex2D(_NORMALMAP,uv(_NORMALMAP))); o.Normal=normalize(float3(n.xy*_Norm_Mult,n.z)); o.Emission=tex2D(_Emission,uv(_Emission)).rgb*_EmissionColor.rgb*_EmissionScale;''',
 'Standard (No Culling)': 'float4 c=tex2D(_MainTex,uv(_MainTex))*_Color; o.Albedo=c.rgb*(1-_Metallic*0.96); o.Specular=lerp(0.04,c.rgb,_Metallic); o.Smoothness=_Glossiness;',
 'DrawingSurface': 'float4 d=tex2D(_DrawingTex,uv(_DrawingTex)); o.Albedo=lerp(tex2D(_MainTex,uv(_MainTex)).rgb,d.rgb,d.a); o.Specular=0.04; o.Smoothness=0;',
 'LEAF': 'float4 t=tex2D(_Texture,uv(_Texture)); clip(pow(t.a,max(_OpacityPower,0.01))-0.5); o.Albedo=t.rgb*_Color.rgb*_DiffPower; o.Emission=t.rgb*_Color.rgb*(_EmitPower+_DiffAmbLight); o.Specular=_Spec; o.Smoothness=_Gloss;',
 'AVATAR': '''float4 m=tex2D(_MainTex,uv(_MainTex)); float3 c=_Base_Col.rgb; c=lerp(c,_Red_Col.rgb,m.r); c=lerp(c,_Green_Col.rgb,m.g); c=lerp(c,_Blue_Col.rgb,m.b);
   o.Albedo=c; o.Specular=0.04; o.Smoothness=_Gloss*tex2D(_Spec_Tex,uv(_Spec_Tex)).r; float3 n=UnpackNormal(tex2D(_Norm_Tex,uv(_Norm_Tex))); o.Normal=normalize(float3(n.xy*_Norm_Mult,n.z)); o.Emission=tex2D(_Emission_Tex,uv(_Emission_Tex)).rgb*_Emission_Col.rgb; o.Occlusion=lerp(1,m.a,saturate(_AOStrength));''',
}
HOLO = 'float scan=0.5+0.5*sin(i.wpos.y*600+_Time.y*4); float4 t=tex2D(_MainTex,UV(_MainTex)); float big=tex2D(_LargeScanline,float2(0.5,i.wpos.y*0.6-_Time.y*0.12)).r; return float4(t.rgb*_MainColor.rgb+_ScanlineColor.rgb*scan*_ScanlineColor.a*0.15+_LargeScanlineColor.rgb*big*0.15,saturate(t.a*_MainColor.a));'
UNLIT = {
 'Shader Forge/Particles/HolographicBackground': HOLO, 'Shader Forge/Particles/HolographicButton': HOLO,
 'Shader Forge/Lighting/EmitBake': 'return float4(_Emission.rgb*_EmissionPower,_Opacity);',
 'Shader Forge/Clouds': 'return tex2D(_MainTex,UV(_MainTex))*_TintColor*i.color*float4(2,2,2,1);',
 'Shader Forge/Additive': 'float4 t=tex2D(_Texture,UV(_Texture)); return float4(t.rgb*_Color.rgb*i.color.rgb*t.a*i.color.a*2,1);',
 'Shader Forge/DistortAnim': 'float2 u=i.uv*_UV_Scale; float w=tex2D(_Color_Tex,u*0.1+_Time.x*_Distortion).r; float o=saturate(_Opacity); return float4(lerp(_DepthColor.rgb,_SurfaceColor.rgb,w)*o,o);',
 'AG/Mirror': 'float2 s=i.spos.xy/i.spos.w; float4 r=unity_StereoEyeIndex==0?tex2D(_LeftReflectionTex,s):tex2D(_RightReflectionTex,s); return tex2D(_MainTex,UV(_MainTex))*r;',
 'Unlit/PenShader': 'float a=tex2D(_MainTex,UV(_MainTex)).a; return float4(_Color.rgb,a);', 'Unlit/Eraser': 'return 0;', 'UI/Mask': 'return 0;',
 'UI/Grayscale': 'float4 c=tex2D(_MainTex,UV(_MainTex))*i.color*_Color; c.rgb=lerp(c.rgb,dot(c.rgb,float3(.3,.59,.11)),_Grayscale); return c;',
}
def lines(p):
    v = []
    for q in p['m_PropInfo']['m_Props']:
        n, t = q['m_Name'], q['m_Type']
        if t < 2: v.append(f'float4 {n};')
        elif t < 4: v.append(f'float {n};')
        else:
            dim = q['m_DefTexture']['m_TexDim']
            if dim == 4: v.append(f'samplerCUBE {n};')
            elif dim not in (3, 5, 6): v.append(f'sampler2D {n}; float4 {n}_ST;')
    return ' '.join(v)
def state(p):
    s = p['m_SubShaders'][0]; q = [x for x in s['m_Passes'] if 'LIGHTMODE' not in dict(x['m_State']['m_Tags']['tags']) or dict(x['m_State']['m_Tags']['tags'])['LIGHTMODE'] == 'FORWARDBASE'] or s['m_Passes']
    t = q[-1]['m_State'] if len(q) > 1 and not dict(q[0]['m_State']['m_Tags']['tags']) else q[0]['m_State']; b = t['rtBlend0']; pn = {x['m_Name'] for x in p['m_PropInfo']['m_Props']}
    def val(x, m, d):
        n = x.get('name', ''); return f'[{n}]' if n in pn else m.get(int(x['val']), d)
    out = 'Blend %s %s ' % (val(b['srcBlend'], BL, 'One'), val(b['destBlend'], BL, 'Zero')); z = t['zWrite']
    out += 'ZWrite ' + (f"[{z['name']}]" if z.get('name') in pn else 'On' if z['val'] else 'Off') + ' ZTest ' + ('[unity_GUIZTestMode]' if t['zTest']['val'] == 0 and '_StencilComp' in pn else val(t['zTest'], CMP, 'LEqual')) + ' Cull ' + val(t['culling'], CULL, 'Back')
    if b['colMask'].get('name') in pn: out += f" ColorMask [{b['colMask']['name']}]"
    elif int(b['colMask']['val']) != 15: m = int(b['colMask']['val']); out += ' ColorMask ' + (''.join(c for c, k in (('R',8),('G',4),('B',2),('A',1)) if m & k) or '0')
    if '_StencilComp' in pn: out += '\n\t\tStencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }'
    return out, dict(s['m_Tags']['tags']), t
def gen(name, p):
    st, tags, t = state(p); pn = [x['m_Name'] for x in p['m_PropInfo']['m_Props']]; modes = [dict(x['m_State']['m_Tags']['tags']).get('LIGHTMODE') for x in p['m_SubShaders'][0]['m_Passes']]
    fix = {'QUEUE': 'Queue', 'IGNOREPROJECTOR': 'IgnoreProjector'}; tg = ' '.join(f'"{fix.get(k, k)}"="{v}"' for k, v in tags.items())
    body = LIT.get(name); kind = 'custom'
    if not body and '/Leaf' in name and '_Texture' in pn and all(x in pn for x in ('_OpacityPower','_DiffPower','_EmitPower','_DiffAmbLight','_Spec','_Gloss')): body = LIT['LEAF']
    if not body and 'Avatar_RGB_Normal' in name and all(x in pn for x in ('_Base_Col','_Spec_Tex','_Norm_Tex','_Emission_Tex','_AOStrength','_Norm_Mult')): body = LIT['AVATAR']
    opaque = 'Blend One Zero' in st; tex = next((x['m_Name'] for x in p['m_PropInfo']['m_Props'] if x['m_Type'] == 4 and x['m_DefTexture']['m_TexDim'] == 2), None); col = next((x['m_Name'] for x in p['m_PropInfo']['m_Props'] if x['m_Type'] == 0), None)
    simple = (f'tex2D({tex},%s)' if tex else 'float4(1,1,1,1)') + (f'*{col}' if col else '')
    if not body and name not in UNLIT and 'FORWARDADD' in modes and opaque:
        kind = 'auto-lit'; body = 'float4 c=' + simple % f'uv({tex})' if tex else 'float4 c=' + simple; body += '; o.Albedo=c.rgb; o.Specular=0.04; o.Smoothness=0.2;'
        if 'Cutout' in tags.get('RenderType', ''): body += ' clip(c.a-0.5);'
    V = lines(p)
    if body:
        return kind, f'''Tags {{ {tg} }}
		Cull {re.search(r'Cull (.+)', st)[1].split(' ColorMask')[0].split(chr(10))[0]}
		CGPROGRAM
		#pragma surface surf StandardSpecular fullforwardshadows addshadow
		#pragma target 3.0
		{V}
		struct Input {{ float2 tc0; float4 color : COLOR; }};
		#pragma vertex vert
		void vert(inout appdata_full v, out Input o) {{ UNITY_INITIALIZE_OUTPUT(Input,o); o.tc0=v.texcoord.xy; }}
		#define PUV(t) (IN.tc0*t##_ST.xy+t##_ST.zw)
		void surf(Input IN, inout SurfaceOutputStandardSpecular o) {{ {body} }}
		ENDCG'''.replace('surf StandardSpecular fullforwardshadows addshadow', 'surf StandardSpecular vertex:vert fullforwardshadows addshadow').replace('\t\t#pragma vertex vert\n', '')
    frag = UNLIT.get(name)
    if not frag: kind = 'auto-unlit'; frag = 'float4 c=' + (simple % f'UV({tex})' if tex else simple) + '*i.color; ' + ('c.rgb*=c.a; ' if 'Blend One OneMinusSrcAlpha' in st else '') + 'return c;'
    if name.startswith(('AG/3D Text', 'GUI/')) and '_MainTex' in pn and '_Color' in pn: frag = 'float4 c=_Color*i.color; c.a*=tex2D(_MainTex,UV(_MainTex)).a; return c;'
    return kind, f'''Tags {{ {tg} }}
		Pass {{
		{st}
		CGPROGRAM
		#pragma vertex vert
		#pragma fragment frag
		#pragma target 3.0
		#include "UnityCG.cginc"
		{V}
		struct a2v {{ float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; }};
		struct v2f {{ float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 wpos:TEXCOORD1; float4 spos:TEXCOORD2; float4 color:COLOR; }};
		#define UV(t) (i.uv*t##_ST.xy+t##_ST.zw)
		v2f vert(a2v v) {{ v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.wpos=mul(unity_ObjectToWorld,v.vertex).xyz; o.spos=ComputeNonStereoScreenPos(o.pos); o.color=v.color; return o; }}
		float4 frag(v2f i) : SV_Target {{ {frag} }}
		ENDCG
		}}'''
import collections; k = collections.Counter(); skip = []
for f in glob.glob(OUT + '**/*.shader', recursive=True):
    s = open(f, encoding='utf8').read(); m = re.search(r'^Shader "([^"]+)"', s, re.M); p = orig.get(m[1]) if m else None
    if not p or not p['m_SubShaders'] or not p['m_SubShaders'][0]['m_Passes']: skip.append(m[1] if m else f); continue
    try: kind, b = gen(m[1], p)
    except Exception as e: skip.append(f'{m[1]} {type(e).__name__}: {e}'); continue
    fb = p.get('m_FallbackName') or ''
    open(f, 'w', encoding='utf8', newline='\n').write(f'Shader "{m[1]}" {{\n\tProperties {{\n{props(p)}\n\t}}\n\tSubShader {{\n\t\t{b}\n\t}}\n' + (f'\tFallback "{fb}"\n' if fb else '') + '}\n'); k[kind] += 1
print(dict(k), 'skipped', len(skip), skip[:14])
