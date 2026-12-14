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
