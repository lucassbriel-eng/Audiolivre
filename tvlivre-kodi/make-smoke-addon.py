from pathlib import Path
import sys, zipfile
dest=Path(sys.argv[1])/"plugin.video.tvlivre.smoke-1.0.0.zip"
addon="""<addon id="plugin.video.tvlivre.smoke" name="TV Livre - Teste do motor" version="1.0.0" provider-name="TV Livre">
<requires><import addon="xbmc.python" version="3.0.0"/></requires>
<extension point="xbmc.python.pluginsource" library="default.py"><provides>video</provides></extension>
<extension point="xbmc.addon.metadata"><summary lang="pt_BR">Teste de execução Python e reprodução HLS</summary><platform>all</platform><license>MIT</license></extension></addon>"""
script="""import sys
import xbmcgui
import xbmcplugin
handle=int(sys.argv[1])
item=xbmcgui.ListItem(label="Big Buck Bunny - HLS de demonstração")
item.setProperty("IsPlayable","true")
xbmcplugin.addDirectoryItem(handle,"https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8",item,False)
xbmcplugin.endOfDirectory(handle)
"""
with zipfile.ZipFile(dest,"w",zipfile.ZIP_DEFLATED) as z:
    z.writestr("plugin.video.tvlivre.smoke/addon.xml",addon)
    z.writestr("plugin.video.tvlivre.smoke/default.py",script)
