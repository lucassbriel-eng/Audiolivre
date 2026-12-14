from pathlib import Path
import subprocess
archive=Path("AudioLivre-projeto.zip")
if subprocess.check_output(["git","hash-object",str(archive)], text=True).strip() != "b65dcf205e20255b3d858676c212825ec43b4093":
    raise RuntimeError("Unexpected source archive; verify the base version before applying the patch.")

root=Path("AudioLivre")
main=root/"app/src/main"
def edit(path,pairs):
    text=path.read_text(encoding="utf-8")
    for old,new in pairs:
        if text.count(old)!=1:
            raise RuntimeError(f"Expected exactly one match: {path}: {old[:100]}")
        text=text.replace(old,new,1)
    path.write_text(text,encoding="utf-8")
edit(main/"java/br/com/audiolivre/MainActivity.java",[
('private boolean tv, cursorMode;', 'private boolean tv, cursorMode;\n    private int safePercent=5;'),
('screenHandler.postDelayed(this,2000);','screenHandler.postDelayed(this,3000);'),
('private static final String TV_UA = "Mozilla/5.0 (SMART-TV; Linux; Tizen 6.0) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/3.0 Chrome/76.0.3809.146 TV Safari/537.36";', '''private String tvUa(){
        java.util.regex.Matcher m=java.util.regex.Pattern.compile("Chrome/[0-9.]+").matcher(originalUa);
        String chrome=m.find()?m.group():"Chrome/76.0.3809.146";
        return "Mozilla/5.0 (SMART-TV; Linux; Tizen 6.0) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/3.0 "+chrome+" TV Safari/537.36";
    }
    private void applyTvMargins(){
        if(!tv||browserFrame==null)return;
        LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)browserFrame.getLayoutParams();
        int x=root.getWidth()*safePercent/100,y=root.getHeight()*safePercent/100;
        if(lp.leftMargin!=x||lp.topMargin!=y||lp.rightMargin!=x||lp.bottomMargin!=y){lp.setMargins(x,y,x,y);browserFrame.setLayoutParams(lp);}
    }'''),
('background=getPreferences(MODE_PRIVATE).getBoolean("background",true);','background=getPreferences(MODE_PRIVATE).getBoolean("background",true);\n        safePercent=getPreferences(MODE_PRIVATE).getInt("safePercent",5);'),
('root.setBackgroundColor(Color.rgb(20,28,39));','root.setBackgroundColor(tv?0xff101010:Color.rgb(20,28,39));'),
('if (Build.VERSION.SDK_INT >= 35) root.setOnApplyWindowInsetsListener','if (!tv && Build.VERSION.SDK_INT >= 35) root.setOnApplyWindowInsetsListener'),
('originalUa=s.getUserAgentString();if(tvLayout)s.setUserAgentString(TV_UA);','''originalUa=s.getUserAgentString();if(tvLayout)s.setUserAgentString(tvUa());
        if(tv){s.setUseWideViewPort(true);s.setLoadWithOverviewMode(true);s.setTextZoom(100);s.setSupportZoom(false);web.setInitialScale(0);web.setOverScrollMode(View.OVER_SCROLL_NEVER);web.setHorizontalScrollBarEnabled(false);web.setVerticalScrollBarEnabled(false);}'''),
('path.equals("/pagead/interaction")||path.startsWith("/pagead/")','path.startsWith("/pagead/")||path.equals("/get_midroll_info")'),
('setContentView(root);','setContentView(root);\n        if(tv){root.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,orr,ob)->applyTvMargins());root.post(this::applyTvMargins);}'),
('if(k==android.view.KeyEvent.KEYCODE_MENU){','if(k==android.view.KeyEvent.KEYCODE_SEARCH){if(e.getAction()==android.view.KeyEvent.ACTION_DOWN&&e.getRepeatCount()==0)showSearch();return true;}\n            if(k==android.view.KeyEvent.KEYCODE_MENU){'),
('    private void showTvMenu(){','''    private void showSearch(){
        EditText query=new EditText(this);query.setSingleLine(true);query.setHint("Nome do vídeo ou música");query.setImeOptions(EditorInfo.IME_ACTION_SEARCH);
        Runnable submit=()->{String q=query.getText().toString().trim();if(q.isEmpty())return;
            // The mobile results page is a reliable fallback when TV search is cropped or unsupported.
            tvLayout=false;getPreferences(MODE_PRIVATE).edit().putBoolean("tvLayout",false).apply();web.getSettings().setUserAgentString(originalUa);setCursorMode(true);web.loadUrl("https://m.youtube.com/results?search_query="+Uri.encode(q));};
        android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this).setTitle("Pesquisar no YouTube").setView(query).setPositiveButton("Pesquisar",(d,w)->submit.run()).setNegativeButton("Cancelar",null).create();
        query.setOnEditorActionListener((v,a,e)->{if(a==EditorInfo.IME_ACTION_SEARCH){dialog.dismiss();submit.run();return true;}return false;});dialog.show();query.requestFocus();dialog.getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_VISIBLE);
    }
    private void showTvMenu(){'''),
(' "Fechar aplicativo"};', ' "Ajustar bordas da TV", "Pesquisar (alternativa)", "Fechar aplicativo"};'),
('setUserAgentString(tvLayout?TV_UA:originalUa)','setUserAgentString(tvLayout?tvUa():originalUa)'),
('case 5:disableBackground();finish();break;', '''case 5: new android.app.AlertDialog.Builder(this).setTitle("Margem de segurança").setSingleChoiceItems(new String[]{"Sem margem","3%","5% (recomendado)","8%"},safePercent==0?0:safePercent==3?1:safePercent==8?3:2,(dlg,idx)->{safePercent=new int[]{0,3,5,8}[idx];getPreferences(MODE_PRIVATE).edit().putInt("safePercent",safePercent).apply();applyTvMargins();dlg.dismiss();}).setNegativeButton("Cancelar",null).show();break;
            case 6:showSearch();break;
            case 7:disableBackground();finish();break;''')
])
edit(main/"assets/playback.js",[
("var lastUser=0;","var lastUser=0, lastPromptCheck=0;"),
("    continuePrompt();","    if(!playing && now-lastPromptCheck>=2000){lastPromptCheck=now;continuePrompt();}")
])
edit(root/"app/build.gradle",[("versionCode 4; versionName '0.4'","versionCode 5; versionName '0.5'")])
(main/"assets/filter.js").write_text(Path("updates/filter-v0.5.js").read_text(encoding="utf-8"),encoding="utf-8")
with (root/"README.md").open("a",encoding="utf-8") as f:
    f.write("""
## v0.5 – Fire TV
- Área segura de 5%, ajustável pelo menu (0/3/5/8%).
- Viewport amplo, ajuste automático à área disponível, identificação baseada na versão real do Chromium quando possível.
- Pesquisa alternativa pelo menu, usando os resultados da página móvel com cursor. Para retornar à interface TV, use a opção Interface para TV.
- Bloqueio experimental de metadados de anúncios antes da renderização, máscara visual e silenciamento temporário durante anúncios identificados, restauração do estado de áudio, detecção do botão Pular.
- Filtro acionado por alterações do player, com verificação de segurança periódica; remoção da varredura global de botões.
- Mantém modo escuro, segundo plano por padrão e limite de 4 horas.
- Não garante ausência de anúncios: depende da marcação e do formato de respostas do YouTube. A interface web para TV continua sujeita à compatibilidade do WebView.
- Testes: sintaxe JavaScript e XML, integridade ZIP; compilação e teste físico pendentes.
""")


