package br.com.tvlivre;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Picture;
import android.util.Xml;
import org.xmlpull.v1.XmlPullParser;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.*;
import java.util.zip.GZIPInputStream;
import com.caverock.androidsvg.SVG;

final class CatalogSupport {
    static final String DEFAULT_SOURCE="https://raw.githubusercontent.com/lucassbriel-eng/Audiolivre/main/tvlivre/catalog/brasil.m3u";
    static boolean https(String s) {
        try { URI u=new URI(s); return "https".equalsIgnoreCase(u.getScheme())&&u.getHost()!=null&&u.getUserInfo()==null; }
        catch(Exception e){return false;}
    }
    static byte[] read(InputStream in,int max)throws IOException {
        if(in==null)throw new IOException("Fonte vazia");
        ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] chunk=new byte[8192];int n;
        while((n=in.read(chunk))!=-1){if(out.size()+n>max)throw new IOException("Fonte grande demais");out.write(chunk,0,n);}
        return out.toByteArray();
    }
    static byte[] fetch(String url,int max)throws IOException {
        for(int i=0;i<4;i++){
            if(!https(url))throw new IOException("HTTPS obrigatório");
            HttpURLConnection c=(HttpURLConnection)new URL(url).openConnection();
            try{
                c.setConnectTimeout(8000);c.setReadTimeout(12000);c.setInstanceFollowRedirects(false);
                int status=c.getResponseCode();
                if(status>=300&&status<400){String next=c.getHeaderField("Location");if(next==null)throw new IOException("Redirecionamento inválido");url=new URL(new URL(url),next).toString();continue;}
                if(status!=200)throw new IOException("HTTP "+status);
                try(InputStream in=c.getInputStream()){return read(in,max);}
            }finally{c.disconnect();}
        }
        throw new IOException("Redirecionamentos demais");
    }
    static String text(byte[] b){return new String(b,StandardCharsets.UTF_8);}
    static Bitmap logo(String url)throws Exception{
        byte[] bytes=fetch(url,512*1024);
        if(url.toLowerCase(Locale.ROOT).contains(".svg")||text(Arrays.copyOf(bytes,Math.min(bytes.length,300))).contains("<svg")){
            SVG svg=SVG.getFromInputStream(new ByteArrayInputStream(bytes));
            Picture pic=svg.renderToPicture(160,160);
            Bitmap b=Bitmap.createBitmap(160,160,Bitmap.Config.ARGB_8888);new Canvas(b).drawPicture(pic);return b;
        }
        BitmapFactory.Options o=new BitmapFactory.Options();o.inJustDecodeBounds=true;BitmapFactory.decodeByteArray(bytes,0,bytes.length,o);
        if(o.outWidth<=0||o.outHeight<=0||o.outWidth>8192||o.outHeight>8192)return null;
        o.inSampleSize=1;while(Math.max(o.outWidth,o.outHeight)/o.inSampleSize>256)o.inSampleSize*=2;
        o.inJustDecodeBounds=false;return BitmapFactory.decodeByteArray(bytes,0,bytes.length,o);
    }
    static final class Programme {
        final String title; final long start,stop;
        Programme(String t,long a,long b){title=t;start=a;stop=b;}
    }
    static long time(String value)throws Exception {
        if(value==null)throw new IllegalArgumentException();
        SimpleDateFormat f=new SimpleDateFormat("yyyyMMddHHmmss Z",Locale.ROOT);
        f.setLenient(false);
        String v=value.trim();
        if(v.length()==14)v+=" +0000";
        return f.parse(v).getTime();
    }
    static Map<String,List<Programme>> epg(byte[] bytes)throws Exception{
        if(bytes.length>=2&&(bytes[0]&255)==31&&(bytes[1]&255)==139){
            try(InputStream gz=new GZIPInputStream(new ByteArrayInputStream(bytes))){bytes=read(gz,16*1024*1024);}
        }
        String xml=text(bytes);
        String upper=xml.toUpperCase(Locale.ROOT);
        if(upper.contains("<!DOCTYPE")||upper.contains("<!ENTITY"))throw new IOException("DTD não permitido");
        XmlPullParser p=Xml.newPullParser();p.setFeature(XmlPullParser.FEATURE_PROCESS_DOCDECL,false);p.setInput(new StringReader(xml));
        HashMap<String,List<Programme>> result=new HashMap<>();
        long now=System.currentTimeMillis();int total=0;boolean root=false;
        for(int event=p.getEventType();event!=XmlPullParser.END_DOCUMENT;event=p.next()){
            if(event!=XmlPullParser.START_TAG)continue;
            if(!root){root=true;if(!"tv".equals(p.getName()))throw new IOException("Formato XMLTV esperado");continue;}
            if(!"programme".equals(p.getName())||p.getDepth()!=2)continue;
            String id=p.getAttributeValue(null,"channel"),a=p.getAttributeValue(null,"start"),b=p.getAttributeValue(null,"stop"),title="";
            int depth=p.getDepth();
            while(p.next()!=XmlPullParser.END_DOCUMENT){
                if(p.getEventType()==XmlPullParser.END_TAG&&p.getDepth()==depth)break;
                if(p.getEventType()==XmlPullParser.START_TAG&&p.getDepth()==depth+1&&"title".equals(p.getName())){
                    String t=p.nextText().trim();if(title.isEmpty())title=t;
                }
            }
            try{
                long start=time(a),stop=time(b);
                if(id!=null&&!title.isEmpty()&&stop>now-3600000L&&start<now+86400000L&&stop>start){
                    result.computeIfAbsent(id,k->new ArrayList<>()).add(new Programme(title,start,stop));
                    if(++total>=20000)break;
                }
            }catch(Exception ignored){}
        }
        for(List<Programme> items:result.values())Collections.sort(items,(a,b)->Long.compare(a.start,b.start));
        return result;
    }
}
