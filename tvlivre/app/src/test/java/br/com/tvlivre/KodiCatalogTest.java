package br.com.tvlivre;
import org.junit.Test;
import static org.junit.Assert.*;
public class KodiCatalogTest {
    @Test public void directCatalog()throws Exception{
        String xml="<items><item><title>Canal teste</title><link>live.m3u8</link><category>Educação</category><id>test</id></item><item><title>Addon</title><link>plugin://test/</link></item></items>";
        java.util.List<MainActivity.Channel> items=KodiCatalog.parse(xml,"https://example.org/list.xml");
        assertEquals(1,items.size());assertEquals("https://example.org/live.m3u8",items.get(0).url);assertEquals("test",items.get(0).id);
    }
    @Test public void manifestsNotPlayable()throws Exception{
        String xml="<addons><addon id=\"plugin.video.test\" version=\"1.0\"/></addons>";
        assertTrue(KodiCatalog.inspect(xml).contains("plugin.video.test"));
        try{KodiCatalog.parse(xml,null);fail("Manifest should not be treated as channel list");}catch(java.io.IOException expected){}
    }
    @Test public void htmlRepository()throws Exception{
        assertTrue(KodiCatalog.inspect("<!doctype html><html><a href=\"matrix/\">Matrix</a><a href=\"matrix/repo.zip\">Repo</a></html>").contains("repo.zip"));
    }
    @Test public void refusesExternalEntity()throws Exception{
        try{KodiCatalog.parse("<!DOCTYPE items [<!ENTITY x SYSTEM \"file:///etc/passwd\">]><items/>",null);fail("DTD accepted");}catch(java.io.IOException expected){}
    }
}