# v0.6: independent TV viewport settings and lighter player processing.
edit(main/"java/br/com/audiolivre/MainActivity.java",[
('private int safePercent=5;', '''private int safePercent=0;
    private boolean wideTv=false;
    private int tvTextZoom=100;
    private String tvQuality="hd720";
    private View fullVideo;
    private WebChromeClient.CustomViewCallback fullVideoCallback;'''),
('safePercent=getPreferences(MODE_PRIVATE).getInt("safePercent",5);','''safePercent=getPreferences(MODE_PRIVATE).getInt("safePercentV6",0);
        wideTv=getPreferences(MODE_PRIVATE).getBoolean("wideTvV6",false);
        tvTextZoom=getPreferences(MODE_PRIVATE).getInt("tvTextZoomV6",100);
        tvQuality=getPreferences(MODE_PRIVATE).getString("tvQualityV6","hd720");'''),
('if(tv){s.setUseWideViewPort(true);s.setLoadWithOverviewMode(true);s.setTextZoom(100);s.setSupportZoom(false);web.setInitialScale(0);','if(tv){applyTvViewport();s.setSupportZoom(true);s.setBuiltInZoomControls(true);s.setDisplayZoomControls(false);web.setInitialScale(0);'),
('    private void applyTvMargins(){','''    private void applyTvViewport(){
        if(!tv||web==null)return;
        WebSettings settings=web.getSettings();
        settings.setUseWideViewPort(tvLayout&&wideTv);
        settings.setLoadWithOverviewMode(tvLayout&&wideTv);
        settings.setTextZoom(tvTextZoom);
    }
    private void showTvSizing(){
        String[] modes={"Tela inteira (padrão)","Modo de compatibilidade","Aumentar 10%","Diminuir 10%","Texto 100%","Texto 115%"};
        new android.app.AlertDialog.Builder(this).setTitle("Tamanho da interface").setItems(modes,(d,i)->{
            if(i<2){wideTv=i==1;getPreferences(MODE_PRIVATE).edit().putBoolean("wideTvV6",wideTv).apply();applyTvViewport();web.setInitialScale(0);web.reload();}
            else if(i<4){web.zoomBy(i==2?1.10f:0.9091f);}
            else {tvTextZoom=i==4?100:115;getPreferences(MODE_PRIVATE).edit().putInt("tvTextZoomV6",tvTextZoom).apply();applyTvViewport();}
        }).setNegativeButton("Voltar",null).show();
    }
    private void showTvQuality(){
        String[] labels={"480p — mais leve","720p — recomendado","Automática — player decide"};
        new android.app.AlertDialog.Builder(this).setTitle("Qualidade de reprodução").setSingleChoiceItems(labels,"large".equals(tvQuality)?0:"hd720".equals(tvQuality)?1:2,(d,i)->{
            tvQuality=new String[]{"large","hd720","auto"}[i];getPreferences(MODE_PRIVATE).edit().putString("tvQualityV6",tvQuality).apply();
            web.evaluateJavascript("if(window.__alSetQuality)window.__alSetQuality('"+tvQuality+"');",null);
            d.dismiss();
        }).setNegativeButton("Voltar",null).show();
    }
    private void hideFullVideo(){
        if(fullVideo==null)return;
        if(fullVideo.getParent() instanceof android.view.ViewGroup)((android.view.ViewGroup)fullVideo.getParent()).removeView(fullVideo);
        fullVideo=null;
        WebChromeClient.CustomViewCallback cb=fullVideoCallback;fullVideoCallback=null;
        if(cb!=null)cb.onCustomViewHidden();
        if(web!=null)web.requestFocus();
    }
    private void immersive(){
        if(tv)getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }
    @Override public void onWindowFocusChanged(boolean hasFocus){super.onWindowFocusChanged(hasFocus);if(hasFocus)immersive();}
    private void applyTvMargins(){'''),
('setUserAgentString(originalUa);setCursorMode(true);web.loadUrl("https://m.youtube.com/results?search_query="+Uri.encode(q));','setUserAgentString(originalUa);applyTvViewport();setCursorMode(true);web.loadUrl("https://m.youtube.com/results?search_query="+Uri.encode(q));'),
('setUserAgentString(tvLayout?tvUa():originalUa);setCursorMode(!tvLayout);','setUserAgentString(tvLayout?tvUa():originalUa);applyTvViewport();setCursorMode(!tvLayout);'),
(' "Ajustar bordas da TV", "Pesquisar (alternativa)", "Fechar aplicativo"};', ' "Ajustar bordas da TV", "Pesquisar (alternativa)", "Tamanho da interface", "Qualidade do vídeo", "Fechar aplicativo"};'),
('new String[]{"Sem margem","3%","5% (recomendado)","8%"},safePercent==0?0:safePercent==3?1:safePercent==8?3:2,(dlg,idx)->{safePercent=new int[]{0,3,5,8}[idx];getPreferences(MODE_PRIVATE).edit().putInt("safePercent",safePercent).apply();','new String[]{"Tela inteira (0%)","Margem de 2%","Margem de 4%","Margem de 6%"},safePercent==0?0:safePercent==2?1:safePercent==4?2:3,(dlg,idx)->{safePercent=new int[]{0,2,4,6}[idx];getPreferences(MODE_PRIVATE).edit().putInt("safePercentV6",safePercent).apply();'),
('case 7:disableBackground();finish();break;', 'case 7:showTvSizing();break;\n            case 8:showTvQuality();break;\n            case 9:disableBackground();finish();break;'),
('web.setWebChromeClient(new WebChromeClient());','''web.setWebChromeClient(new WebChromeClient(){
            @Override public void onShowCustomView(View view, CustomViewCallback callback){
                if(!tv||fullVideo!=null){callback.onCustomViewHidden();return;}
                fullVideo=view;fullVideoCallback=callback;
                getWindow().addContentView(view,new FrameLayout.LayoutParams(-1,-1));
                view.setBackgroundColor(Color.BLACK);view.setFocusable(true);view.requestFocus();immersive();
            }
            @Override public void onHideCustomView(){hideFullVideo();}
        });'''),
('@Override public void onBackPressed(){if(web!=null','@Override public void onBackPressed(){if(fullVideo!=null){hideFullVideo();return;}if(web!=null'),
('@Override protected void onDestroy(){screenHandler.removeCallbacks','@Override protected void onDestroy(){hideFullVideo();screenHandler.removeCallbacks'),
('||path.equals("/get_midroll_info")',''),
('if(tv){applyTvViewport();','if(tv){s.setCacheMode(WebSettings.LOAD_DEFAULT);applyTvViewport();'),
('if(!documentStart)v.evaluateJavascript("window.__audioLivreBackground="+background+";\\n"+script,null); applyBackground();','if(!documentStart)v.evaluateJavascript("window.__audioLivreBackground="+background+";\\n"+script,null); applyBackground(); if(tv)v.evaluateJavascript("if(window.__alSetQuality)window.__alSetQuality(\\'"+tvQuality+"\\');",null);'.replace("\\'","'")),
])
edit(root/"app/build.gradle",[("versionCode 5; versionName '0.5'","versionCode 6; versionName '0.6'")])
edit(main/"AndroidManifest.xml",[('android:allowBackup="false"','android:allowBackup="false" android:hardwareAccelerated="true"')])
filter_path=main/"assets/filter.js"
edit(filter_path,[
("  const adKeys = ['adPlacements','playerAds','adSlots'];",'''  const adKeys = ['adPlacements','playerAds','adSlots'];
  const feedKeys=['adSlotRenderer','adPlacementRenderer','displayAdRenderer','promotedSparklesWebRenderer','promotedSparklesTextSearchRenderer','promotedVideoRenderer','videoMastheadAdV3Renderer','mastheadAdRenderer','tvMastheadAdRenderer','tvAdRenderer','inFeedAdLayoutRenderer','inStreamAdLayoutRenderer','adLayoutRenderer','companionAdRenderer','adSlotViewModel','adPlacementViewModel'];
  const adFields=new Set(adKeys.concat(feedKeys));
  const adObjectFields=new Set(feedKeys);
  const adPattern=new RegExp('"(' + adKeys.concat(feedKeys).join('|') + ')"\\\\s*:');
  function pruneFeed(root){
    if(!root||typeof root!=='object')return root;
    const stack=[root];let budget=18000;
    while(stack.length&&budget-->0){
      const obj=stack.pop();
      if(Array.isArray(obj)){
        for(let i=obj.length-1;i>=0;i--){
          const item=obj[i];
          if(item&&typeof item==='object'){
            if(Object.keys(item).some(k=>adObjectFields.has(k)))obj.splice(i,1);
            else stack.push(item);
          }
        }
      }else{
        for(const k of Object.keys(obj)){
          if(adFields.has(k)){delete obj[k];continue;}
          if(obj[k]&&typeof obj[k]==='object')stack.push(obj[k]);
        }
      }
    }
    return root;
  }'''),
("""    if(result && typeof result==='object' && (result.playabilityStatus || result.playerResponse)) {
      try{cleanPlayer(result);}catch(_){}
    }""","""    if(result && typeof result==='object') {
      try{
        if(result.playabilityStatus||result.playerResponse)cleanPlayer(result);
        if(typeof text==='string'&&adPattern.test(text))pruneFeed(result);
      }catch(_){}
    }"""),
("""      if(!/\\/youtubei\\/v1\\/player(?:[?]|$)/.test(this.url||''))return promise;
      return promise.then(obj=>{try{return cleanPlayer(obj);}catch(_){return obj;}});""","""      if(!/\\/youtubei\\/v1\\/(?:player|browse|search|next)(?:[?]|$)/.test(this.url||''))return promise;
      return promise.then(obj=>{try{return pruneFeed(cleanPlayer(obj));}catch(_){return obj;}});"""),
("  const adSelector=","""  try{
    const key='ytInitialData';let data=pruneFeed(window[key]);
    const desc=Object.getOwnPropertyDescriptor(window,key);
    if(!desc||desc.configurable)Object.defineProperty(window,key,{configurable:true,enumerable:true,get(){return data;},set(v){try{data=pruneFeed(v);}catch(_){data=v;}}});
  }catch(_){}
  const adSelector="""),
("ytlr-promoted-sparkles-web-renderer';","ytlr-promoted-sparkles-web-renderer,ytlr-ad-slot-renderer,ytlr-ad-placement-renderer,ytlr-video-masthead-ad-v3-renderer,ytlr-masthead-ad-renderer,ytlr-tv-masthead-ad-renderer,ytlr-promoted-video-renderer,ytlr-in-feed-ad-layout-renderer,ytlr-companion-ad-renderer,yt-ad-slot-renderer,yt-video-masthead-ad-v3-renderer,yt-masthead-ad-renderer,ytd-video-masthead-ad-v3-renderer,#masthead-ad';"),
("  window.__alAdShowing=()=>adMarkers().length>0;","  let adActive=false;\n  window.__alAdShowing=()=>adActive;"),
("let muted=null,mask=null,lastSkip=0,lastSeek=0;","let muted=null,mask=null,lastSkip=0;"),
("    const markers=adMarkers();","    const markers=adMarkers();adActive=markers.length>0;"),
("    if(v&&now-lastSeek>1200&&Number.isFinite(v.duration)&&v.duration>0&&v.currentTime<v.duration-.25){lastSeek=now;try{v.currentTime=v.duration-.1;}catch(_){}}","    // Do not repeatedly seek a video: that causes rebuffering and may jump the actual content."),
("""  let pending=false;
  function schedule(){if(pending)return;pending=true;setTimeout(()=>{pending=false;filter();},80);}
  function observe(){
    style();if(!document.documentElement)return;
    const related=adSelector+','+skipSelector;
    new MutationObserver(records=>{
      if(muted){schedule();return;}
      for(const r of records){
        if(r.type==='attributes'){
          const e=r.target;if(e.matches&&(e.matches(related)||e.classList.contains('html5-video-player'))){schedule();return;}
        }else for(const e of r.addedNodes){if(e.nodeType===1&&(e.matches(related)||e.querySelector(related))){schedule();return;}}
      }
    }).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['class','aria-disabled','disabled']});
    filter();
  }
  if(document.documentElement)observe();else document.addEventListener('DOMContentLoaded',observe,{once:true});
  setInterval(filter,1100);""","""  // The TV DOM changes constantly. Avoid traversing each newly inserted subtree.
  let pending=false;
  function schedule(){if(pending)return;pending=true;setTimeout(()=>{pending=false;filter();},500);}
  function observe(){
    style();if(!document.documentElement)return;
    new MutationObserver(schedule).observe(document.documentElement,{subtree:true,childList:true});
    filter();
  }
  if(document.documentElement)observe();else document.addEventListener('DOMContentLoaded',observe,{once:true});
  setInterval(filter,1800);
  // Explicit sponsored labels are only hidden inside known card containers.
  function hideSponsored(){
    if(!document.body||document.querySelector('video:not([paused])')&&Array.from(document.querySelectorAll('video')).some(v=>!v.paused&&!v.ended&&v.readyState>=2))return;
    const cards='ytlr-tile-renderer,ytlr-video-renderer,ytlr-rich-item-renderer,ytlr-compact-video-renderer,ytlr-masthead-renderer,ytlr-video-card-renderer';
    const labels=document.querySelectorAll('ytlr-ad-badge-renderer,ytlr-sponsored-badge-renderer,ytlr-badge-renderer,[aria-label="Patrocinado"],[aria-label="Sponsored"],[aria-label="Anúncio"],[aria-label="Ad"]');
    for(const el of labels){
      const label=(el.getAttribute('aria-label')||el.textContent||'').trim();
      if(!/^(patrocinado|sponsored|an[uú]ncio|ad)$/i.test(label))continue;
      const card=el.closest(cards);if(card)card.style.setProperty('display','none','important');
    }
  }
  setInterval(hideSponsored,3500);
  // Quality is a best-effort player request, never a repeated seek or reload.
  let desiredQuality='auto', appliedVideo=null, appliedSource='', qualityTimer=0;
  function requestQuality(){
    if(desiredQuality==='auto'||adActive)return;
    const v=document.querySelector('video');if(!v)return;
    const p=document.getElementById('movie_player')||document.querySelector('.html5-video-player');
    if(!p||typeof p.setPlaybackQualityRange!=='function')return;
    const src=v.currentSrc||v.src||'';
    if(appliedVideo===v&&appliedSource===src)return;
    appliedVideo=v;appliedSource=src;
    try{p.setPlaybackQualityRange(desiredQuality,desiredQuality);}catch(_){}
  }
  function queueQuality(){clearTimeout(qualityTimer);qualityTimer=setTimeout(requestQuality,1000);}
  window.__alSetQuality=function(q){
    desiredQuality=['large','hd720','auto'].indexOf(q)>=0?q:'auto';appliedVideo=null;appliedSource='';
    if(desiredQuality==='auto'){
      const p=document.getElementById('movie_player')||document.querySelector('.html5-video-player');
      if(p&&typeof p.setPlaybackQualityRange==='function')try{p.setPlaybackQualityRange('auto','auto');}catch(_){}
    }else queueQuality();
  };
  document.addEventListener('loadedmetadata',e=>{if(e.target&&e.target.tagName==='VIDEO'){appliedVideo=null;queueQuality();}},true);
  document.addEventListener('playing',e=>{if(e.target&&e.target.tagName==='VIDEO')queueQuality();},true);""")
])
# Keep the four-hour timer, but avoid unnecessary layout scans while playback is active.
edit(main/"assets/playback.js",[
("now-lastPromptCheck>=2000","now-lastPromptCheck>=3500"),
("  function media(){return Array.from(document.querySelectorAll('video,audio'));}","  function media(){return Array.from(document.querySelectorAll('video,audio'));}"),
])
with (root/"README.md").open("a",encoding="utf-8") as f:
    f.write("\n## v0.6 – Fire TV\nTela inteira por padrão, margem zero, zoom manual, modo de compatibilidade, player fullscreen, qualidade 720p solicitada quando suportada (opção 480p/automática). Filtro de anúncios patrocinados ampliado; removidos avanços repetidos de vídeo. Teste físico pendente.\n")
