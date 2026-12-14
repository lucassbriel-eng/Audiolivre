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
    SharedPreferences prefs;
    LinearLayout root, rows, chips;
    EditText search;
    TextView count, allTab, favTab;
    String category="Todos";
    boolean favoriteOnly=false;
    static final int PICK=11;
    static class Channel {
        String name,group,url,mime;
        Channel(String n,String g,String u,String m){name=n;group=g;url=u;mime=m;}
    }
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);
        prefs=getSharedPreferences("catalog",MODE_PRIVATE);
        favorites.addAll(prefs.getStringSet("favorites",Collections.emptySet()));
        load(); build(); refresh();
    }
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
        root.addView(header);gap(root,16);
        LinearLayout hero=column();hero.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{0xff164137,0xff182b43}));hero.setPadding(dp(16),dp(14),dp(16),dp(14));
        ((GradientDrawable)hero.getBackground()).setCornerRadius(dp(20));
        hero.addView(text("●  TV E STREAMING",12,GREEN,true));gap(hero,5);
        hero.addView(text("Assista sem distrações",21,TEXT,true));gap(hero,3);
        hero.addView(text("Player nativo • Qualidade adaptativa • Sem anúncios próprios",13,MUTED,false));
        root.addView(hero);gap(root,14);
        search=new EditText(this);search.setSingleLine(true);search.setHint("Buscar canal ou categoria");search.setTextSize(16);search.setTextColor(TEXT);search.setHintTextColor(MUTED);search.setPadding(dp(15),0,dp(15),0);search.setBackground(shape(CARD,14));
        root.addView(search,new LinearLayout.LayoutParams(-1,dp(48)));
        search.addTextChangedListener(new TextWatcher(){public void beforeTextChanged(CharSequence s,int a,int c,int f){}public void onTextChanged(CharSequence s,int a,int b,int c){refreshRows();}public void afterTextChanged(Editable e){}});
        gap(root,10);
        HorizontalScrollView scroll=new HorizontalScrollView(this);scroll.setHorizontalScrollBarEnabled(false);chips=horizontal();scroll.addView(chips);root.addView(scroll,new LinearLayout.LayoutParams(-1,dp(52)));
        count=text("",14,MUTED,true);root.addView(count);gap(root,8);
        ScrollView list=new ScrollView(this);list.setFillViewport(false);rows=column();list.addView(rows);root.addView(list,new LinearLayout.LayoutParams(-1,0,1));
        gap(root,6);
        LinearLayout nav=horizontal();
        allTab=action("▣  Canais",GREEN,BG,()->{favoriteOnly=false;category="Todos";refresh();});
        favTab=action("☆  Favoritos",CARD,TEXT,()->{favoriteOnly=true;category="Todos";refresh();});
        nav.addView(allTab,new LinearLayout.LayoutParams(0,dp(50),1));View space=new View(this);nav.addView(space,new LinearLayout.LayoutParams(dp(8),1));nav.addView(favTab,new LinearLayout.LayoutParams(0,dp(50),1));root.addView(nav);
    }
    void load(){
        try{JSONArray a=new JSONArray(prefs.getString("channels","[]"));for(int i=0;i<a.length();i++){JSONObject j=a.getJSONObject(i);channels.add(new Channel(j.getString("name"),j.getString("group"),j.getString("url"),j.optString("mime")));}}catch(Exception ignored){}
        if(channels.isEmpty()){
            channels.add(new Channel("Big Buck Bunny • teste","Demonstração","https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8","application/x-mpegURL"));
            channels.add(new Channel("HLS • teste de qualidade","Demonstração","https://test-streams.mux.dev/test_001/stream.m3u8","application/x-mpegURL"));
        }
    }
    void save(){
        JSONArray a=new JSONArray();for(Channel c:channels){try{JSONObject j=new JSONObject();j.put("name",c.name);j.put("group",c.group);j.put("url",c.url);j.put("mime",c.mime);a.put(j);}catch(Exception ignored){}}
        prefs.edit().putString("channels",a.toString()).putStringSet("favorites",new HashSet<>(favorites)).apply();
    }
    void refresh(){
        chips.removeAllViews();
        LinkedHashSet<String> groups=new LinkedHashSet<>();groups.add("Todos");for(Channel c:channels)groups.add(c.group);
        for(String g:groups){TextView t=action(g,g.equals(category)?GREEN:CARD,g.equals(category)?BG:TEXT,()->{category=g;refresh();});LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-2,dp(44));p.setMargins(0,0,dp(8),0);chips.addView(t,p);}
        allTab.setBackground(shape(favoriteOnly?CARD:GREEN,14));allTab.setTextColor(favoriteOnly?TEXT:BG);
        favTab.setBackground(shape(favoriteOnly?GREEN:CARD,14));favTab.setTextColor(favoriteOnly?BG:TEXT);refreshRows();
    }
    void refreshRows(){
        if(rows==null)return;
        rows.removeAllViews();int n=0;String q=search.getText().toString().trim().toLowerCase(Locale.ROOT);
        for(Channel c:channels){
            if(favoriteOnly&&!favorites.contains(c.url))continue;
            if(!category.equals("Todos")&&!category.equals(c.group))continue;
            if(!(c.name+" "+c.group).toLowerCase(Locale.ROOT).contains(q))continue;
            n++;LinearLayout item=horizontal();item.setPadding(dp(12),dp(10),dp(8),dp(10));item.setBackground(shape(CARD,16));
            TextView icon=text(c.group.equals("Demonstração")?"▶":initial(c.name),21,GREEN,true);icon.setGravity(Gravity.CENTER);icon.setBackground(shape(0xff223d42,12));item.addView(icon,new LinearLayout.LayoutParams(dp(54),dp(54)));
            LinearLayout labels=column();labels.setPadding(dp(12),0,dp(4),0);TextView name=text(c.name,16,TEXT,true);name.setMaxLines(2);labels.addView(name);labels.addView(text(c.group.equals("Demonstração")?"Vídeo de teste • HLS":c.group+" • Fonte importada",13,MUTED,false));item.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
            boolean starred=favorites.contains(c.url);TextView star=action(starred?"★":"☆",CARD,starred?GREEN:MUTED,()->{if(!favorites.add(c.url))favorites.remove(c.url);save();refreshRows();});star.setTextSize(24);star.setContentDescription((starred?"Remover de":"Adicionar a")+" favoritos: "+c.name);item.addView(star,new LinearLayout.LayoutParams(dp(48),dp(48)));
            item.setOnClickListener(v->play(c));item.setOnLongClickListener(v->{new AlertDialog.Builder(this).setTitle(c.name).setItems(new String[]{"Assistir","Remover da lista"},(d,i)->{if(i==0)play(c);else{channels.remove(c);favorites.remove(c.url);save();refresh();}}).show();return true;});
            item.setFocusable(true);item.setContentDescription("Assistir "+c.name);
            LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);p.bottomMargin=dp(8);rows.addView(item,p);
        }
        count.setText((favoriteOnly?"Favoritos":"Catálogo")+"  •  "+n+(n==1?" item":" itens"));
        if(n==0){TextView t=text(favoriteOnly?"Marque um canal com a estrela para encontrá-lo aqui.":"Nenhum canal encontrado. Adicione uma fonte ou altere a busca.",16,MUTED,false);t.setPadding(dp(14),dp(26),dp(14),dp(26));rows.addView(t);}
    }
    String initial(String s){return s.isEmpty()?"TV":s.substring(0,Math.min(2,s.length())).toUpperCase(Locale.ROOT);}
    void play(Channel c){startActivity(new Intent(this,PlayerActivity.class).putExtra("name",c.name).putExtra("url",c.url).putExtra("mime",c.mime));}
    void sourceMenu(){
        new AlertDialog.Builder(this).setTitle("Adicionar fonte autorizada").setItems(new String[]{"Importar M3U, STRM ou favoritos do Kodi","Importar lista M3U por URL HTTPS","Adicionar transmissão HLS/DASH/MP4"},(d,i)->{
            if(i==0){Intent it=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");startActivityForResult(it,PICK);}
            else if(i==1)urlDialog();else channelDialog();
        }).setNegativeButton("Cancelar",null).show();
    }
    EditText field(String hint){EditText e=new EditText(this);e.setHint(hint);e.setSingleLine(true);return e;}
    void urlDialog(){
        EditText e=field("https://provedor/lista.m3u");new AlertDialog.Builder(this).setTitle("Lista de canais").setMessage("Informe a URL HTTPS da lista M3U fornecida pelo seu provedor autorizado.").setView(e).setPositiveButton("Importar",(d,w)->{String u=e.getText().toString().trim();if(!https(u)){toast("Informe uma URL HTTPS válida.");return;}importRemote(u);}).setNegativeButton("Cancelar",null).show();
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
            }catch(Exception e){runOnUiThread(()->toast("Formato não compatível. Use M3U, STRM HTTPS ou favoritos XML com links diretos."));}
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
    void importRemote(String url){
        toast("Importando lista…");
        worker.execute(()->{HttpURLConnection conn=null;try{
            conn=(HttpURLConnection)new URL(url).openConnection();conn.setConnectTimeout(10000);conn.setReadTimeout(15000);conn.setInstanceFollowRedirects(false);int status=conn.getResponseCode();if(status!=200)throw new IOException("HTTP "+status);
            String data;try(InputStream in=conn.getInputStream()){data=read(in);}
            List<Channel> list=parse(data,url);runOnUiThread(()->merge(list));
        }catch(Exception e){runOnUiThread(()->toast("Falha ao importar. Verifique a URL e a conexão."));}finally{if(conn!=null)conn.disconnect();}});
    }
    String read(InputStream in)throws IOException{
        if(in==null)throw new IOException();ByteArrayOutputStream b=new ByteArrayOutputStream();byte[] chunk=new byte[8192];int n;while((n=in.read(chunk))!=-1){if(b.size()+n>2*1024*1024)throw new IOException("Lista muito grande");b.write(chunk,0,n);}return new String(b.toByteArray(),StandardCharsets.UTF_8);
    }
    List<Channel> parse(String raw,String base)throws Exception{
        String data=raw.replace("\uFEFF","").trim();if(!data.startsWith("#EXTM3U")||data.contains("#EXT-X-"))throw new IOException("Use uma lista de canais, não uma playlist de vídeo");
        ArrayList<Channel> out=new ArrayList<>();String name="",group="Outros";Pattern pattern=Pattern.compile("group-title=\"([^\"]+)\"");
        for(String line:data.split("\\r?\\n")){line=line.trim();if(line.startsWith("#EXTINF:")){int comma=line.indexOf(',');name=comma<0?"":line.substring(comma+1).trim();Matcher m=pattern.matcher(line);group=m.find()?m.group(1):"Outros";}
            else if(!line.isEmpty()&&!line.startsWith("#")&&!name.isEmpty()){String u=line;if(base!=null)try{u=new URI(base).resolve(line).toString();}catch(Exception ignored){}if(https(u)){String lower=u.toLowerCase(Locale.ROOT);String mime=lower.contains(".m3u8")?"application/x-mpegURL":lower.contains(".mpd")?"application/dash+xml":"";out.add(new Channel(name,group,u,mime));}name="";group="Outros";if(out.size()>=1000)break;}}
        return out;
    }
    void merge(List<Channel> list){
        if(isFinishing()||isDestroyed())return;
        if(list.isEmpty()){toast("Nenhum canal HTTPS direto encontrado. Links plugin:// dependem do Kodi.");return;}HashSet<String> seen=new HashSet<>();for(Channel c:channels)seen.add(c.url);
        int n=0;for(Channel c:list){if(channels.size()>=1500)break;if(seen.add(c.url)){channels.add(c);n++;}}save();category="Todos";favoriteOnly=false;refresh();toast(n+" novos canais adicionados.");
    }
    void toast(String s){Toast.makeText(this,s,Toast.LENGTH_LONG).show();}
    @Override protected void onDestroy(){worker.shutdownNow();super.onDestroy();}
}
