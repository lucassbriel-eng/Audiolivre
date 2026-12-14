package br.com.tvlivre;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.*;
import org.json.*;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.Executors;
import java.util.concurrent.ExecutorService;
import java.util.regex.*;

public class MainActivity extends Activity {
    static final int BG=0xff0d1422, CARD=0xff182335, TEXT=0xfff3f6fa, MUTED=0xffaab9cb, GREEN=0xff46e1b4;
    final ArrayList<Channel> channels=new ArrayList<>();
    final Set<String> favorites=new HashSet<>();
    final ExecutorService worker=Executors.newSingleThreadExecutor();
    final ExecutorService images=Executors.newFixedThreadPool(3);
    final android.util.LruCache<String,android.graphics.Bitmap> logoCache=new android.util.LruCache<String,android.graphics.Bitmap>(80);
    final android.os.Handler handler=new android.os.Handler(android.os.Looper.getMainLooper());
    final Set<String> logoFailures=new HashSet<>();
    final Map<String,List<CatalogSupport.Programme>> programmes=new HashMap<>();
    final LinkedHashSet<String> sources=new LinkedHashSet<>();
    static final long UPDATE_INTERVAL=6*60*60*1000L;
    boolean syncing=false;
    int rowLimit=100;
    TextView syncStatus;
    final Runnable tick=new Runnable(){public void run(){sync(false);refreshRows();handler.postDelayed(this,15*60*1000L);}};
    SharedPreferences prefs;
    LinearLayout root, rows, chips;
    EditText search;
    TextView count, allTab, favTab;
    String category="Todos";
    boolean favoriteOnly=false;
    static final int PICK=11;
    static class Channel {
        String name,group,url,mime,id="",logo="",source="";
        String key(){return id.isEmpty()?url:source.isEmpty()?id:source+"#"+id;}
        Channel(String n,String g,String u,String m){name=n;group=g;url=u;mime=m;}
    }
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);
        prefs=getSharedPreferences("catalog",MODE_PRIVATE);
        favorites.addAll(prefs.getStringSet("favorites",Collections.emptySet()));
        sources.add(CatalogSupport.DEFAULT_SOURCE);
        sources.addAll(prefs.getStringSet("sources",Collections.emptySet()));
        load(); build(); refresh();
        worker.execute(()->{try(InputStream in=openFileInput("guide.xml")){Map<String,List<CatalogSupport.Programme>> map=CatalogSupport.epg(CatalogSupport.read(in,16*1024*1024));runOnUiThread(()->{if(!isDestroyed()){programmes.putAll(map);refreshRows();}});}catch(Exception ignored){}});
    }
    @Override protected void onStart(){super.onStart();handler.removeCallbacks(tick);handler.post(tick);}
    @Override protected void onStop(){handler.removeCallbacks(tick);super.onStop();}
    int dp(float n){return Math.round(n*getResources().getDisplayMetrics().density);}
    GradientDrawable shape(int c,int r){GradientDrawable d=new GradientDrawable();d.setColor(c);d.setCornerRadius(dp(r));return d;}
    LinearLayout column(){LinearLayout v=new LinearLayout(this);v.setOrientation(LinearLayout.VERTICAL);return v;}
    LinearLayout horizontal(){LinearLayout v=new LinearLayout(this);v.setOrientation(LinearLayout.HORIZONTAL);v.setGravity(Gravity.CENTER_VERTICAL);return v;}
    TextView text(String s,int size,int color,boolean bold){TextView v=new TextView(this);v.setText(s);v.setTextSize(size);v.setTextColor(color);if(bold)v.setTypeface(Typeface.DEFAULT,Typeface.BOLD);return v;}
    TextView action(String s,int bg,int fg,Runnable click){TextView t=text(s,14,fg,true);t.setGravity(Gravity.CENTER);t.setPadding(dp(14),dp(8),dp(14),dp(8));t.setMinHeight(dp(48));t.setBackground(shape(bg,14));t.setClickable(true);t.setFocusable(true);t.setOnClickListener(v->click.run());return t;}
    void gap(LinearLayout p,int h){p.addView(new View(this),new LinearLayout.LayoutParams(1,dp(h)));}
    void build(){
        root=column();root.setBackgroundColor(BG);root.setPadding(dp(18),dp(10),dp(18),dp(8));setContentView(root);
        LinearLayout header=horizontal();
        LinearLayout brand=column();brand.addView(text("TV Livre",28,TEXT,true));brand.addView(text("Sua TV, do seu jeito",13,MUTED,false));
        header.addView(brand,new LinearLayout.LayoutParams(0,-2,1));
        header.addView(action("+  Fonte",GREEN,BG,this::sourceMenu));
        root.addView(header);gap(root,12);
        LinearLayout hero=column();hero.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{0xff164137,0xff182b43}));hero.setPadding(dp(16),dp(14),dp(16),dp(14));
        ((GradientDrawable)hero.getBackground()).setCornerRadius(dp(20));
        hero.addView(text("●  TV E STREAMING",12,GREEN,true));gap(hero,5);
        hero.addView(text("Sua programação ao vivo",21,TEXT,true));gap(hero,3);
        syncStatus=text("Catálogo disponível offline",13,MUTED,false);hero.addView(syncStatus);
        hero.setOnClickListener(v->sync(true));hero.setContentDescription("Atualizar catálogo de canais");
        root.addView(hero);gap(root,14);
        search=new EditText(this);search.setSingleLine(true);search.setHint("Buscar canal ou categoria");search.setTextSize(16);search.setTextColor(TEXT);search.setHintTextColor(MUTED);search.setPadding(dp(15),0,dp(15),0);search.setBackground(shape(CARD,14));
        root.addView(search,new LinearLayout.LayoutParams(-1,dp(48)));
        search.addTextChangedListener(new TextWatcher(){public void beforeTextChanged(CharSequence s,int a,int c,int f){}public void onTextChanged(CharSequence s,int a,int b,int c){rowLimit=100;refreshRows();}public void afterTextChanged(Editable e){}});
        gap(root,10);
        HorizontalScrollView scroll=new HorizontalScrollView(this);scroll.setHorizontalScrollBarEnabled(false);chips=horizontal();scroll.addView(chips);root.addView(scroll,new LinearLayout.LayoutParams(-1,dp(52)));
        count=text("",14,MUTED,true);root.addView(count);gap(root,8);
        ScrollView list=new ScrollView(this);list.setFillViewport(false);rows=column();list.addView(rows);root.addView(list,new LinearLayout.LayoutParams(-1,0,1));
        gap(root,6);
        LinearLayout nav=horizontal();
        allTab=action("▣  Canais",GREEN,BG,()->{favoriteOnly=false;category="Todos";refresh();});
        favTab=action("☆  Favoritos",CARD,TEXT,()->{favoriteOnly=true;category="Todos";refresh();});
        nav.addView(allTab,new LinearLayout.LayoutParams(0,dp(50),1));View space=new View(this);nav.addView(space,new LinearLayout.LayoutParams(dp(8),1));nav.addView(favTab,new LinearLayout.LayoutParams(0,dp(50),1));View sep=new View(this);nav.addView(sep,new LinearLayout.LayoutParams(dp(8),1));nav.addView(action("Guia",CARD,TEXT,this::guideMenu),new LinearLayout.LayoutParams(0,dp(50),1));root.addView(nav);
    }
    void load(){
        try{JSONArray a=new JSONArray(prefs.getString("channels","[]"));for(int i=0;i<a.length();i++){JSONObject j=a.getJSONObject(i);Channel c=new Channel(j.getString("name"),j.getString("group"),j.getString("url"),j.optString("mime"));c.id=j.optString("id");c.logo=j.optString("logo");c.source=j.optString("source");channels.add(c);}}catch(Exception ignored){}
        if(channels.stream().noneMatch(c->CatalogSupport.DEFAULT_SOURCE.equals(c.source))){
            try(InputStream in=getAssets().open("brasil.m3u")){
                List<Channel> bundled=parse(read(in),CatalogSupport.DEFAULT_SOURCE);
                for(Channel c:bundled){c.source=CatalogSupport.DEFAULT_SOURCE;boolean exists=false;for(Channel old:channels)if(old.url.equals(c.url)){old.id=c.id;old.logo=c.logo;old.source=c.source;exists=true;break;}if(!exists)channels.add(c);}
            }catch(Exception ignored){}
        }
        if(channels.isEmpty()){
            channels.add(new Channel("Big Buck Bunny • teste","Demonstração","https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8","application/x-mpegURL"));
            channels.add(new Channel("HLS • teste de qualidade","Demonstração","https://test-streams.mux.dev/test_001/stream.m3u8","application/x-mpegURL"));
        }
    }
    void save(){
        JSONArray a=new JSONArray();for(Channel c:channels){try{JSONObject j=new JSONObject();j.put("name",c.name);j.put("group",c.group);j.put("url",c.url);j.put("mime",c.mime);j.put("id",c.id);j.put("logo",c.logo);j.put("source",c.source);a.put(j);}catch(Exception ignored){}}
        prefs.edit().putString("channels",a.toString()).putStringSet("favorites",new HashSet<>(favorites)).putStringSet("sources",new HashSet<>(sources)).apply();
    }
    void refresh(){
        rowLimit=100;chips.removeAllViews();
        LinkedHashSet<String> groups=new LinkedHashSet<>();groups.add("Todos");for(Channel c:channels)groups.add(c.group);
        if(!groups.contains(category))category="Todos";
        for(String g:groups){TextView t=action(g,g.equals(category)?GREEN:CARD,g.equals(category)?BG:TEXT,()->{category=g;refresh();});LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-2,dp(44));p.setMargins(0,0,dp(8),0);chips.addView(t,p);}
        allTab.setBackground(shape(favoriteOnly?CARD:GREEN,14));allTab.setTextColor(favoriteOnly?TEXT:BG);
        favTab.setBackground(shape(favoriteOnly?GREEN:CARD,14));favTab.setTextColor(favoriteOnly?BG:TEXT);refreshRows();
    }
    void refreshRows(){
        if(rows==null)return;
        rows.removeAllViews();int n=0;String q=search.getText().toString().trim().toLowerCase(Locale.ROOT);
        for(Channel c:channels){
            if(favoriteOnly&&!isFavorite(c))continue;
            if(!category.equals("Todos")&&!category.equals(c.group))continue;
            if(!(c.name+" "+c.group).toLowerCase(Locale.ROOT).contains(q))continue;
            n++;if(n>rowLimit)continue;LinearLayout item=horizontal();item.setPadding(dp(12),dp(10),dp(8),dp(10));item.setBackground(shape(CARD,16));
            TextView icon=text(c.group.equals("Demonstração")?"▶":initial(c.name),21,GREEN,true);icon.setGravity(Gravity.CENTER);icon.setBackground(shape(0xff223d42,12));FrameLayout logoFrame=new FrameLayout(this);logoFrame.addView(icon,new FrameLayout.LayoutParams(-1,-1));item.addView(logoFrame,new LinearLayout.LayoutParams(dp(54),dp(54)));showLogo(c,logoFrame);
            LinearLayout labels=column();labels.setPadding(dp(12),0,dp(4),0);TextView name=text(c.name,16,TEXT,true);name.setMaxLines(2);labels.addView(name);labels.addView(text(c.group.equals("Demonstração")?"Vídeo de teste • HLS":c.group,13,MUTED,false));
            CatalogSupport.Programme current=current(c);if(current!=null){TextView now=text("Agora: "+current.title,13,GREEN,false);now.setMaxLines(2);labels.addView(now);}item.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
            boolean starred=isFavorite(c);TextView star=action(starred?"★":"☆",CARD,starred?GREEN:MUTED,()->{if(isFavorite(c)){favorites.remove(c.key());favorites.remove(c.url);}else favorites.add(c.key());save();refreshRows();});star.setTextSize(24);star.setContentDescription((starred?"Remover de":"Adicionar a")+" favoritos: "+c.name);item.addView(star,new LinearLayout.LayoutParams(dp(48),dp(48)));
            item.setOnClickListener(v->play(c));item.setOnLongClickListener(v->{new AlertDialog.Builder(this).setTitle(c.name).setItems(new String[]{"Assistir","Programação","Remover da lista"},(d,i)->{if(i==0)play(c);else if(i==1)guide(c);else{channels.remove(c);favorites.remove(c.url);favorites.remove(c.key());save();refresh();}}).show();return true;});
            item.setFocusable(true);item.setContentDescription("Assistir "+c.name);
            LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);p.bottomMargin=dp(8);rows.addView(item,p);
        }
        if(n>rowLimit)rows.addView(action("Mostrar mais canais",CARD,GREEN,()->{rowLimit+=100;refreshRows();}));
        count.setText((favoriteOnly?"Favoritos":"Catálogo")+"  •  "+n+(n==1?" item":" itens"));
        if(n==0){TextView t=text(favoriteOnly?"Marque um canal com a estrela para encontrá-lo aqui.":"Nenhum canal encontrado. Adicione uma fonte ou altere a busca.",16,MUTED,false);t.setPadding(dp(14),dp(26),dp(14),dp(26));rows.addView(t);}
    }
    String initial(String s){return s.isEmpty()?"TV":s.substring(0,Math.min(2,s.length())).toUpperCase(Locale.ROOT);}
    void play(Channel c){startActivity(new Intent(this,PlayerActivity.class).putExtra("name",c.name).putExtra("url",c.url).putExtra("mime",c.mime));}
    void sourceMenu(){
        new AlertDialog.Builder(this).setTitle("Adicionar fonte autorizada").setItems(new String[]{"Importar M3U, STRM ou XML do Kodi","Adicionar catálogo M3U/XML automático","Adicionar transmissão HLS/DASH/MP4","Atualizar canais agora","Configurar guia XMLTV (EPG)","Gerenciar listas automáticas","Verificar repositório Kodi"},(d,i)->{
            if(i==0){Intent it=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");startActivityForResult(it,PICK);}
            else if(i==1)urlDialog();else if(i==2)channelDialog();else if(i==3)sync(true);else if(i==4)epgDialog();else if(i==5)manageSources();else repositoryDialog();
        }).setNegativeButton("Cancelar",null).show();
    }
    EditText field(String hint){EditText e=new EditText(this);e.setHint(hint);e.setSingleLine(true);return e;}
    void urlDialog(){
        EditText e=field("https://provedor/lista.m3u");new AlertDialog.Builder(this).setTitle("Catálogo de canais").setMessage("Informe a URL HTTPS de uma lista M3U ou XML de transmissões diretas autorizadas.").setView(e).setPositiveButton("Importar",(d,w)->{String u=e.getText().toString().trim();if(!https(u)){toast("Informe uma URL HTTPS válida.");return;}importRemote(u);}).setNegativeButton("Cancelar",null).show();
    }
    void repositoryDialog(){
        EditText e=field("https://repositório/");e.setText(prefs.getString("kodiRepository",""));
        new AlertDialog.Builder(this).setTitle("Verificar repositório Kodi")
            .setMessage("Reconhece páginas e manifestos de complementos. Não instala nem executa scripts. Para reprodução, use um catálogo com links diretos.")
            .setView(e).setPositiveButton("Verificar",(d,w)->{
                String u=e.getText().toString().trim();if(!https(u)){toast("URL HTTPS inválida.");return;}
                toast("Verificando repositório…");
                worker.execute(()->{try{
                    String result=KodiCatalog.inspect(CatalogSupport.text(CatalogSupport.fetch(u,2*1024*1024)));
                    runOnUiThread(()->{if(isFinishing()||isDestroyed())return;prefs.edit().putString("kodiRepository",u).apply();new AlertDialog.Builder(this).setTitle("Resultado da verificação").setMessage(result).setPositiveButton("Fechar",null).show();});
                }catch(Exception ex){runOnUiThread(()->{if(!isDestroyed())toast("Não foi possível identificar o repositório.");});}});
            }).setNegativeButton("Cancelar",null).show();
    }
    List<Channel> parseRemoteCatalog(String data,String base)throws Exception{
        String trimmed=data.replace("\uFEFF","").trim();
        if(trimmed.startsWith("#EXTM3U"))return parse(trimmed,base);
        if(trimmed.startsWith("<"))return KodiCatalog.parse(trimmed,base);
        throw new IOException("Catálogo não compatível");
    }
    void channelDialog(){
        LinearLayout form=column();form.setPadding(dp(20),0,dp(20),0);EditText n=field("Nome do canal"),g=field("Categoria"),u=field("https://…/stream.m3u8");form.addView(n);form.addView(g);form.addView(u);
        new AlertDialog.Builder(this).setTitle("Nova transmissão").setView(form).setSingleChoiceItems(new String[]{"HLS (m3u8)","DASH (mpd)","MP4 / automático"},0,null).setPositiveButton("Salvar",(d,w)->{
            String url=u.getText().toString().trim();if(!https(url)||n.getText().toString().trim().isEmpty()){toast("Preencha o nome e uma URL HTTPS válida.");return;}
            int i=((AlertDialog)d).getListView().getCheckedItemPosition();
            String mime=i==0?"application/x-mpegURL":i==1?"application/dash+xml":"";
            merge(Collections.singletonList(new Channel(n.getText().toString().trim(),g.getText().toString().trim().isEmpty()?"Outros":g.getText().toString().trim(),url,mime)));
        }).setNegativeButton("Cancelar",null).show();
    }
    boolean https(String s){try{URI u=new URI(s);return "https".equalsIgnoreCase(u.getScheme())&&u.getHost()!=null&&u.getUserInfo()==null;}catch(Exception e){return false;}}
    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);
        if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null)return;
        Uri uri=data.getData();
        worker.execute(()->{
            try(InputStream in=getContentResolver().openInputStream(uri)){
                String name="Canal importado";
                try(android.database.Cursor cursor=getContentResolver().query(uri,new String[]{android.provider.OpenableColumns.DISPLAY_NAME},null,null,null)){
                    if(cursor!=null&&cursor.moveToFirst())name=cursor.getString(0);
                }catch(Exception ignored){}
                List<Channel> list=parseLocal(read(in),name);
                runOnUiThread(()->merge(list));
            }catch(Exception e){runOnUiThread(()->toast("Formato não compatível. Use M3U, STRM ou XML com links diretos HTTPS."));}
        });
    }
    List<Channel> parseLocal(String raw,String filename)throws Exception{
        String data=raw.replace("\uFEFF","").trim();
        if(data.startsWith("#EXTM3U"))return parse(data,null);
        if(filename.toLowerCase(Locale.ROOT).endsWith(".strm")){
            // Do not execute Kodi commands, addon URLs, or embedded playback properties.
            for(String line:data.split("\\r?\\n")){
                String url=line.trim();
                if(url.isEmpty()||url.startsWith("#"))continue;
                if(!https(url))throw new IOException("Direct HTTPS stream required");
                String name=filename.substring(0,filename.length()-5);
                return Collections.singletonList(new Channel(name,"Kodi",url,streamMime(url)));
            }
            return Collections.emptyList();
        }
        if(data.startsWith("<")){
            if(!"favourites".equals(KodiCatalog.document(data).getDocumentElement().getTagName()))return KodiCatalog.parse(data,null);
            // XML is data only. Reject DTDs and never evaluate Kodi built-in commands.
            if(data.toUpperCase(Locale.ROOT).contains("<!DOCTYPE")||data.toUpperCase(Locale.ROOT).contains("<!ENTITY"))throw new IOException("DTD not allowed");
            org.xmlpull.v1.XmlPullParser p=android.util.Xml.newPullParser();
            p.setFeature(org.xmlpull.v1.XmlPullParser.FEATURE_PROCESS_DOCDECL,false);
            p.setInput(new java.io.StringReader(data));
            ArrayList<Channel> list=new ArrayList<>();
            int event=p.getEventType();boolean rootSeen=false;
            while(event!=org.xmlpull.v1.XmlPullParser.END_DOCUMENT){
                if(event==org.xmlpull.v1.XmlPullParser.START_TAG){
                    if(!rootSeen){rootSeen=true;if(!"favourites".equals(p.getName()))throw new IOException("Expected Kodi favourites");}
                    else if(p.getDepth()==2&&"favourite".equals(p.getName())){
                        String name=p.getAttributeValue(null,"name");
                        String action=p.nextText().trim();
                        if(action.startsWith("PlayMedia(\"")&&action.endsWith("\")"))action=action.substring(11,action.length()-2);
                        if(name!=null&&!name.trim().isEmpty()&&https(action)&&!action.contains("|"))list.add(new Channel(name.trim(),"Kodi",action,streamMime(action)));
                        if(list.size()>=1000)break;
                    }
                }
                event=p.next();
            }
            return list;
        }
        throw new IOException("Unsupported catalog");
    }
    String streamMime(String url){String lower=url.toLowerCase(Locale.ROOT);return lower.contains(".m3u8")?"application/x-mpegURL":lower.contains(".mpd")?"application/dash+xml":"";}
    boolean isFavorite(Channel c){return favorites.contains(c.key())||favorites.contains(c.url);}
    CatalogSupport.Programme current(Channel c){
        List<CatalogSupport.Programme> list=programmes.get(c.id);if(list==null)return null;
        long now=System.currentTimeMillis();for(CatalogSupport.Programme p:list)if(p.start<=now&&p.stop>now)return p;return null;
    }
    void guideMenu(){
        ArrayList<Channel> available=new ArrayList<>();
        for(Channel c:channels){List<CatalogSupport.Programme> p=programmes.get(c.id);if(p!=null&&!p.isEmpty())available.add(c);}
        if(available.isEmpty()){new AlertDialog.Builder(this).setTitle("Guia de programação").setMessage("Nenhuma programação disponível. Configure o endereço XMLTV do provedor para visualizar os horários.").setPositiveButton("Configurar",(d,w)->epgDialog()).setNegativeButton("Fechar",null).show();return;}
        String[] names=new String[available.size()];for(int i=0;i<names.length;i++)names[i]=available.get(i).name;
        new AlertDialog.Builder(this).setTitle("Guia • Escolher canal").setItems(names,(d,i)->guide(available.get(i))).setNegativeButton("Fechar",null).show();
    }
    void guide(Channel c){
        List<CatalogSupport.Programme> list=programmes.get(c.id);StringBuilder b=new StringBuilder();
        long now=System.currentTimeMillis();
        java.text.DateFormat df=android.text.format.DateFormat.getTimeFormat(this);
        if(list!=null)for(CatalogSupport.Programme p:list){if(p.stop<=now)continue;b.append(df.format(new Date(p.start))).append(" – ").append(df.format(new Date(p.stop))).append("  ").append(p.title).append("\n\n");}
        new AlertDialog.Builder(this).setTitle("Programação • "+c.name).setMessage(b.length()==0?"Sem programação disponível. Configure uma fonte XMLTV com IDs correspondentes aos canais.":b.toString().trim()).setPositiveButton("Fechar",null).show();
    }
    void showLogo(Channel c,FrameLayout frame){
        if(!https(c.logo)||logoFailures.contains(c.logo))return;
        String url=c.logo;
        android.graphics.Bitmap cached=logoCache.get(url);
        if(cached!=null){displayLogo(frame,cached);return;}
        images.execute(()->{try{
            android.graphics.Bitmap b=logoCache.get(url);if(b==null){b=CatalogSupport.logo(url);if(b==null)throw new IOException();logoCache.put(url,b);}
            final android.graphics.Bitmap bitmap=b;runOnUiThread(()->{if(!isDestroyed()&&frame.isAttachedToWindow())displayLogo(frame,bitmap);});
        }catch(Exception e){runOnUiThread(()->logoFailures.add(url));}});
    }
    void displayLogo(FrameLayout f,android.graphics.Bitmap b){
        ImageView v=new ImageView(this);v.setScaleType(ImageView.ScaleType.FIT_CENTER);v.setPadding(dp(4),dp(4),dp(4),dp(4));v.setBackground(shape(0xffe6edf0,12));v.setImageBitmap(b);f.addView(v,new FrameLayout.LayoutParams(-1,-1));
    }
    void epgDialog(){
        EditText e=field("https://provedor/epg.xml.gz");e.setText(prefs.getString("epgUrl",""));
        new AlertDialog.Builder(this).setTitle("Guia de programação XMLTV").setMessage("Informe o endereço HTTPS do guia do provedor. Os IDs dos canais precisam corresponder aos tvg-id da lista M3U.").setView(e).setPositiveButton("Salvar",(d,w)->{String u=e.getText().toString().trim();if(!u.isEmpty()&&!https(u)){toast("URL HTTPS inválida.");return;}prefs.edit().putString("epgUrl",u).apply();if(u.isEmpty()){programmes.clear();deleteFile("guide.xml");refreshRows();}else sync(true);}).setNegativeButton("Cancelar",null).show();
    }
    void manageSources(){
        ArrayList<String> list=new ArrayList<>(sources);String[] labels=new String[list.size()];for(int i=0;i<list.size();i++)labels[i]=list.get(i).equals(CatalogSupport.DEFAULT_SOURCE)?"TV Livre • Brasil (padrão)":list.get(i);
        new AlertDialog.Builder(this).setTitle("Listas automáticas").setItems(labels,(d,i)->{String u=list.get(i);if(u.equals(CatalogSupport.DEFAULT_SOURCE)){toast("O catálogo padrão é atualizado automaticamente.");return;}new AlertDialog.Builder(this).setTitle("Remover esta fonte?").setMessage("Os canais dessa lista serão removidos.").setPositiveButton("Remover",(dd,ww)->{sources.remove(u);channels.removeIf(c->u.equals(c.source));save();refresh();}).setNegativeButton("Cancelar",null).show();}).setNegativeButton("Fechar",null).show();
    }
    void applySource(String source,List<Channel> list){
        if(list.isEmpty())return;
        Map<String,Channel> old=new HashMap<>();
        for(Channel c:channels)if(source.equals(c.source))old.put(c.key(),c);
        channels.removeIf(c->source.equals(c.source));
        for(Channel c:list){
            c.source=source;
            Channel previous=old.get(c.key());if(previous!=null&&favorites.remove(previous.url))favorites.add(c.key());
            boolean duplicate=false;for(Channel existing:channels)if(existing.url.equals(c.url)){duplicate=true;break;}
            if(!duplicate&&channels.size()<1500)channels.add(c);
        }
    }
    void sync(boolean force){
        if(syncing||isDestroyed())return;
        long last=prefs.getLong("lastSync",0);
        if(!force&&System.currentTimeMillis()-last<UPDATE_INTERVAL){syncStatus.setText("Catálogo atualizado • toque para atualizar");return;}
        syncing=true;syncStatus.setText("Atualizando canais…");
        List<String> snapshot=new ArrayList<>(sources);String epgUrl=prefs.getString("epgUrl","");
        worker.execute(()->{
            Map<String,List<Channel>> updates=new LinkedHashMap<>();int failures=0;
            for(String u:snapshot){try{List<Channel> list=parseRemoteCatalog(CatalogSupport.text(CatalogSupport.fetch(u,2*1024*1024)),u);if(list.isEmpty())throw new IOException();updates.put(u,list);}catch(Exception e){failures++;}}
            Map<String,List<CatalogSupport.Programme>> guide=null;byte[] guideBytes=null;
            if(!epgUrl.isEmpty()){try{guideBytes=CatalogSupport.fetch(epgUrl,16*1024*1024);guide=CatalogSupport.epg(guideBytes);}catch(Exception e){failures++;}}
            final Map<String,List<CatalogSupport.Programme>> result=guide;final byte[] data=guideBytes;final int errors=failures;
            runOnUiThread(()->{if(isDestroyed())return;syncing=false;
                for(Map.Entry<String,List<Channel>> e:updates.entrySet())if(sources.contains(e.getKey()))applySource(e.getKey(),e.getValue());
                if(result!=null&&epgUrl.equals(prefs.getString("epgUrl",""))){programmes.clear();programmes.putAll(result);try(FileOutputStream out=openFileOutput("guide.xml",MODE_PRIVATE)){out.write(data);}catch(Exception ignored){}}
                save();if(errors==0)prefs.edit().putLong("lastSync",System.currentTimeMillis()).apply();
                syncStatus.setText(errors==0?"Catálogo atualizado • toque para atualizar":"Atualização parcial • catálogo salvo");refresh();
                if(force)toast(errors==0?"Catálogo atualizado.":"Algumas fontes indisponíveis. Catálogo anterior preservado.");
            });
        });
    }
    void importRemote(String url){
        toast("Importando lista…");
        worker.execute(()->{try{
            List<Channel> list=parseRemoteCatalog(CatalogSupport.text(CatalogSupport.fetch(url,2*1024*1024)),url);
            if(list.isEmpty())throw new IOException();
            runOnUiThread(()->{if(isDestroyed())return;sources.add(url);applySource(url,list);save();category="Todos";favoriteOnly=false;refresh();toast("Lista adicionada com atualização automática.");});
        }catch(Exception e){runOnUiThread(()->toast("Catálogo indisponível ou sem links diretos. Para página Kodi, use Verificar repositório."));}});
    }
    String read(InputStream in)throws IOException{
        if(in==null)throw new IOException();ByteArrayOutputStream b=new ByteArrayOutputStream();byte[] chunk=new byte[8192];int n;while((n=in.read(chunk))!=-1){if(b.size()+n>2*1024*1024)throw new IOException("Lista muito grande");b.write(chunk,0,n);}return new String(b.toByteArray(),StandardCharsets.UTF_8);
    }
    String attr(String line,String key){Matcher m=Pattern.compile(Pattern.quote(key)+"=\"([^\"]*)\"").matcher(line);return m.find()?m.group(1):"";}
    List<Channel> parse(String raw,String base)throws Exception{
        String data=raw.replace("\uFEFF","").trim();
        if(!data.startsWith("#EXTM3U")||data.contains("#EXT-X-TARGETDURATION")||data.contains("#EXT-X-STREAM-INF")||data.contains("#EXT-X-MEDIA-SEQUENCE"))throw new IOException("Use uma lista de canais, não uma playlist de vídeo");
        ArrayList<Channel> out=new ArrayList<>();String name="",group="Outros",id="",logo="";
        for(String line:data.split("\\r?\\n")){
            line=line.trim();
            if(line.startsWith("#EXTINF:")){
                int comma=-1;boolean quoted=false;
                for(int i=0;i<line.length();i++){char ch=line.charAt(i);if(ch=='"')quoted=!quoted;else if(ch==','&&!quoted){comma=i;break;}}
                name=comma<0?"":line.substring(comma+1).trim();group=attr(line,"group-title");if(group.isEmpty())group="Outros";id=attr(line,"tvg-id");logo=attr(line,"tvg-logo");
            }else if(!line.isEmpty()&&!line.startsWith("#")&&!name.isEmpty()){
                String u=line;if(base!=null)try{u=new URI(base).resolve(line).toString();}catch(Exception ignored){}
                if(https(u)){Channel c=new Channel(name,group,u,streamMime(u));c.id=id;c.logo=https(logo)?logo:"";out.add(c);}
                name="";group="Outros";id="";logo="";if(out.size()>=1000)break;
            }
        }
        return out;
    }
    void merge(List<Channel> list){
        if(isFinishing()||isDestroyed())return;
        if(list.isEmpty()){toast("Nenhum canal HTTPS direto encontrado. Links plugin:// dependem do Kodi.");return;}HashSet<String> seen=new HashSet<>();for(Channel c:channels)seen.add(c.url);
        int n=0;for(Channel c:list){if(channels.size()>=1500)break;if(seen.add(c.url)){channels.add(c);n++;}}save();category="Todos";favoriteOnly=false;refresh();toast(n+" novos canais adicionados.");
    }
    void toast(String s){Toast.makeText(this,s,Toast.LENGTH_LONG).show();}
    @Override protected void onDestroy(){handler.removeCallbacksAndMessages(null);worker.shutdownNow();images.shutdownNow();super.onDestroy();}
}
