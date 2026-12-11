# ストームライン → ファイナルサークル：世界の見た目（写実寄り）への書き換え その1
import re, sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()

def R(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        raise SystemExit(f'found {n} (want {cnt}): {old[:90]!r}')
    s = s.replace(old, new)

def RX(pat, new, flags=re.S):
    global s
    s2, n = re.subn(pat, lambda m: new, s, count=1, flags=flags)
    if n != 1: raise SystemExit('regex miss: ' + pat[:80])
    s = s2

def CUT(start, end, new):
    """start〜end（endを含む）を置き換え"""
    global s
    i = s.index(start); j = s.index(end, i) + len(end)
    s = s[:i] + new + s[j:]

# ---------- 名前・見た目の基本 ----------
R('content="#0b1830"', 'content="#16191b"')
R('<meta name="apple-mobile-web-app-title" content="ストームライン">', '<meta name="apple-mobile-web-app-title" content="ファイナルサークル">')
R('<title>ストームライン</title>', '<title>ファイナルサークル</title>')
RX(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="ブラウザで遊べるPUBG風のリアル寄りバトルロイヤルFPS/TPSの試作。無料のMixamoキャラクターとCC0の銃モデル、コードで作った写実寄りのテクスチャで島を作り、ボットと撃ち合って縮むブルーゾーンの中で最後の一人を目指す。Vキーで一人称と三人称を切り替えられる。">')
R('family=Dela+Gothic+One&family=Rubik:wght@500;700;800', 'family=Oswald:wght@400;500;600;700&family=Noto+Sans+JP:wght@500;700')
CUT('/* VOICE:', '中央に照準 */', '''/* VOICE: 霞のかかった島で生き残る、緊張感のあるリアル寄りバトロワ
   IDEA: 試合前ロビーと試合中HUD。HUDは細く控えめにして景色と銃を主役にする
   PICTURE: 全画面の3D島（写実寄りの家・木・岩・青いブルーゾーン）
   COLOUR+TYPE: 霞#aebccb 草#4a6228 ブルーゾーン#2f6bff アクセント橙#f2b13a / Oswald + Noto Sans JP
   LAYOUT: 全画面キャンバス、四隅にHUD、中央に照準 */''')
R('--y:#ffd23f;--p:#9b4dff;--b:#3fa9ff;--g:#45e07a;--r:#ff4d5e;--ink:#fff;--pan:rgba(10,20,40,.55)',
  '--y:#f2b13a;--p:#2f6bff;--b:#9fb4c6;--g:#cfd8dc;--r:#e5483b;--ink:#f1f1ee;--pan:rgba(14,16,18,.55)')
R('background:#0b1830;color:var(--ink);font:600 15px/1.3 Rubik,"Hiragino Sans"', 'background:#16191b;color:var(--ink);font:500 15px/1.3 Oswald,"Noto Sans JP","Hiragino Sans"')
s = s.replace('Rubik', 'Oswald')
R('h1{font-family:"Dela Gothic One",sans-serif;font-weight:400;', 'h1{font-family:Oswald,"Noto Sans JP",sans-serif;font-weight:700;letter-spacing:.06em;')
R('text-shadow:0 4px 0 var(--p),0 10px 28px rgba(0,0,0,.45)', 'text-shadow:0 3px 20px rgba(0,0,0,.65)')
R('font-family:"Dela Gothic One",sans-serif;font-size:22px;box-shadow:0 5px 0 #c99a00', 'font-family:Oswald,"Noto Sans JP",sans-serif;font-weight:700;letter-spacing:.08em;font-size:22px;box-shadow:0 4px 0 #9a6a14')
R('.ov{position:fixed;inset:0;display:grid;place-items:center;padding:16px;background:linear-gradient(180deg,rgba(20,40,90,.15),rgba(8,12,36,.78))',
  '.ov{position:fixed;inset:0;display:grid;place-items:center;padding:16px;background:linear-gradient(180deg,rgba(10,12,14,.2),rgba(8,10,12,.84))')
R('.bar.sh i{background:linear-gradient(#8fd2ff,#2a8cf0)}', '.bar.sh i{background:linear-gradient(#c3d0da,#8299ab)}')
R('.bar.hp i{background:linear-gradient(#8cf5a5,#2fbf5a)}', '.bar.hp i{background:linear-gradient(#ffffff,#d8d8d2)}.bar.hp span{color:#15181a;text-shadow:none}.bar.hp.low i{background:linear-gradient(#ff8a7a,#d8382a)}')
R('transform:skewX(-12deg)', 'transform:none')
R('transform:skewX(12deg)', 'transform:none')
R('#stormV{inset:0;background:rgba(140,60,255,.24)', '#stormV{inset:0;background:rgba(40,100,255,.22)')
R('.dn{position:absolute;', '.dn{display:none!important;position:absolute;')
R('#stat{margin-top:6px;font-size:14px}', '#stat{margin-top:6px;font-size:14px;letter-spacing:.03em}')
R('#stormT{font-size:13px;color:#e6d4ff;', '#stormT{font-size:13px;color:#cfe0ff;')
R('#mm{width:150px;height:150px;border-radius:14px;border:3px solid rgba(255,255,255,.85);', '#mm{width:150px;height:150px;border-radius:4px;border:2px solid rgba(255,255,255,.7);')
R('.slot{width:92px;height:60px;border-radius:9px;', '.slot{width:92px;height:60px;border-radius:3px;')
R('.slot.on{border-color:var(--y);background:rgba(255,210,63,.22)', '.slot.on{border-color:rgba(255,255,255,.85);background:rgba(255,255,255,.12)')

# ---------- メニュー ----------
R('<h1>ストームライン</h1>', '<h1>ファイナルサークル</h1>')
RX(r'<p class="sub">v2\.0[^<]*</p>', '<p class="sub">v0.1 リアル寄りのバトロワ・FPS／TPS切り替え</p>')
R('<div class="opt"><div>キャラモデル<small>仮モデルは軽さの比較用</small></div><div class="seg" id="sMd"></div></div>',
  '<div class="opt"><div>視点<small>Vキー（スマホは「視点」ボタン）で試合中も切り替え</small></div><div class="seg" id="sVw"></div></div>\n <div class="opt"><div>キャラモデル<small>仮モデルは軽さの比較用</small></div><div class="seg" id="sMd"></div></div>')
RX(r'<p class="help"><b>PC</b>.*?</p>\s*<p class="help">ボットの強さは.*?</p>\s*<p class="cred">.*?</p>',
   '<p class="help"><b>PC</b> クリックで視点固定 ・ WASD 移動 ・ Shift ダッシュ ・ Space ジャンプ ・ C しゃがむ（ダッシュ中ならスライディング）・ 左クリック 射撃 ・ 右クリック ADS（照準器を覗く）・ R リロード ・ <b>V 一人称／三人称の切り替え</b> ・ E 落ちている銃に持ち替え（銃は1本だけ）・ 1〜3 回復（撃つと中断）・ Esc 一時停止<br><b>スマホ</b> 左側ドラッグで移動・右側ドラッグで視点・ボタンで射撃やADS</p>\n <p class="help">ブルーゾーン（青い壁）の外にいると体力が減る。安全地帯（白い円）の中へ移動しながら、最後の一人を目指す。</p>\n <p class="cred">キャラ：Mixamo「Vanguard」（three.js サンプル同梱の Soldier）・アニメ：Mixamo ライフル系7種・銃：Quaternius「Ultimate Gun Pack」（CC0）・空：three.js Sky（MIT）・地面や建物のテクスチャ：コードで生成</p>')

# ---------- スマホの視点ボタン ----------
R('#bSwap{right:26px;bottom:232px;', '#bView{right:200px;bottom:96px;width:58px;height:58px;font-size:12px}\n#bView.on{background:rgba(242,177,58,.6);color:#1a1300}\n#bSwap{right:26px;bottom:232px;')
R('<button class="tb" id="bRel">リロード</button>', '<button class="tb" id="bRel">リロード</button><button class="tb" id="bView">視点</button>')

# ---------- three.js の空 ----------
R('<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/utils/SkeletonUtils.js"></script>',
  '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/utils/SkeletonUtils.js"></script>\n<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/objects/Sky.js"></script>')

# ---------- 設定 ----------
R("let S={bots:15,q:'mid',sh:1,md:1,pf:0,fs:1};", "let S={bots:15,q:'mid',sh:1,md:1,pf:0,fs:1,view:'tps'};")
s = s.replace("localStorage.getItem('stormline')", "localStorage.getItem('finalcircle')").replace("localStorage.setItem('stormline'", "localStorage.setItem('finalcircle'")

# ---------- レンダラ・光・霞 ----------
R('ren.outputEncoding=T.sRGBEncoding;\n', 'ren.outputEncoding=T.sRGBEncoding;\n/* 写実寄り：映画のようなトーンマップ（明るい所を白飛びさせずに丸める） */\nren.toneMapping=T.ACESFilmicToneMapping;ren.toneMappingExposure=.92;\n')
R('const scene=new T.Scene(),SKY=0xbfe4f7;\nscene.background=new T.Color(SKY);scene.fog=new T.Fog(SKY,140,460);',
  'const scene=new T.Scene(),SKY=0xaebccb;\n/* 霞：遠くほど空の色に溶ける（指数の2乗で、近くはくっきり・遠くは急に霞む） */\nscene.background=new T.Color(SKY);scene.fog=new T.FogExp2(SKY,.0032);')
R('const hemi=new T.HemisphereLight(0xcfe8ff,0x6f8550,.85);', 'const hemi=new T.HemisphereLight(0xc4d4e4,0x5b5544,.6);')
R('const sun=new T.DirectionalLight(0xffe7bf,1.9);', 'const sun=new T.DirectionalLight(0xfff0dc,2.6);')
R("cam.far=S.q==='low'?340:560;scene.fog.far=S.q==='low'?320:540;",
  "cam.far=S.q==='low'?340:560;scene.fog.density=S.q==='low'?.0052:.0032;\n  {const ms=S.q==='high'?2048:1024;if(sun.shadow.mapSize.x!==ms){sun.shadow.mapSize.set(ms,ms);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null;}}}")

# ---------- テクスチャ：写真風の画像（tools/gen_tex.py で生成）を読み込む ----------
CUT('const TX={\n', "return g3(c);})};\n", '''const TL=new T.TextureLoader(),ANI=Math.min(8,ren.capabilities.getMaxAnisotropy());
function ldTex(n,lin){const t=TL.load('tex/'+n);t.wrapS=t.wrapT=T.RepeatWrapping;t.encoding=lin?T.LinearEncoding:T.sRGBEncoding;t.anisotropy=ANI;return t;}
const TX={};
['plaster','wood','crate','shingle','concrete','corr','stone','asphalt','paving','sandbag','soil','metal','bark','roofm','brick','grass','dirt','rock','sand','camo'].forEach(k=>TX[k]=ldTex(k+'.jpg'));
['grass_n','dirt_n','rock_n','water_n','corr_n','macro'].forEach(k=>TX[k]=ldTex(k+'.jpg',1));
TX.leaves=ldTex('leaves.png');TX.pine=ldTex('pine.png');TX.leaf=TX.grass;TX.plain=pxTex(4,()=>[255,255,255]);
''')

# ---------- 空：大気の散乱で色が決まる空（three.js Sky）＋薄い雲 ----------
R("const SKYD=(()=>{", '''/* 太陽の向き（影を落とす光と空の太陽をそろえる） */
const SUND=new T.Vector3(50,90,35).normalize();
const skyU=u=>{u.turbidity.value=7;u.rayleigh.value=1.5;u.mieCoefficient.value=.006;u.mieDirectionalG.value=.82;u.sunPosition.value.copy(SUND);};
const SKYM=new T.Sky();SKYM.scale.setScalar(1000);skyU(SKYM.material.uniforms);SKYM.renderOrder=-11;SKYM.frustumCulled=false;scene.add(SKYM);
/* 空から周りの光（映り込み）を作る：銃の金属やキャラの装備に空が映る */
{const pm=new T.PMREMGenerator(ren),ss=new T.Scene(),s2=new T.Sky();s2.scale.setScalar(100);skyU(s2.material.uniforms);ss.add(s2);
 scene.environment=pm.fromScene(ss).texture;pm.dispose();}
const SKYD=(()=>{''')
R(" const m=new T.ShaderMaterial({uniforms:{top:{value:new T.Color(0x3d8be6)},hor:{value:new T.Color(SKY)},sunC:{value:new T.Color(0xfff2d6)},sunD:{value:new T.Vector3(.45,.75,.35).normalize()},cl:{value:t},tm:{value:0}},",
  " const m=new T.ShaderMaterial({uniforms:{sunD:{value:SUND},cl:{value:t},tm:{value:0}},")
RX(r"fragmentShader:`uniform vec3 top,hor,sunC,sunD;uniform sampler2D cl;uniform float tm;varying vec3 vD;.*?`,side:T\.BackSide,depthWrite:false,fog:false\}\);",
   '''fragmentShader:`uniform vec3 sunD;uniform sampler2D cl;uniform float tm;varying vec3 vD;
   void main(){vec3 d=normalize(vD);float h=d.y;float v=h/.42;if(h<=0.||v>=1.)discard;
    vec4 k=texture2D(cl,vec2(atan(d.z,d.x)/6.2832+.5+tm,v));float s=max(dot(d,sunD),0.);
    vec3 c=k.rgb*vec3(.93,.94,.97)*(1.05+pow(s,5.)*.5);gl_FragColor=vec4(c,k.a*.78*smoothstep(0.,.07,h));
    #include <tonemapping_fragment>
    #include <encodings_fragment>
   }`,side:T.BackSide,depthWrite:false,transparent:true,fog:false});''')
R("const s=new T.Mesh(new T.SphereGeometry(1,32,16),m);s.renderOrder=-10;", "const s=new T.Mesh(new T.SphereGeometry(1,32,16),m);s.renderOrder=-9;")

# ---------- 色：建物・小物の派手な色を、くすんだ現実の色に置き換える ----------
R("const MATK=new Map();{const S=(k,a)=>a.forEach(c=>MATK.set(c,k));\n S('plaster',[0xf2e6d0,0xd9c3a5,0xbfd8e8,0xf0c9b8,0xd6e8c4,0xd5d0c5,0xc7a17a]);",
  "const MATK=new Map();{const S=(k,a)=>a.forEach(c=>MATK.set(c,k));\n  S('plaster',[0xf2e6d0,0xbfd8e8,0xf0c9b8,0xd6e8c4,0xd5d0c5]);S('brick',[0xd9c3a5,0xc7a17a,0xa65d48]);")
R("S('stone',[0xc7ae7e,0xb39a6a,0xa58f60,0xd9c9a0,0xa65d48,0x9c968c]);", "S('stone',[0xc7ae7e,0xb39a6a,0xa58f60,0xd9c9a0,0x9c968c]);")
R("const roofs=[],gables=[],cars=[];", '''const roofs=[],gables=[],cars=[];
/* 元の色（明るいトゥーン調）→ 写実寄りの色。表にない色は彩度を半分・少し暗くする */
const RMAP=new Map([
 [0xf2e6d0,0xcfc7b4],[0xbfd8e8,0xa3adae],[0xf0c9b8,0xbda394],[0xd6e8c4,0xadb39a],[0xd5d0c5,0xbdb8ac],[0xd9c3a5,0xe2d8d0],[0xc7a17a,0xcdbdb2],[0xa65d48,0xd0c4bc],
 [0xc0503a,0x7d5444],[0x4a6fa5,0x55606a],[0x6a4a3a,0x5e4c40],[0x2f8f7a,0x5a6656],[0x5a2a20,0x4e3430],[0x3e4a55,0x4a5056],[0x3d5566,0x4c565e],[0x4a3020,0x4e3e32],[0x4a5560,0x50575c],
 [0xb03a2e,0x8a4034],[0x8b5a2b,0x9a8068],[0x8b6a43,0x9a8670],[0x5a4630,0x6e5e4e],[0x7a5233,0x80705e],[0x6b4a2b,0x766652],[0x5a3f28,0x665444],[0x2f6e31,0x4c5a3e],
 [0xb5793a,0xe8dcc8],[0xa86d33,0xd8c8b0],[0xc9a86a,0xc8baa0],
 [0xbdb8ad,0xbab6ae],[0xb0aca2,0xaeaba4],[0x9b9a95,0x9c9b97],[0xb9b5ab,0xb6b2aa],[0xd9dde1,0xc8cac8],[0xc9ccd1,0xbfc1c2],[0xd4d6da,0xc6c8c8],
 [0x9aa3ad,0x8e9398],[0x55606a,0x52585e],[0x6b7d8c,0x646c72],[0xf2b705,0xb89a3c],[0xe0a800,0xa88c38],[0x7d8790,0x777d82],
 [0x8d99a6,0x8c9298],[0x6b8fa3,0x6c7c86],[0xc0392b,0x8c463a],[0x2e86c1,0x46687e],[0x27ae60,0x4e6c4c],[0xe67e22,0x9c7442],[0x7f8c8d,0x7c8282],[0x8e44ad,0x5e5266],
 [0x4a4d52,0xdcdcdc],[0xc9c6bd,0xd4d0c8],[0xa3a7a8,0xbfc2c2],[0xcdbb8f,0xc4b89c],[0x8a5a32,0xe0d0c0],[0x8a6a45,0xd8c8b0],[0x3f8f3a,0x5a7044],
 [0xf4efe6,0xd6d2ca],[0x7d5a3c,0x5e4c3e],[0x3b4652,0x3c4248],[0xe0b84a,0xbaa468],[0x5fae3a,0x5e7c3c],[0xd9b43a,0xab9a52],[0x4f9e3a,0x4e6c36],[0x3e8e41,0x46603c],
 [0xf5f5f0,0xd6d6d0],[0xd64541,0x8e4038],[0x7fd3ff,0x56747e],[0xffe9a8,0xe8e0c0],[0xffffff,0xd8d8d2],[0xffe14a,0xd8c870],[0xff8fb8,0xc4a0aa],[0xc9a2ff,0xa89cbc]]);
const _hsl={};
function RCOL(h){const m=RMAP.get(h);if(m!=null)return tmpC.setHex(m);tmpC.setHex(h);tmpC.getHSL(_hsl);return tmpC.setHSL(_hsl.h,_hsl.s*.5,_hsl.l*.88);}
const clamp01=v=>v<0?0:v>1?1:v;''')
R("m.setMatrixAt(i,tmpO.matrix);m.setColorAt(i,tmpC.setHex(e[7]));});\n m.castShadow=shadow;", "m.setMatrixAt(i,tmpO.matrix);m.setColorAt(i,RCOL(e[7]));});\n m.castShadow=shadow;")
R("m.setMatrixAt(i,tmpO.matrix);m.setColorAt(i,tmpC.setHex(c[4]));});", "m.setMatrixAt(i,tmpO.matrix);m.setColorAt(i,RCOL(c[4]));});")
R("['paving',{sc:.5,bev:0,ao:0}],['sandbag',{sc:1.1}],['soil',{sc:.33,bev:0,ao:0}],['metal',{sc:.5}],['leaf',{sc:.6,bev:0}],['plain',{}],['roofm',{sc:.25,ao:0}],['trim',{bev:.1,ao:.4}]]",
  "['paving',{sc:.5,bev:0,ao:0}],['sandbag',{sc:1.1}],['soil',{sc:.33,bev:0,ao:0}],['metal',{sc:.5}],['leaf',{sc:.6,bev:0}],['plain',{}],['roofm',{sc:.25,ao:0}],['trim',{bev:.1,ao:.4}],['brick',{sc:.9,bev:.06}]]")
# 面取り風の明るさは控えめに（写実では角が白く光らない）
R("const U={uSc:{value:o.sc||1},uBev:{value:o.bev==null?.16:o.bev},uAO:{value:o.ao==null?1:o.ao}};",
  "const U={uSc:{value:o.sc||1},uBev:{value:o.bev==null?.07:o.bev*.5},uAO:{value:o.ao==null?1:o.ao}};")

# ---------- 地名（現実っぽい名前）と地面の色 ----------
RX(r"const REG=\[null,.*?\];\n",
 "const REG=[null,{n:'ドレヴニ遺跡',x:-70,z:205,c:0x6e7848,mc:'#6e7848',t:0xeae6cc},{n:'ベリョーザ農場',x:-222,z:-30,c:0x7c7e4a,mc:'#7c7e4a',t:0xf4ecd0},{n:'レスノイの森',x:265,z:-40,c:0x4c6036,mc:'#4c6036',t:0xc4ceb2},\n  {n:'ミロフ市街',x:28,z:-86,c:0x687244,mc:'#687244',t:0xe2e2cc},{n:'セヴェル港',x:-30,z:-205,c:0x6a744e,mc:'#6a744e',t:0xe6e4d2},{n:'ザヴォド工場',x:144,z:64,c:0x76765e,mc:'#76765e',t:0xe8e2cc}];\n")
RX(r"const ZONES=\[\{n:'のどか農場'.*?res:30\}\];",
 "const ZONES=[{n:'ベリョーザ農場',x:-222,z:-109,r:64,gc:0x9cc24a,mc:'#8a8656'},{n:'ザヴォド工場',x:144,z:24,r:64,rect:[60,50],gc:0x9b9a95,mc:'#8e8d88'},\n  {n:'ミロフ市街',x:28,z:-86,r:66,gc:0x78c05a,mc:'#7d8460'},{n:'セヴェル港',x:HX,z:HZ,r:50,gc:0xa3a7a8,mc:'#9a9e9f'},\n  {n:'ドレヴニ遺跡',x:-70,z:150,r:56,gc:0xd8c9a3,mc:'#b3a88c'},{n:'レスノイ製材所',x:205,z:-118,r:56,gc:0x4f8f3a,mc:'#4c5e38',res:30}];\nZONES.forEach((Z,i)=>Z.dirt=[.4,.85,.25,.75,.7,.75][i]);")
R("(Z.n==='しおかぜ港'||Z.n==='いにしえ遺跡')", "(Z.n==='セヴェル港'||Z.n==='ドレヴニ遺跡')")

# ---------- 地形：草・土・岩・砂を混ぜて描く（土は道と町、岩は急な斜面、砂は海岸） ----------
CUT("{const g=new T.PlaneGeometry(900,900,190,190);", "VZ.water=TX.water;}", '''{const g=new T.PlaneGeometry(900,900,190,190);g.rotateX(-Math.PI/2);const p=g.attributes.position,uv=g.attributes.uv,cols=[],spl=[];
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);p.setY(i,H(x,z));uv.setXY(i,x/4,z/4);}
 g.computeVertexNormals();const nm=g.attributes.normal;
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);let dirt=0;
  let inZ=null;for(const Z of ZONES){if(Z.rect?(Math.abs(x-Z.x)<Z.rect[0]+2&&Math.abs(z-Z.z)<Z.rect[1]+2):Math.hypot(x-Z.x,z-Z.z)<Z.r+6){inZ=Z;break;}}
  const rg=regAt(x,z);
  if(inZ)dirt=inZ.dirt;else if(rg){const q=[regAt(x+3,z),regAt(x-3,z),regAt(x,z+3),regAt(x,z-3)];if(q.some(v=>v&&v!==rg))dirt=1; /* 地域の境目は土の道 */}
  dirt=Math.max(dirt,clamp01((NZ.fbm(x*.02+50,z*.02+50,1e4,3)-.66)*4)*.7);
  const rock=clamp01((1-nm.getY(i)-.1)*6),cd=coastD(x,z),sand=clamp01((10-cd)/4);
  tmpC.setHex(rg?REG[rg].t:0xe6e2cc);if(MEAD.some(m=>Math.hypot(x-m.x,z-m.z)<m.r+4)){tmpC.r*=1.04;tmpC.g*=1.1;tmpC.b*=.92;}
  const mn=NZ.fbm(x*.012+50,z*.012+50,1e4,3)-.5;tmpC.multiplyScalar(1+mn*.18);
  cols.push(tmpC.r,tmpC.g,tmpC.b);spl.push(dirt,rock,sand);}
 g.setAttribute('color',new T.Float32BufferAttribute(cols,3));g.setAttribute('aS',new T.Float32BufferAttribute(spl,3));
 const m=new T.MeshPhongMaterial({vertexColors:true,map:TX.grass,normalMap:TX.grass_n,shininess:5,specular:0x0a0a0a});m.normalScale.set(.9,.9);
 m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,{tD:{value:TX.dirt},tR:{value:TX.rock},tS:{value:TX.sand},tM:{value:TX.macro}});
  sh.vertexShader='attribute vec3 aS;varying vec3 vS;varying vec2 vW;\\n'+sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\\nvS=aS;vW=uv;');
  sh.fragmentShader='uniform sampler2D tD,tR,tS,tM;varying vec3 vS;varying vec2 vW;\\n'+sh.fragmentShader.replace('#include <map_fragment>',`
  float mac=texture2D(tM,vW*.031).r,mac2=texture2D(tM,vW*.0067+.37).r;
  vec3 g1=mapTexelToLinear(texture2D(map,vW)).rgb,g2=mapTexelToLinear(texture2D(map,vW*.19+.5)).rgb;
  vec3 gr=mix(g1,g2,.45)*(.74+.5*mac);
  vec3 dt=mapTexelToLinear(texture2D(tD,vW*.8)).rgb,rk=mapTexelToLinear(texture2D(tR,vW*.45)).rgb,sd=mapTexelToLinear(texture2D(tS,vW*1.3)).rgb;
  float wd=clamp(vS.x+(mac2-.5)*.7,0.,1.);
  vec3 c=mix(gr,dt,smoothstep(.32,.68,wd));c=mix(c,rk,smoothstep(.35,.65,vS.y));c=mix(c,sd,smoothstep(.3,.7,vS.z));
  diffuseColor.rgb*=c*(.9+.2*mac2);`);};
 m.customProgramCacheKey=()=>'terrain';
 const tm=new T.Mesh(g,m);tm.receiveShadow=true;scene.add(tm);
 /* 海：暗い青緑。小さな波の法線で太陽がきらきら映る */
 TX.water_n.repeat.set(220,220);
 const wm=new T.MeshPhongMaterial({color:0x1d4652,specular:0x8a98a0,shininess:110,normalMap:TX.water_n,transparent:true,opacity:.92,depthWrite:false});wm.normalScale.set(.3,.3);
 const w=new T.Mesh(new T.PlaneGeometry(3000,3000),wm);w.rotation.x=-Math.PI/2;w.position.y=-.7;w.renderOrder=1;scene.add(w);VZ.water=TX.water_n;}''')

# ---------- 草の房：くすんだ緑 ----------
R("tmpC.setHex(MEAD.some(m=>Math.hypot(x-m.x,z-m.z)<m.r)?0x8fd55a:REG[rg].c);tmpC.offsetHSL((f-.5)*.03,0,(f2-.5)*.06);",
  "tmpC.setHex(MEAD.some(m=>Math.hypot(x-m.x,z-m.z)<m.r)?0x627a34:GRC[rg]);tmpC.offsetHSL((f-.5)*.03,0,(f2-.5)*.05);")
R("function grassUpd(){", "const GRC=[0x56682e,0x5a6a30,0x66703a,0x4a5c2a,0x56682e,0x58682f,0x606a3a];\nfunction grassUpd(){")
R("const t=parts[i*3+1]>.1?1:0;c.push(.55+.6*t,.62+.55*t,.5+.4*t);", "const t=parts[i*3+1]>.1?1:0;c.push(.45+.55*t,.5+.55*t,.42+.4*t);")

# ---------- 木：葉っぱの画像を貼った板を重ねる（すき間から光が抜ける） ----------
CUT(" const n3=(x,y,z,s)=>", "inst(rockG,rocks,true,boxMat(TX.concrete,{bev:0,ao:.6,vc:true,sc:.5}));}", '''  const n3=(x,y,z,s)=>Math.sin(x*1.7*s+y*.9)*Math.cos(z*1.3*s-y*1.1)+.5*Math.sin(x*3.1*s+z*2.3*s+y*2.7);
  /* 板（四角）を集めて1つの形にする。法線は木全体の中心から外向き（板でも丸い木のように光が当たる） */
  const cards=(list,ctr)=>{const P=[],N=[],U=[],C=[],I=[];for(const q of list){const b=P.length/3;
    for(let k=0;k<4;k++){const v=q.v[k];P.push(v.x,v.y,v.z);const n=tmpV.copy(v).sub(ctr).normalize().lerp(q.n,.35).normalize();N.push(n.x,n.y,n.z);U.push(q.uv[k*2],q.uv[k*2+1]);
     const sh=q.c!=null?q.c:clamp01(.45+.6*(v.y-ctr.y+1.6)/3.4);C.push(sh,sh*1.02,sh*.94);}I.push(b,b+1,b+2,b,b+2,b+3);}
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.setIndex(I);return g;};
  /* 広葉樹の葉：楕円体の中に大きさの違う板を18枚、外向きにばらばらな角度で */
  const crown=seed=>{let s=seed*9301+49297;const r=()=>(s=(s*9301+49297)%233280)/233280;const L=[],ctr=new T.Vector3(0,1.75,0);
   for(let i=0;i<18;i++){const a=r()*6.283,u=r()*2-1,rr=Math.cbrt(r())*.85+.15,c=new T.Vector3(Math.cos(a)*Math.sqrt(1-u*u)*1.9*rr,1.75+u*1.45*rr,Math.sin(a)*Math.sqrt(1-u*u)*1.9*rr);
    const n=c.clone().sub(ctr).add(new T.Vector3(r()-.5,r()-.5,r()-.5).multiplyScalar(1.2)).normalize(),t=new T.Vector3(0,1,0).cross(n);if(t.lengthSq()<.01)t.set(1,0,0);t.normalize();const b2=n.clone().cross(t);
    const sp=r()*6.283,cs=Math.cos(sp),sn=Math.sin(sp),e1=t.clone().multiplyScalar(cs).addScaledVector(b2,sn),e2=t.clone().multiplyScalar(-sn).addScaledVector(b2,cs),h=1.05+r()*.55;
    L.push({n,v:[c.clone().addScaledVector(e1,-h).addScaledVector(e2,-h),c.clone().addScaledVector(e1,h).addScaledVector(e2,-h),c.clone().addScaledVector(e1,h).addScaledVector(e2,h),c.clone().addScaledVector(e1,-h).addScaledVector(e2,h)],uv:[0,0,1,0,1,1,0,1]});}
   return cards(L,ctr);};
  /* 針葉樹：幹から外へ垂れ下がる枝の板を、上ほど短く7段。上から見ても薄くならないよう十字に組む */
  const pineG=(()=>{const L=[],ctr=new T.Vector3(0,1.9,0);const band=b=>{const y0=40+b*95;return[1-(y0+75)/512,1-(y0-35)/512];};
   for(let l=0;l<8;l++){const y=.15+l*.5,rad=2.05*(1-l/8.6)+.3,n=9-Math.floor(l/3);
    for(let k=0;k<n;k++){const a=k/n*6.283+l*.7,dx=Math.cos(a),dz=Math.sin(a),[v0,v1]=band((l+k)%5),dr=rad*.32,hw=.34+.06*(8-l)/8;
     const o=new T.Vector3(dx*.1,y+.25,dz*.1),tp=new T.Vector3(dx*rad,y-dr,dz*rad),side=new T.Vector3(-dz,0,dx).multiplyScalar(hw),up=new T.Vector3(0,hw,0);
     const nr=new T.Vector3(dx,.5,dz).normalize();
     L.push({n:nr,v:[o.clone().sub(up),tp.clone().sub(up),tp.clone().add(up),o.clone().add(up)],uv:[0,v0,1,v0,1,v1,0,v1]});
     L.push({n:nr,v:[o.clone().sub(side),tp.clone().sub(side),tp.clone().add(side),o.clone().add(side)],uv:[0,v0,1,v0,1,v1,0,v1]});}}
   for(let k=0;k<3;k++){const a=k*1.047,dx=Math.cos(a)*.45,dz=Math.sin(a)*.45,[v0,v1]=band(k);L.push({n:new T.Vector3(dx,0,dz).normalize(),v:[new T.Vector3(-dx,3.9,-dz),new T.Vector3(-dx,4.9,-dz),new T.Vector3(dx,4.9,dz),new T.Vector3(dx,3.9,dz)],uv:[0,v0,0,v1,1,v1,1,v0]});}
   return cards(L,ctr);})();
  /* 岩：でこぼこの球を平たくし、上面にうっすら苔 */
  const rockG=(()=>{const g=new T.IcosahedronGeometry(1,2),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),d=1+.2*n3(x,y,z,1.6)+.07*n3(z*3,x*3,y*3,1);p.setXYZ(i,x*d,Math.max(-.35,y*d),z*d);}
   smooth(g);const n=g.attributes.normal,c=new Float32Array(p.count*3);const a=new T.Color(0xd6d2ca),b=new T.Color(0x8a9468),cc=new T.Color();
   for(let i=0;i<p.count;i++){const t=Math.max(0,Math.min(1,(n.getY(i)-.6)*3))*.6,s=.72+.28*Math.max(0,p.getY(i));cc.copy(a).lerp(b,t).multiplyScalar(s);c[i*3]=cc.r;c[i*3+1]=cc.g;c[i*3+2]=cc.b;}
   g.setAttribute('color',new T.BufferAttribute(c,3));return g;})();
  const tg=new T.CylinderGeometry(.11,.19,1,9,3);{const p=tg.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i),f=y<-.4?1.3:1;p.setX(i,p.getX(i)*f+Math.sin(y*3)*.02);p.setZ(i,p.getZ(i)*f);}tg.computeVertexNormals();}tg.translate(0,.5,0);
  /* 葉の材質：透明な所は描かない（alphaTest）。影も葉の形で落とす。風でゆれる */
  const leafMat=map=>{const m=new T.MeshLambertMaterial({map,alphaTest:.42,side:T.DoubleSide,vertexColors:true});
   m.onBeforeCompile=sh=>{sh.uniforms.uT=VZ.t;sh.vertexShader='uniform float uT;\\n'+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
#ifdef USE_INSTANCING
 {vec3 ip=instanceMatrix[3].xyz;float w=max(position.y-.6,0.)*.035;transformed.x+=sin(uT*1.6+ip.x*.13+ip.z*.07+position.y)*w;transformed.z+=cos(uT*1.25+ip.z*.11+position.x)*w*.8;}
#endif`);};m.customProgramCacheKey=()=>'leaf';return m;};
  const leafDepth=map=>new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map,alphaTest:.42,side:T.DoubleSide});
  for(const e of crownA.concat(crownB))e[7]=[0xe2e8d4,0xd2dac4,0xf0eedc][(e[0]*7|0)%3&3]||0xe2e8d4;for(const e of pines)e[7]=[0xd0dac8,0xc4ceba,0xdadecc][(e[2]*5|0)%3&3]||0xd0dac8;
  inst(tg,trunk,true,boxMat(TX.bark,{bev:0,sc:1.2}));
  const LMA=leafMat(TX.leaves),LMP=leafMat(TX.pine);
  for(const[geo,list,mat,map]of[[crown(1),crownA,LMA,TX.leaves],[crown(7),crownB,LMA,TX.leaves],[pineG,pines,LMP,TX.pine]]){const im=inst(geo,list,true,mat);if(im){im.customDepthMaterial=leafDepth(map);}}
  inst(rockG,rocks,true,boxMat(TX.rock,{bev:0,ao:.6,vc:true,sc:.35}));}''')

# 木の色（インスタンス色）は上で置き換えるので、元の明るい色指定はそのままでよい。RCOL は通すが白っぽい色は表にある
open(P, 'w', encoding='utf-8').write(s)
print('patch1 ok', len(s))
