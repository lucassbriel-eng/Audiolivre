package br.com.tvlivre;

import java.io.*;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import javax.xml.parsers.DocumentBuilderFactory;
import org.w3c.dom.*;
import org.xml.sax.InputSource;

/** Data-only interoperability. Never executes add-on code or resolves protected URLs. */
final class KodiCatalog {
    static Document document(String data)throws Exception{
        String upper=data.toUpperCase(Locale.ROOT);
        if(upper.contains("<!DOCTYPE")||upper.contains("<!ENTITY"))throw new IOException("XML com DTD não permitido");
        DocumentBuilderFactory f=DocumentBuilderFactory.newInstance();
        f.setNamespaceAware(false);f.setExpandEntityReferences(false);
        return f.newDocumentBuilder().parse(new InputSource(new StringReader(data)));
    }
    static String child(Element e,String... tags){
        NodeList nodes=e.getChildNodes();
        for(String tag:tags)for(int i=0;i<nodes.getLength();i++){
            Node n=nodes.item(i);if(n instanceof Element&&tag.equalsIgnoreCase(n.getNodeName()))return n.getTextContent().trim();
        }
        return "";
    }
    static String resolve(String base,String value){
        if(value==null||value.trim().isEmpty())return "";
        try{String u=base==null?value.trim():new URI(base).resolve(value.trim()).toString();return CatalogSupport.https(u)?u:"";}catch(Exception e){return "";}
    }
    static List<MainActivity.Channel> parse(String data,String base)throws Exception{
        Document doc=document(data);
        Element root=doc.getDocumentElement();
        if(!Arrays.asList("items","channels","playlist","catalog","catalogue","root","item","channel").contains(root.getTagName().toLowerCase(Locale.ROOT)))throw new IOException("Catálogo XML não compatível");
        NodeList nodes=doc.getElementsByTagName("*");
        ArrayList<MainActivity.Channel> out=new ArrayList<>();
        for(int i=0;i<nodes.getLength()&&out.size()<1000;i++){
            Element e=(Element)nodes.item(i);
            if(!"item".equalsIgnoreCase(e.getTagName())&&!"channel".equalsIgnoreCase(e.getTagName()))continue;
            String name=child(e,"title","name"),url=resolve(base,child(e,"link","url","stream_url","stream"));
            if(name.isEmpty()||url.isEmpty()||url.contains("|"))continue;
            String path=new URI(url).getPath().toLowerCase(Locale.ROOT);
            String mime=path.endsWith(".m3u8")?"application/x-mpegURL":path.endsWith(".mpd")?"application/dash+xml":path.endsWith(".mp4")?"video/mp4":"";
            if(mime.isEmpty())continue;
            String group=child(e,"category","group","genre");if(group.isEmpty())group="Kodi";
            name=name.replaceAll("(?i)\\[/?(?:B|I|COLOR)(?: [^\\]]+)?\\]","").trim();
            if(name.isEmpty())continue;
            MainActivity.Channel c=new MainActivity.Channel(name,group,url,mime);
            c.id=child(e,"tvg-id","id");c.logo=resolve(base,child(e,"thumbnail","logo","icon"));out.add(c);
        }
        return out;
    }
    static String inspect(String data)throws Exception{
        String head=data.trim().toLowerCase(Locale.ROOT);
        if(head.startsWith("<!doctype html")||head.startsWith("<html")||head.contains("<html ")){
            Matcher m=Pattern.compile("(?i)href\\s*=\\s*['\"]([^'\"]+)['\"]").matcher(data);
            LinkedHashSet<String> folders=new LinkedHashSet<>(),packages=new LinkedHashSet<>();
            while(m.find()&&folders.size()+packages.size()<40){
                String href=m.group(1);String lower=href.toLowerCase(Locale.ROOT);
                if(lower.endsWith(".zip"))packages.add(href.substring(href.lastIndexOf('/')+1));
                else if(lower.endsWith("/")&&!href.contains(":")&&!href.startsWith("#")&&!href.startsWith(".."))folders.add(href);
            }
            if(folders.isEmpty()&&packages.isEmpty()&&!head.contains("kodi"))throw new IOException("Página não reconhecida como repositório Kodi");
            StringBuilder b=new StringBuilder("Página de repositório identificada. Não é um catálogo de canais.");
            for(String folder:folders)b.append("\n• Pasta: ").append(folder);
            for(String zip:packages)b.append("\n• Pacote: ").append(zip);
            return b.append("\n\nOs pacotes Python precisam do ambiente Kodi; não são executados pelo TV Livre.").toString();
        }
        Document doc=document(data);Element root=doc.getDocumentElement();
        if(!"addons".equals(root.getTagName())&&!"addon".equals(root.getTagName()))throw new IOException("Manifesto Kodi esperado");
        NodeList list=doc.getElementsByTagName("addon");StringBuilder b=new StringBuilder("Manifesto de complementos Kodi identificado:");
        for(int i=0;i<list.getLength()&&i<40;i++){
            Element e=(Element)list.item(i);b.append("\n• ").append(e.getAttribute("id")).append("  ").append(e.getAttribute("version"));
        }
        return b.append("\n\nManifestos não contêm necessariamente transmissões. Nenhum código foi executado.").toString();
    }
}
