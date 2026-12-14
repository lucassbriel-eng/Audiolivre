package br.com.tvlivre;

import android.app.Activity;
import android.app.AlertDialog;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.*;
import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.common.VideoSize;
import androidx.media3.common.util.UnstableApi;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.ui.PlayerView;
import androidx.media3.ui.AspectRatioFrameLayout;

@UnstableApi
public class PlayerActivity extends Activity {
    private ExoPlayer player;
    private PlayerView view;
    private TextView status, resolution, quality;
    private ProgressBar progress;
    private LinearLayout errorBox, toolbar;
    private MediaItem item;
    private int selection=0;
    private final String[] names={"Automática","480p","720p HD","1080p Full HD","2160p 4K"};
    private final int[] widths={Integer.MAX_VALUE,854,1280,1920,3840};
    private final int[] heights={Integer.MAX_VALUE,480,720,1080,2160};
    private boolean error=false;
    int dp(int value){return Math.round(value*getResources().getDisplayMetrics().density);}
    TextView label(String s,int size,int color){TextView v=new TextView(this);v.setText(s);v.setTextColor(color);v.setTextSize(size);return v;}
    GradientDrawable rounded(int c){GradientDrawable d=new GradientDrawable();d.setColor(c);d.setCornerRadius(dp(12));return d;}
    TextView button(String text,Runnable run){TextView v=label(text,15,Color.WHITE);v.setGravity(Gravity.CENTER);v.setTypeface(Typeface.DEFAULT,Typeface.BOLD);v.setPadding(dp(16),0,dp(16),0);v.setMinHeight(dp(48));v.setBackground(rounded(0xcc182335));v.setOnClickListener(w->run.run());v.setFocusable(true);return v;}
    @Override protected void onCreate(Bundle state){
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        immersive();
        String name=getIntent().getStringExtra("name"),url=getIntent().getStringExtra("url"),mime=getIntent().getStringExtra("mime");
        if(url==null||!url.startsWith("https://")){finish();return;}
        MediaItem.Builder mb=new MediaItem.Builder().setUri(url);if(mime!=null&&!mime.isEmpty())mb.setMimeType(mime);item=mb.build();
        FrameLayout root=new FrameLayout(this);root.setBackgroundColor(Color.BLACK);setContentView(root);
        view=new PlayerView(this);view.setResizeMode(AspectRatioFrameLayout.RESIZE_MODE_FIT);view.setUseController(true);view.setControllerShowTimeoutMs(4000);root.addView(view,new FrameLayout.LayoutParams(-1,-1));
        toolbar=new LinearLayout(this);toolbar.setOrientation(LinearLayout.HORIZONTAL);toolbar.setGravity(Gravity.CENTER_VERTICAL);toolbar.setPadding(dp(12),dp(10),dp(12),dp(8));toolbar.setBackground(new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xe6000000,0x00000000}));
        toolbar.addView(button("‹ Voltar",this::finish));
        LinearLayout titles=new LinearLayout(this);titles.setOrientation(LinearLayout.VERTICAL);titles.setPadding(dp(14),0,dp(8),0);
        TextView title=label(name==null?"TV Livre":name,18,Color.WHITE);title.setMaxLines(2);title.setTypeface(Typeface.DEFAULT,Typeface.BOLD);titles.addView(title);
        resolution=label("Conectando…",12,0xffaab9cb);titles.addView(resolution);toolbar.addView(titles,new LinearLayout.LayoutParams(0,-2,1));
        quality=button("Qualidade: Auto",this::selectQuality);toolbar.addView(quality);
        FrameLayout.LayoutParams top=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP);root.addView(toolbar,top);
        view.setControllerVisibilityListener((PlayerView.ControllerVisibilityListener) visibility->toolbar.setVisibility(visibility));
        progress=new ProgressBar(this);FrameLayout.LayoutParams pp=new FrameLayout.LayoutParams(dp(44),dp(44),Gravity.CENTER);root.addView(progress,pp);
        errorBox=new LinearLayout(this);errorBox.setOrientation(LinearLayout.VERTICAL);errorBox.setGravity(Gravity.CENTER);errorBox.setPadding(dp(24),dp(18),dp(24),dp(18));errorBox.setBackground(rounded(0xee182335));errorBox.setVisibility(View.GONE);
        status=label("Transmissão indisponível",18,Color.WHITE);status.setGravity(Gravity.CENTER);errorBox.addView(status);
        TextView retry=button("Tentar novamente",this::retry);LinearLayout.LayoutParams rp=new LinearLayout.LayoutParams(-2,dp(48));rp.topMargin=dp(12);errorBox.addView(retry,rp);
        FrameLayout.LayoutParams ep=new FrameLayout.LayoutParams(-2,-2,Gravity.CENTER);ep.setMargins(dp(24),dp(24),dp(24),dp(24));root.addView(errorBox,ep);
        player=new ExoPlayer.Builder(this).build();view.setPlayer(player);
        player.addListener(new Player.Listener(){
            @Override public void onPlaybackStateChanged(int s){progress.setVisibility(!error&&s==Player.STATE_BUFFERING?View.VISIBLE:View.GONE);if(s==Player.STATE_READY&&!error&&player.getVideoSize().height==0)resolution.setText(player.isCurrentMediaItemLive()?"Ao vivo":"Reprodução");}
            @Override public void onVideoSizeChanged(VideoSize size){if(size.height>0)resolution.setText((player.isCurrentMediaItemLive()?"Ao vivo · ":"")+size.width+" × "+size.height);}
            @Override public void onPlayerError(PlaybackException e){error=true;progress.setVisibility(View.GONE);errorBox.setVisibility(View.VISIBLE);status.setText("Não foi possível reproduzir esta fonte.\nVerifique a conexão ou a disponibilidade do canal.");view.showController();}
        });
        retry();
    }
    void selectQuality(){
        new AlertDialog.Builder(this).setTitle("Qualidade máxima").setSingleChoiceItems(names,selection,(d,i)->{
            selection=i;player.setTrackSelectionParameters(player.getTrackSelectionParameters().buildUpon().setMaxVideoSize(widths[i],heights[i]).build());
            quality.setText("Qualidade: "+(i==0?"Auto":names[i]));d.dismiss();
        }).setNegativeButton("Cancelar",null).show();
    }
    void retry(){
        if(player==null)return;error=false;errorBox.setVisibility(View.GONE);progress.setVisibility(View.VISIBLE);player.setMediaItem(item);player.prepare();player.play();
    }
    void immersive(){getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);}
    @Override public void onWindowFocusChanged(boolean focused){super.onWindowFocusChanged(focused);if(focused)immersive();}
    @Override protected void onStop(){if(player!=null)player.pause();super.onStop();}
    @Override protected void onDestroy(){if(view!=null)view.setPlayer(null);if(player!=null){player.release();player=null;}super.onDestroy();}
}
