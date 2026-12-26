package com.liskovsoft.smartyoutubetv2.tv.ui.browse;

import android.app.*;
import android.widget.Toast;
import android.content.Context;
import com.liskovsoft.smartyoutubetv2.common.prefs.PlayerData;
import com.liskovsoft.smartyoutubetv2.common.prefs.MainUIData;
import com.liskovsoft.smartyoutubetv2.common.exoplayer.selector.FormatItem;
import com.liskovsoft.smartyoutubetv2.common.app.models.playback.manager.PlayerEngine;
import com.liskovsoft.smartyoutubetv2.common.exoplayer.controller.SalaStats;

final class SalaMenu {
    static void open(final Activity a) {
        final PlayerData data=PlayerData.instance(a);
        final String[] choices={"Qualidade de vídeo","Tamanho das legendas","Temporizador","Tamanho dos cartões","Diagnóstico de reprodução","Armazenamento"};
        select(a,"YouTube Sala 3",choices,i->{
            switch(i){
                case 0: quality(a,data);break;
                case 1: select(a,"Tamanho das legendas",new String[]{"80%","100%","125%","150%","175%"},n->{
                    data.setSubtitleScale(new float[]{.8f,1f,1.25f,1.5f,1.75f}[n]);
                    note(a,"Ajuste salvo para os próximos vídeos");
                });break;
                case 2: select(a,"Pausa por inatividade",new String[]{"Desligada","30 minutos","1 hora","2 horas","4 horas","6 horas"},n->{
                    data.setSleepTimerHours(new float[]{0,.5f,1,2,4,6}[n]);
                    note(a,"Temporizador salvo");
                });break;
                case 3: select(a,"Cartões da página inicial",new String[]{"Compactos","Padrão","Grandes"},n->{
                    MainUIData.instance(a).setVideoGridScale(new float[]{.9f,1.1f,1.3f}[n]);
                    note(a,"Reabra o aplicativo para aplicar");
                });break;
                case 4: report(a,data);break;
                case 5: new AlertDialog.Builder(a).setTitle("Armazenamento")
                    .setMessage("Limpar miniaturas em cache? Contas e preferências serão mantidas. Meta de armazenamento do app: 300 MB.")
                    .setNegativeButton("Cancelar",null).setPositiveButton("Limpar",(dlg,j)->Espaco.check(a,true)).show();break;
            }
        });
    }
    interface Choice {void run(int i);}
    static void select(Activity a,String title,String[] labels,Choice callback){
        AlertDialog dlg=new AlertDialog.Builder(a).setTitle(title).setItems(labels,(d,i)->callback.run(i)).create();
        dlg.setOnShowListener(ignored->{
            android.widget.ListView list=dlg.getListView();
            list.requestFocusFromTouch();
            list.setSelection(0);
        });
        dlg.show();
    }
    static void note(Activity a,String s){Toast.makeText(a,s,Toast.LENGTH_SHORT).show();}
    static void quality(Activity a,PlayerData data){
        String[] names={"Automática • player","Economia • 360p","Equilibrada • 720p","Full HD • 1080p","Padrão do aparelho"};
        select(a,"Preferência para novos vídeos",names,n->{
            FormatItem[] formats={FormatItem.VIDEO_AUTO,FormatItem.VIDEO_SD_AVC_30,FormatItem.VIDEO_HD_AVC_30,FormatItem.VIDEO_FHD_AVC_30,data.getDefaultVideoFormat()};
            data.setTempVideoFormat(null);
            data.setFormat(formats[n]);
            boolean small=((ActivityManager)a.getSystemService(Context.ACTIVITY_SERVICE)).isLowRamDevice();
            data.setVideoBufferType(small||n==1?PlayerEngine.BUFFER_LOW:PlayerEngine.BUFFER_MEDIUM);
            a.getSharedPreferences("sala3",0).edit().putString("preset",names[n]).apply();
            note(a,"Preferência salva. O formato depende do vídeo e do aparelho.");
        });
    }
    static void report(Activity a,PlayerData data){
        ActivityManager.MemoryInfo mem=new ActivityManager.MemoryInfo();
        ((ActivityManager)a.getSystemService(Context.ACTIVITY_SERVICE)).getMemoryInfo(mem);
        String msg="Último perfil escolhido aqui: "+a.getSharedPreferences("sala3",0).getString("preset","Padrão do aparelho")+
            "\nLegendas: "+Math.round(data.getSubtitleScale()*100)+"%"+
            "\nMemória disponível: "+(mem.availMem/1048576)+" MiB"+
            "\nEspaço livre: "+(a.getCacheDir().getUsableSpace()/1048576)+" MiB\n\n"+SalaStats.report();
        new AlertDialog.Builder(a).setTitle("Diagnóstico local").setMessage(msg)
            .setPositiveButton("Fechar",null).setNeutralButton("Zerar contadores",(d,i)->SalaStats.reset()).show();
    }
}
