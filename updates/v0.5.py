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


# v0.6: full screen, selectable quality, lighter filtering
java=main/"java/br/com/audiolivre/MainActivity.java"
edit(java,[
('private int safePercent=5;', '''private int safePercent=0;
    private boolean wideTv=false;
    private String tvQuality="auto";
    private View fullVideo;
    private WebChromeClient.CustomViewCallback fullVideoCallback;'''),
('safePercent=getPreferences(MODE_PRIVATE).getInt("safePercent",5);','''safePercent=getPreferences(MODE_PRIVATE).getInt("safePercentV6",0);
        wideTv=getPreferences(MODE_PRIVATE).getBoolean("wideTvV6",false);
        tvQuality=getPreferences(MODE_PRIVATE).getString("tvQualityV6","auto");'''),
('s.setUseWideViewPort(true);s.setLoadWithOverviewMode(true);s.setTextZoom(100);s.setSupportZoom(false);','applyTvViewport();s.setTextZoom(100);s.setSupportZoom(true);s.setBuiltInZoomControls(true);s.setDisplayZoomControls(false);'),
('if(androidx.webkit.WebViewFeature.isFeatureSupported(androidx.webkit.WebViewFeature.ALGORITHMIC_DARKENING))','if(!tv && androidx.webkit.WebViewFeature.isFeatureSupported(androidx.webkit.WebViewFeature.ALGORITHMIC_DARKENING))'),
('    private void applyTvMargins(){','''    private void applyTvViewport(){
        if(!tv||web==null)return;
        WebSettings settings=web.getSettings();
        settings.setUseWideViewPort(tvLayout&&wideTv);
        settings.setLoadWithOverviewMode(tvLayout&&wideTv);
    }
    private void showTvSizing(){
        String[] modes={"Tela inteira — padrão","Modo de compatibilidade","Aumentar 10%","Diminuir 10%"};
        new android.app.AlertDialog.Builder(this).setTitle("Tamanho da interface").setItems(modes,(d,i)->{
            if(i<2){wideTv=i==1;getPreferences(MODE_PRIVATE).edit().putBoolean("wideTvV6",wideTv).apply();applyTvViewport();web.setInitialScale(0);web.reload();}
            else web.zoomBy(i==2?1.10f:0.9091f);
        }).setNegativeButton("Voltar",null).show();
    }
    private void showTvQuality(){
        String[] labels={"Automática — sem limite fixo","480p","720p — HD","1080p — Full HD","1440p — QHD","2160p — 4K"};
        String[] qualities={"auto","large","hd720","hd1080","hd1440","hd2160"};
        int selected=Math.max(0,java.util.Arrays.asList(qualities).indexOf(tvQuality));
        new android.app.AlertDialog.Builder(this).setTitle("Qualidade do vídeo (se disponível)").setSingleChoiceItems(labels,selected,(d,i)->{
            tvQuality=qualities[i];getPreferences(MODE_PRIVATE).edit().putString("tvQualityV6",tvQuality).apply();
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
('setUserAgentString(originalUa);setCursorMode(true);','setUserAgentString(originalUa);applyTvViewport();setCursorMode(true);'),
('setUserAgentString(tvLayout?tvUa():originalUa);setCursorMode(!tvLayout);','setUserAgentString(tvLayout?tvUa():originalUa);applyTvViewport();setCursorMode(!tvLayout);'),
(' "Ajustar bordas da TV", "Pesquisar (alternativa)", "Fechar aplicativo"};', ' "Ajustar bordas da TV", "Pesquisar (alternativa)", "Tamanho da interface", "Qualidade do vídeo", "Fechar aplicativo"};'),
('new String[]{"Sem margem","3%","5% (recomendado)","8%"},safePercent==0?0:safePercent==3?1:safePercent==8?3:2,(dlg,idx)->{safePercent=new int[]{0,3,5,8}[idx];getPreferences(MODE_PRIVATE).edit().putInt("safePercent",safePercent).apply();','new String[]{"Tela inteira (0%)","Margem de 2%","Margem de 4%","Margem de 6%"},safePercent==0?0:safePercent==2?1:safePercent==4?2:3,(dlg,idx)->{safePercent=new int[]{0,2,4,6}[idx];getPreferences(MODE_PRIVATE).edit().putInt("safePercentV6",safePercent).apply();'),
('case 7:disableBackground();finish();break;', 'case 7:showTvSizing();break;\n            case 8:showTvQuality();break;\n            case 9:disableBackground();finish();break;'),
('web.setWebChromeClient(new WebChromeClient());','''web.setWebChromeClient(new WebChromeClient(){
            @Override public void onShowCustomView(View view, CustomViewCallback callback){
                if(fullVideo!=null){callback.onCustomViewHidden();return;}
                fullVideo=view;fullVideoCallback=callback;
                getWindow().addContentView(view,new FrameLayout.LayoutParams(-1,-1));
                view.setBackgroundColor(Color.BLACK);view.setFocusable(true);view.requestFocus();immersive();
            }
            @Override public void onHideCustomView(){hideFullVideo();}
        });'''),
('@Override public void onBackPressed(){if(web!=null','@Override public void onBackPressed(){if(fullVideo!=null){hideFullVideo();return;}if(web!=null'),
('@Override protected void onDestroy(){screenHandler.removeCallbacks','@Override protected void onDestroy(){hideFullVideo();screenHandler.removeCallbacks'),
('||path.equals("/get_midroll_info")',''),
(' applyBackground();}\n        });',' applyBackground();if(tv)v.evaluateJavascript("if(window.__alSetQuality)window.__alSetQuality(\\\'"+tvQuality+"\\\');",null);}\n        });'.replace("\\'","'")),
])
edit(root/"app/build.gradle",[("versionCode 5; versionName '0.5'","versionCode 6; versionName '0.6'")])
edit(main/"AndroidManifest.xml",[('android:allowBackup="false"','android:allowBackup="false" android:hardwareAccelerated="true"')])

# Replace hot global JSON parsing and broad DOM observation with a scoped filter.
f=main/"assets/filter.js"
s=f.read_text(encoding="utf-8")
start=s.index("  const parse=JSON.parse;")
end=s.index("  try {\n    const proto=",start)
s=s[:start]+s[end:]
s=s.replace("  const adKeys = ['adPlacements','playerAds','adSlots'];",'''  const adKeys = ['adPlacements','playerAds','adSlots'];
  const adRenderers=new Set(['adSlotRenderer','adPlacementRenderer','displayAdRenderer','promotedSparklesWebRenderer','promotedSparklesTextSearchRenderer','promotedVideoRenderer','videoMastheadAdV3Renderer','mastheadAdRenderer','tvMastheadAdRenderer','tvAdRenderer','inFeedAdLayoutRenderer','adLayoutRenderer','companionAdRenderer','adSlotViewModel','adPlacementViewModel']);
  function pruneFeed(root){
    if(!root||typeof root!=='object')return root;
    const stack=[root];let budget=18000;
    while(stack.length&&budget-->0){
      const obj=stack.pop();
      if(Array.isArray(obj)){
        for(let i=obj.length-1;i>=0;i--){
          const item=obj[i];if(!item||typeof item!=='object')continue;
          if(Object.keys(item).some(k=>adRenderers.has(k)))obj.splice(i,1);else stack.push(item);
        }
      }else for(const k of Object.keys(obj)){
        if(adRenderers.has(k)){delete obj[k];continue;}
        if(obj[k]&&typeof obj[k]==='object')stack.push(obj[k]);
      }
    }
    return root;
  }''')
s=s.replace(r"/\/youtubei\/v1\/player(?:[?]|$)/",r"/\/youtubei\/v1\/(?:player|browse|search|next)(?:[?]|$)/")
s=s.replace("return cleanPlayer(obj);","return pruneFeed(cleanPlayer(obj));")
s=s.replace("  const adSelector=",'''  try {
    const key='ytInitialData';let data=pruneFeed(window[key]);
    const desc=Object.getOwnPropertyDescriptor(window,key);
    if(!desc||desc.configurable)Object.defineProperty(window,key,{configurable:true,enumerable:true,get(){return data;},set(v){try{data=pruneFeed(v);}catch(_){data=v;}}});
  }catch(_){}
  const adSelector=''')
s=s.replace("ytlr-promoted-sparkles-web-renderer';","ytlr-promoted-sparkles-web-renderer,ytlr-ad-slot-renderer,ytlr-ad-placement-renderer,ytlr-video-masthead-ad-v3-renderer,ytlr-masthead-ad-renderer,ytlr-tv-masthead-ad-renderer,ytlr-promoted-video-renderer,ytlr-in-feed-ad-layout-renderer,ytlr-companion-ad-renderer,yt-ad-slot-renderer,yt-video-masthead-ad-v3-renderer,yt-masthead-ad-renderer,ytd-video-masthead-ad-v3-renderer,#masthead-ad';")
s=s.replace("window.__alAdShowing=()=>adMarkers().length>0;","let adActive=false;window.__alAdShowing=()=>adActive;")
s=s.replace("const markers=adMarkers();","const markers=adMarkers();adActive=markers.length>0;")
s=s.replace("lastSkip=0,lastSeek=0","lastSkip=0")
s="\n".join(line for line in s.split("\n") if "now-lastSeek" not in line)
start=s.index("  let pending=false;")
s=s[:start]+r'''  // No global MutationObserver or repeated seeking: the TV player is CPU-sensitive.
  function tick(){
    try{filter();}catch(_){}
    setTimeout(tick,adActive?350:1200);
  }
  if(document.documentElement)style();else document.addEventListener('DOMContentLoaded',style,{once:true});
  tick();
  // Text fallback for sponsored TV cards whose renderer names vary.
  function hideSponsored(){
    if(!document.body)return;
    const v=document.querySelector('video');if(v&&!v.paused&&!v.ended)return;
    const cards='ytlr-tile-renderer,ytlr-video-renderer,ytlr-rich-item-renderer,ytlr-compact-video-renderer,ytlr-masthead-renderer,ytlr-video-card-renderer,ytlr-video-tile-renderer,ytlr-ad-tile-renderer';
    const labels=document.querySelectorAll('ytlr-ad-badge-renderer,ytlr-sponsored-badge-renderer,ytlr-badge-renderer,[aria-label="Patrocinado"],[aria-label="Sponsored"],[aria-label="Anúncio"]');
    for(const el of labels){
      const label=(el.getAttribute('aria-label')||el.textContent||'').trim();
      if(!/^(patrocinado|sponsored|an[uú]ncio|ad)(?:\s*[•·]|$)/i.test(label))continue;
      const card=el.closest(cards);if(card)card.style.setProperty('display','none','important');
    }
  }
  setInterval(hideSponsored,3000);
  // Quality remains independent of filtering and defaults to uncapped adaptive playback.
  let quality='auto', applied=null, timer=0;
  function requestQuality(){
    if(quality==='auto'||adActive)return;
    const p=document.getElementById('movie_player')||document.querySelector('.html5-video-player');
    const v=document.querySelector('video');if(!v||!p||typeof p.setPlaybackQualityRange!=='function'||applied===v)return;
    try{
      const levels=typeof p.getAvailableQualityLevels==='function'?p.getAvailableQualityLevels():[];
      if(!levels.length||levels.indexOf(quality)>=0){p.setPlaybackQualityRange(quality,quality);applied=v;}
    }catch(_){}
  }
  function scheduleQuality(){clearTimeout(timer);timer=setTimeout(requestQuality,1200);}
  window.__alSetQuality=function(q){
    const before=quality;quality=['auto','large','hd720','hd1080','hd1440','hd2160'].includes(q)?q:'auto';applied=null;
    if(quality==='auto'){
      if(before!=='auto'){const p=document.getElementById('movie_player')||document.querySelector('.html5-video-player');if(p&&typeof p.setPlaybackQualityRange==='function')try{p.setPlaybackQualityRange('auto','auto');}catch(_){}}
    }else scheduleQuality();
  };
  document.addEventListener('loadedmetadata',e=>{if(quality!=='auto'&&e.target.tagName==='VIDEO'){applied=null;scheduleQuality();}},true);
  document.addEventListener('playing',e=>{if(quality!=='auto'&&e.target.tagName==='VIDEO'&&!applied)scheduleQuality();},true);
})();
'''
f.write_text(s,encoding="utf-8")
edit(main/"assets/playback.js",[("now-lastPromptCheck>=2000","now-lastPromptCheck>=3500")])
with (root/"README.md").open("a",encoding="utf-8") as f:
    f.write("\n## v0.6 – Fire TV\nMargem zero, tela inteira, zoom e modo de compatibilidade. Filtro de anúncios com menos trabalho no DOM e sem saltos repetitivos de vídeo. Qualidade automática sem limite fixo; 480p a 4K solicitados quando suportados. Compatibilidade e bloqueio experimental; teste físico pendente.\n")


# v0.7: explicit TV canvas, safe bounds and removal of empty sponsored shelves.
java=main/"java/br/com/audiolivre/MainActivity.java"
edit(java,[
('private int safePercent=0;','private int safePercent=2;'),
('private boolean wideTv=false;','private boolean wideTv=true;'),
('safePercent=getPreferences(MODE_PRIVATE).getInt("safePercentV6",0);','safePercent=getPreferences(MODE_PRIVATE).getInt("safePercentV7",2);'),
('wideTv=getPreferences(MODE_PRIVATE).getBoolean("wideTvV6",false);','wideTv=getPreferences(MODE_PRIVATE).getBoolean("wideTvV7",true);'),
('settings.setUseWideViewPort(tvLayout&&wideTv);\n        settings.setLoadWithOverviewMode(tvLayout&&wideTv);','settings.setUseWideViewPort(true);\n        settings.setLoadWithOverviewMode(true);'),
('String[] modes={"Tela inteira — padrão","Modo de compatibilidade","Aumentar 10%","Diminuir 10%"};','String[] modes={"Ajuste automático 16:9 — padrão","Viewport do site (alternativa)","Aumentar 10%","Diminuir 10%","Diagnóstico da tela"};'),
('if(i<2){wideTv=i==1;getPreferences(MODE_PRIVATE).edit().putBoolean("wideTvV6",wideTv).apply();applyTvViewport();web.setInitialScale(0);web.reload();}\n            else web.zoomBy(i==2?1.10f:0.9091f);','''if(i<2){wideTv=i==0;getPreferences(MODE_PRIVATE).edit().putBoolean("wideTvV7",wideTv).apply();applyTvViewport();if(documentStart)registerDocumentScript();web.setInitialScale(0);web.reload();}
            else if(i<4)web.zoomBy(i==2?1.10f:0.9091f);
            else web.evaluateJavascript("JSON.stringify({screen:[screen.width,screen.height],viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,visual:window.visualViewport?[visualViewport.width,visualViewport.height,visualViewport.scale]:null})",result->new android.app.AlertDialog.Builder(this).setTitle("Diagnóstico da tela").setMessage("Área do aplicativo: "+root.getWidth()+" x "+root.getHeight()+" px\\nÁrea do navegador: "+web.getWidth()+" x "+web.getHeight()+" px\\nDados da página: "+result+"\\n"+originalUa).setPositiveButton("OK",null).show());'''),
('int x=root.getWidth()*safePercent/100,y=root.getHeight()*safePercent/100;','''int w=root.getWidth(),h=root.getHeight();
        if(w<=0||h<=0)return;
        int x=w*safePercent/100,y=h*safePercent/100;
        // Keep a 16:9 layout inside the measured display, never stretch or crop.
        int availableW=w-2*x,availableH=h-2*y;
        int fitW=Math.min(availableW,Math.round(availableH*16f/9f));
        int fitH=Math.min(availableH,Math.round(availableW*9f/16f));
        x=(w-fitW)/2;y=(h-fitH)/2;'''),
('getPreferences(MODE_PRIVATE).edit().putInt("safePercentV6",safePercent)','getPreferences(MODE_PRIVATE).edit().putInt("safePercentV7",safePercent)'),
('scriptHandler=WebViewCompat.addDocumentStartJavaScript(web,"window.__audioLivreBackground="+background+";\\n"+script,','scriptHandler=WebViewCompat.addDocumentStartJavaScript(web,"window.__alFitTv="+(tv&&wideTv)+";window.__audioLivreBackground="+background+";\\n"+script,'),
('if(!documentStart)v.evaluateJavascript("window.__audioLivreBackground="+background+";\\n"+script,null);','if(!documentStart)v.evaluateJavascript("window.__alFitTv="+(tv&&wideTv)+";window.__audioLivreBackground="+background+";\\n"+script,null);'),
])
edit(root/"app/build.gradle",[("versionCode 6; versionName '0.6'","versionCode 7; versionName '0.7'")])
f=main/"assets/filter.js"
s=f.read_text(encoding="utf-8")
# Do not splice the feed response into an inconsistent shape. Hide known ad cards at layout level instead.
s=s.replace("return pruneFeed(cleanPlayer(obj));","return cleanPlayer(obj);")
s=s.replace("let data=pruneFeed(window[key]);","let data=window[key];").replace("data=pruneFeed(v);","data=v;")
start=s.index("  try {\n    const key='ytInitialData';")
end=s.index("  const adSelector=",start)
s=s[:start]+s[end:]
# Avoid pruning browse/search/next altogether; player response only.
s=s.replace(r"/\/youtubei\/v1\/(?:player|browse|search|next)(?:[?]|$)/",r"/\/youtubei\/v1\/player(?:[?]|$)/")
start=s.index("  const adRenderers=")
end=s.index("  function cleanPlayer",start)
s=s[:start]+s[end:]
# Fixed viewport is installed before the TV app initializes, without spoofing dimensions or scaling the video element.
layout=r'''  if(window.__alFitTv && /^\/tv(?:\/|$)/.test(location.pathname)){
    function fitViewport(){
      if(!document.head)return false;
      let meta=document.querySelector('meta[name="viewport"]');
      if(!meta){meta=document.createElement('meta');meta.name='viewport';document.head.appendChild(meta);}
      const target='width=1280';
      if(meta.content!==target)meta.content=target;
      return true;
    }
    if(!fitViewport()){
      const watch=new MutationObserver(()=>{if(fitViewport())watch.disconnect();});
      watch.observe(document,{childList:true,subtree:true});
    }
    document.addEventListener('DOMContentLoaded',fitViewport,{once:true});
  }
'''
s=s.replace("  const adKeys =",layout+"  const adKeys =",1)
start=s.index("  // Text fallback for sponsored TV cards")
end=s.index("  // Quality remains independent",start)
s=s[:start]+r'''  // Remove the entire known advertising-only container, not its picture alone.
  const shelfSelector='ytlr-masthead-renderer,ytlr-ad-shelf-renderer,ytlr-masthead-ad-renderer,ytlr-video-masthead-ad-v3-renderer,ytlr-tv-masthead-ad-renderer,ytlr-ad-slot-renderer,ytlr-ad-placement-renderer,ytlr-in-feed-ad-layout-renderer,ytlr-ad-tile-renderer,ytlr-promoted-video-renderer';
  const cards='ytlr-tile-renderer,ytlr-video-renderer,ytlr-rich-item-renderer,ytlr-compact-video-renderer,ytlr-video-card-renderer,ytlr-video-tile-renderer,ytlr-grid-video-renderer';
  const exactAd=/^(patrocinado|sponsored|an[uú]ncio|ad)(?:\s*[•·]|$)/i;
  function collapseAd(el){
    if(!el)return;
    const target=el.closest(shelfSelector)||el.closest(cards);
    if(!target||target.querySelector('video:not([paused])'))return;
    target.style.setProperty('display','none','important');
    const parent=target.parentElement;
    // Collapse only a known ad-only parent, never a normal recommendations shelf.
    if(parent&&parent.matches(shelfSelector))parent.style.setProperty('display','none','important');
  }
  function hideSponsored(){
    if(!document.body||!/^\/tv(?:\/|$)/.test(location.pathname))return;
    const v=document.querySelector('video');if(v&&!v.paused&&!v.ended)return;
    for(const el of document.querySelectorAll(shelfSelector))collapseAd(el);
    const labels=document.querySelectorAll('ytlr-ad-badge-renderer,ytlr-sponsored-badge-renderer,ytlr-badge-renderer,[aria-label="Patrocinado"],[aria-label="Sponsored"],[aria-label="Anúncio"]');
    for(const el of labels){
      const label=(el.getAttribute('aria-label')||el.textContent||'').trim();
      if(exactAd.test(label))collapseAd(el);
    }
  }
  document.addEventListener('DOMContentLoaded',hideSponsored,{once:true});
  setInterval(hideSponsored,2500);
'''+s[end:]
# Preserve skip and mute logic; leave the video quality controls independent.
f.write_text(s,encoding="utf-8")
with (root/"README.md").open("a",encoding="utf-8") as f:
    f.write("\n## v0.7 – Fire TV\nCanvas 16:9 com viewport de 1280 e ajuste de largura automático, 2% de margem inicial, zoom e diagnóstico no menu. A filtragem não modifica mais a estrutura do feed; anúncios conhecidos são ocultados no nível do contêiner. A compatibilidade do WebView e o desempenho real ainda precisam de teste físico.\n")
