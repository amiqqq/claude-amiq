# ファイナルサークル その7：グラボ向けの「ウルトラ」画質（物理ベースの建物、柔らかい高解像度の影、ブルーム・色調補正、遠くまで見える、草と木を増やす）
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def R(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: raise SystemExit(f'found {n} (want {cnt}): {old[:100]!r}')
    s = s.replace(old, new)

# 後処理（ブルームなど）の three.js 部品
R('<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/objects/Sky.js"></script>',
  '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/objects/Sky.js"></script>\n'
  + '\n'.join(f'<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/{p}"></script>' for p in
              ['shaders/CopyShader.js', 'shaders/LuminosityHighPassShader.js', 'postprocessing/EffectComposer.js', 'postprocessing/RenderPass.js', 'postprocessing/ShaderPass.js', 'postprocessing/UnrealBloomPass.js']))
# ウルトラかどうかは読み込み時に決める（材質の作り方が変わるので、切り替えたら読み直す）
R("const STG=S.stage==='city'?'city':'island',CITY_ON=STG==='city';",
  "const STG=S.stage==='city'?'city':'island',CITY_ON=STG==='city';\n/* ウルトラ画質（グラボ向け）：建物も物理ベースの材質、柔らかい4096の影、ブルームと色調補正、遠くまで描く、草と木を増やす */\nconst ULTRA=S.q==='ultra';")
R("ren.shadowMap.enabled=true;", "ren.shadowMap.enabled=true;if(ULTRA)ren.shadowMap.type=T.PCFSoftShadowMap;")
R("Object.assign(sun.shadow.camera,{left:-55,right:55,top:55,bottom:-55,near:5,far:260});",
  "{const sr=ULTRA?95:55;Object.assign(sun.shadow.camera,{left:-sr,right:sr,top:sr,bottom:-sr,near:5,far:300});}if(ULTRA){sun.shadow.bias=-.00025;sun.shadow.normalBias=.02;sun.shadow.radius=2.5;}")
# 建物・小物：ウルトラでは物理ベース（空の映り込みと柔らかい陰影）。金属・波板は少し金属感
R("function boxMat(map,o){o=o||{};const m=new T.MeshLambertMaterial({map,vertexColors:!!o.vc});",
  "function boxMat(map,o){o=o||{};const mk=map===TX.metal||map===TX.corr;const m=ULTRA?new T.MeshStandardMaterial({map,vertexColors:!!o.vc,roughness:mk?.6:.95,metalness:mk?.3:0,envMapIntensity:.32}):new T.MeshLambertMaterial({map,vertexColors:!!o.vc});")
R("m.customProgramCacheKey=()=>'box'+(o.mode||0)+(o.vc?'v':'')+(o.wind?'w':'');return m;}", "m.customProgramCacheKey=()=>'box'+(o.mode||0)+(o.vc?'v':'')+(o.wind?'w':'')+(ULTRA?'u':'');return m;}")
R("const TL=new T.TextureLoader(),ANI=Math.min(4,ren.capabilities.getMaxAnisotropy());", "const TL=new T.TextureLoader(),ANI=Math.min(ULTRA?16:4,ren.capabilities.getMaxAnisotropy());")
# 草：ウルトラは半径42m・最大14000房
R("const N=6000,m=new T.MeshLambertMaterial({vertexColors:true});", "const N=ULTRA?14000:6000,m=new T.MeshLambertMaterial({vertexColors:true});")
R("GRS.max=S.q==='high'?6000:3200;", "GRS.max=ULTRA?14000:S.q==='high'?6000:3200;")
R("const R=S.q==='high'?32:27,st=S.q==='high'?.9:1.05,im=GRS.im;", "const R=ULTRA?42:S.q==='high'?32:27,st=ULTRA?.72:S.q==='high'?.9:1.05,im=GRS.im;")
# 木と岩を増やす
R("for(let i=0;i<(CITY_ON?70:900);i++){const s=i<420?", "for(let i=0;i<(CITY_ON?70:ULTRA?1300:900);i++){const s=i<(ULTRA?600:420)?")
# キャラ：遠くまで細かいモデル、遠くまで表示
R("if(!a.isP){g.visible=cd<230;", "if(!a.isP){g.visible=cd<(ULTRA?420:230);")
R("const lod=!a.isP&&cd>40;", "const lod=!a.isP&&cd>(ULTRA?110:40);")
# 画質の設定
R("function applyQuality(){const pr={low:.6,mid:.85,high:Math.min(devicePixelRatio||1,1.75)}[S.q]||.85;DR.max=pr;DR.min=Math.min(pr,.6);",
  "function applyQuality(){const pr={low:.6,mid:.85,high:Math.min(devicePixelRatio||1,1.75),ultra:Math.min(devicePixelRatio||1,2)}[S.q]||.85;DR.max=pr;DR.min=ULTRA?Math.min(pr,.85):Math.min(pr,.6);")
R(" cam.far=S.q==='low'?340:560;scene.fog.density=S.q==='low'?.0052:.0032;", " cam.far=S.q==='low'?340:ULTRA?1100:560;scene.fog.density=S.q==='low'?.0052:ULTRA?.0021:.0032;")
R("{const ms=S.q==='high'?2048:1024;", "{const ms=ULTRA?4096:S.q==='high'?2048:1024;")
R("seg('sQ',[['low','低'],['mid','中'],['high','高']],'q');",
  "seg('sQ',[['low','低'],['mid','中'],['high','高'],['ultra','ウルトラ']],'q');$('sQ').addEventListener('click',()=>{if((S.q==='ultra')!==ULTRA){$('ld').textContent='画質を切り替えて読み込み直しています…';setTimeout(()=>location.reload(),50);}});")
R("<div class=\"opt\"><div>画質<small>描画解像度の倍率</small></div>", "<div class=\"opt\"><div>画質<small>ウルトラはグラボ向け（切り替えると読み込み直す）</small></div>")
# 後処理：多重サンプルの画面に描く → ブルーム → 色調補正（コントラスト・彩度・周辺減光・粒子感）→ sRGB に直して画面へ
R("function resize(){ren.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();}",
  """let PP=null;
function resize(){ren.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();if(PP){const pr=ren.getPixelRatio();PP.comp.setSize(innerWidth*pr,innerHeight*pr);PP.gr.uniforms.uRes.value.set(innerWidth*pr,innerHeight*pr);}}
function initPP(){if(!ULTRA||PP||!T.EffectComposer||!T.UnrealBloomPass||!ren.capabilities.isWebGL2)return;try{
 const rt=new T.WebGLMultisampleRenderTarget(innerWidth,innerHeight,{format:T.RGBAFormat,type:T.HalfFloatType});rt.samples=4;
 const comp=new T.EffectComposer(ren,rt);comp.addPass(new T.RenderPass(scene,cam));
 const bl=new T.UnrealBloomPass(new T.Vector2(innerWidth,innerHeight),.22,.45,.86);comp.addPass(bl);
 const gr=new T.ShaderPass({uniforms:{tDiffuse:{value:null},uT:{value:0},uRes:{value:new T.Vector2(innerWidth,innerHeight)}},
  vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform sampler2D tDiffuse;uniform float uT;varying vec2 vUv;
   float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
   void main(){vec3 c=texture2D(tDiffuse,vUv).rgb;
    float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.06);            /* 彩度を少しだけ上げる */
    c=(c-.18)*1.06+.18;c=max(c,0.);                                          /* コントラスト */
    c*=vec3(1.02,1.,.97);                                                     /* わずかに暖かく */
    vec2 d=vUv-.5;c*=1.-dot(d,d)*.55;                                         /* 周辺減光 */
    c=pow(c,vec3(1./2.2));c+=(hash(vUv*1000.+uT)-.5)*.018;                    /* sRGBへ・細かい粒子 */
    gl_FragColor=vec4(c,1.);}`});
 comp.addPass(gr);PP={comp,bl,gr};resize();}catch(e){console.warn('後処理なし',e);PP=null;}}""")
R(" const t1=performance.now();ren.info.reset();ren.render(scene,cam);",
  " const t1=performance.now();ren.info.reset();if(PP&&state!=='menu'){PP.gr.uniforms.uT.value=now%1000;PP.comp.render();}else ren.render(scene,cam);")
R("function startGame(){applyQuality();initAudio();", "function startGame(){applyQuality();initPP();initAudio();")
R("<p class=\"sub\">v0.4 銃16種・市街地ステージ・銃ごとの銃声</p>", "<p class=\"sub\">v0.5 ウルトラ画質（グラボ向け）・銃16種・市街地ステージ</p>")
open(P, 'w', encoding='utf-8').write(s)
print('patch7 ok')
