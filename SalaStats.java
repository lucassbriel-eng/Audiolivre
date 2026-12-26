package com.liskovsoft.smartyoutubetv2.common.exoplayer.controller;
import android.os.SystemClock;

public final class SalaStats {
    private static int stalls,errors;
    private static long start=-1,duration;
    public static synchronized void change(boolean waiting){
        if(waiting && start<0){start=SystemClock.elapsedRealtime();stalls++;}
        if(!waiting && start>=0){duration+=SystemClock.elapsedRealtime()-start;start=-1;}
    }
    public static synchronized void error(){errors++;change(false);}
    public static synchronized void reset(){stalls=errors=0;start=-1;duration=0;}
    public static synchronized String report(){
        long ms=duration+(start<0?0:SystemClock.elapsedRealtime()-start);
        return "Desde a abertura ou última limpeza\nEsperas de vídeo: "+stalls+
            " (inclui início e saltos)\nTempo de espera: "+ms/1000+" s\nErros do player: "+errors;
    }
}
