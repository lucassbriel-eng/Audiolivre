from pathlib import Path
import struct, zlib
app=Path('smarttubetv')
common=Path('common/src/main/java/com/liskovsoft/smartyoutubetv2/common')
def replace(path,old,new):
    s=path.read_text(encoding='utf-8')
    if s.count(old)!=1: raise RuntimeError(f'Expected one match in {path}: {old}')
    path.write_text(s.replace(old,new,1),encoding='utf-8')
replace(app/'build.gradle','applicationId "app.smarttube.fdroid"','applicationId "br.com.audiolivre.salatres"')
for folder in (app/'src',Path('common/src')):
    for p in folder.rglob('*'):
        if p.is_file() and p.suffix in ('.xml','.java','.kt'):
            s=p.read_text(encoding='utf-8')
            if 'app.smarttube.fdroid' in s:
                p.write_text(s.replace('app.smarttube.fdroid','br.com.audiolivre.salatres'),encoding='utf-8')
replace(app/'build.gradle','versionName "32.99"','versionName "32.99-sala3"')
strings=app/'src/stfdroid/res/values/strings.xml'
s=strings.read_text(encoding='utf-8')
if 'SmartTube F-Droid' not in s: raise RuntimeError('Unexpected app label')
strings.write_text(s.replace('SmartTube F-Droid','YouTube Sala 3',1).replace('SmartTube F-Droid','YouTube Sala 3'),encoding='utf-8')
data=common/'prefs/PlayerData.java'
replace(data,'mBackgroundMode = Helpers.parseInt(split, 7, PlayerEngine.BACKGROUND_MODE_DEFAULT);','mBackgroundMode = Helpers.parseInt(split, 7, PlayerEngine.BACKGROUND_MODE_SOUND);')
replace(data,'mSleepTimerHours = Helpers.parseFloat(split, 25, 0);','mSleepTimerHours = Helpers.parseFloat(split, 25, 6);')
manifest=app/'src/main/AndroidManifest.xml'
import re
xml=manifest.read_text()
xml=xml.replace('<application','<uses-permission android:name="com.amazon.permission.media.session.voicecommandcontrol"/>\n    <application',1)
xml=re.sub(r'(<application\b[^>]*>)',r'\1\n        <meta-data android:name="com.amazon.voice.supports_background_media_session" android:value="true"/>',xml,count=1)
manifest.write_text(xml)
ctrl=common/'exoplayer/controller/ExoPlayerController.java'
replace(ctrl,'@Override\n    public void onPlayerStateChanged(boolean playWhenReady, int playbackState) {',"    private android.media.session.MediaSession fire;\n    private void fireState(boolean play,int state) {\n        if (android.os.Build.VERSION.SDK_INT < 21 || mPlayer==null) return;\n        if (fire==null){\n            fire=new android.media.session.MediaSession(mContext,\"AudioLivreTV\");\n            fire.setCallback(new android.media.session.MediaSession.Callback(){\n                @Override public void onPlay(){setPlayWhenReady(true);}\n                @Override public void onPause(){setPlayWhenReady(false);}\n                @Override public void onStop(){setPlayWhenReady(false);}\n                @Override public void onSkipToNext(){mEventListener.onNextClicked();}\n                @Override public void onSkipToPrevious(){mEventListener.onPreviousClicked();}\n                @Override public void onSeekTo(long pos){if(mPlayer!=null&&mPlayer.isCurrentWindowSeekable())setPositionMs(Math.max(0,Math.min(pos,getDurationMs())));}\n                @Override public void onFastForward(){onSeekTo(getPositionMs()+10000);}\n                @Override public void onRewind(){onSeekTo(getPositionMs()-10000);}\n            },new android.os.Handler(android.os.Looper.getMainLooper()));\n        }\n        boolean seek=mPlayer.isCurrentWindowSeekable()&&getDurationMs()>0;\n        int status=state==Player.STATE_BUFFERING?6:state==Player.STATE_ENDED?1:play?3:2;\n        fire.setPlaybackState(new android.media.session.PlaybackState.Builder()\n            .setActions(567L|(seek?328L:0L)).setState(status,Math.max(0,getPositionMs()),status==3?mPlayer.getPlaybackParameters().speed:0f).build());\n        fire.setActive(state!=Player.STATE_IDLE&&state!=Player.STATE_ENDED);\n    }\n    @Override public void onPlayerStateChanged(boolean playWhenReady, int playbackState) {\n        fireState(playWhenReady,playbackState);")
replace(ctrl,'private void releasePlayer() {','private void releasePlayer() {\n        if(fire!=null){fire.release();fire=null;}')
replace(ctrl,'public void onPositionDiscontinuity(int reason) {','public void onPositionDiscontinuity(int reason) {\n        if(mPlayer!=null)fireState(mPlayer.getPlayWhenReady(),mPlayer.getPlaybackState());')
print('Timer padrão de seis horas:', 'split, 25, 6)' in data.read_text())
tv=app/'src/main/java/com/liskovsoft/smartyoutubetv2/tv'
prefs=common/'prefs/MainUIData.java'
replace(prefs,'mColorSchemeIndex = Helpers.parseInt(split, 3, 1);','mColorSchemeIndex = Helpers.parseInt(split, 3, 3);')
replace(prefs,'mVideoGridScale = Helpers.parseFloat(split, 1, 1.0f);','mVideoGridScale = Helpers.parseFloat(split, 1, 1.10f);')
replace(prefs,'mIsCardMultilineSubtitleEnabled = Helpers.parseBoolean(split, 16, true);','mIsCardMultilineSubtitleEnabled = Helpers.parseBoolean(split, 16, false);')
replace(prefs,'mIsCardTextAutoScrollEnabled = Helpers.parseBoolean(split, 8, true);','mIsCardTextAutoScrollEnabled = Helpers.parseBoolean(split, 8, false);')
side=common/'app/presenters/service/SidebarService.java'
src=side.read_text()
lines=re.findall(r'^        mDefaultSections.put\(.*?;',src,re.M)
order=['HOME','SHORTS','SUBSCRIPTIONS','MUSIC','LIVE','SPORTS','GAMING','NEWS','HISTORY','USER_PLAYLISTS','SETTINGS']
def rank(line):
    code=line.split('MediaGroup.TYPE_')[-1].split(')')[0]
    return order.index(code) if code in order else len(order)
assert len(lines)>=15
it=iter(sorted(lines,key=rank))
src=re.sub(r'^        mDefaultSections.put\(.*?;',lambda m:next(it),src,flags=re.M)
src=src.replace('MediaGroup.TYPE_BLOCKED_CHANNELS\n            }','MediaGroup.TYPE_BLOCKED_CHANNELS, MediaGroup.TYPE_KIDS_HOME, MediaGroup.TYPE_MY_VIDEOS, MediaGroup.TYPE_CHANNEL_UPLOADS\n            }')
side.write_text(src)
browse=tv/'ui/browse/BrowseFragment.java'
replace(browse,'setBrandColor(ContextCompat.getColor(getContext(), brandColorRes));','setBrandColor(0xff101010);')
header=tv/'presenter/IconHeaderItemPresenter.java'
replace(header,'view.setAlpha(mUnselectedAlpha);','view.setAlpha(0.85f);')
replace(header,'label.setText(headerItem.getName());','''label.setText(headerItem.getName());
            label.setTextColor(rootView.getBackground()!=null && rootView.getBackground().getLevel()==2 ? 0xff101010 : 0xffededed);
            label.setTypeface(android.graphics.Typeface.create("sans-serif-medium",0));
            label.setTextSize(15);''')
replace(header,'''holder.view.setAlpha(mUnselectedAlpha + holder.getSelectLevel() *
                (1.0f - mUnselectedAlpha));''','''android.view.View rail = holder.view;
        boolean active = holder.getSelectLevel() > .5f;
        android.graphics.drawable.GradientDrawable pill;
        if (rail.getBackground() instanceof android.graphics.drawable.GradientDrawable) {
            pill=(android.graphics.drawable.GradientDrawable)rail.getBackground();
            if (pill.getLevel()==(active?2:1)) return;
        } else {
            pill=new android.graphics.drawable.GradientDrawable();
            pill.setCornerRadius(25*rail.getResources().getDisplayMetrics().density);
            rail.setBackground(pill);
        }
        pill.setLevel(active?2:1);
        pill.setColor(active ? 0xfffafafa : 0x00000000);
        rail.setAlpha(active ? 1f : .88f);
        TextView label = rail.findViewById(R.id.header_label);
        if (label != null) label.setTextColor(active ? 0xff101010 : 0xffededed);
        ImageView image = rail.findViewById(R.id.header_icon);
        if (image != null && mIconUrl == null) image.setColorFilter(active ? 0xff141414 : 0xffeeeeee);''')
layout=app/'src/main/res/layout/icon_header_item.xml'
replace(layout,'android:layout_height="match_parent"','android:layout_height="43dp" android:gravity="center_vertical" android:paddingStart="12dp" android:paddingEnd="8dp"')
layout.write_text(layout.read_text().replace('32dp','23dp').replace('3dp"\n        android:layout_marginStart','0dp"\n        android:layout_marginStart'))
cards=tv/'presenter/VideoCardPresenter.java'
replace(cards,'int backgroundColor = selected ? mSelectedBackgroundColor : mDefaultBackgroundColor;', '''int backgroundColor = selected ? 0xff282828 : 0xff101010;
        if (android.os.Build.VERSION.SDK_INT >= 23 && view.getForeground()!=null) {
            view.getForeground().setAlpha(selected ? 255 : 0);
        }''')
replace(cards,'titleText.setTextColor(textColor);','')
replace(cards,'contentText.setTextColor(textColor);','contentText.setTextColor(selected ? 0xffe0e0e0 : 0xffaaaaaa);')
replace(cards,'cardView.setBackgroundColor(mDefaultBackgroundColor);','''cardView.setBackgroundColor(0xff101010);
        float unit = cardView.getResources().getDisplayMetrics().density;
        if (android.os.Build.VERSION.SDK_INT >= 23) {
            android.graphics.drawable.GradientDrawable ring = new android.graphics.drawable.GradientDrawable();
            ring.setColor(0);
            ring.setCornerRadius(11*unit);
            ring.setStroke(Math.max(2, Math.round(2.6f*unit)), 0xffffffff);
            ring.setAlpha(0);
            cardView.setForeground(ring);
            cardView.setOutlineProvider(new android.view.ViewOutlineProvider(){
                @Override public void getOutline(View v, android.graphics.Outline o) {
                    o.setRoundRect(0,0,v.getWidth(),v.getHeight(),11*unit);
                }
            });
            cardView.setClipToOutline(true);
        }
        TextView heading = cardView.findViewById(R.id.title_text);
        if (heading!=null) {
            heading.setTextColor(0xfffafafa);
            heading.setTypeface(android.graphics.Typeface.create("sans-serif-medium",0));
            heading.setTextSize(15);
            heading.setEllipsize(android.text.TextUtils.TruncateAt.END);
        }
        TextView detail = cardView.findViewById(R.id.content_text);
        if (detail!=null) detail.setTextSize(12);''')
replace(cards,'updateCardBackgroundColor(this, selected);','if (selected != isSelected()) updateCardBackgroundColor(this, selected);')
for fn in ('progress_bar_red.xml','progress_bar_grey.xml','progress_bar_semi_red.xml'):
    path=app/'src/main/res/drawable'/fn
    if path.exists():
        a=path.read_text()
        a=re.sub(r'(<clip>\s*<shape>\s*<solid android:color=")[^"]+',r'\g<1>#FFFF0033',a)
        path.write_text(a)
lean=Path('leanback-1.0.0/src/main')
values=lean/'res/values/values.xml'
v=values.read_text()
for name,ms in [('lb_browse_header_select_duration',85),('lb_browse_headers_transition_delay',35),('lb_browse_headers_transition_duration',160),('lb_browse_rows_anim_duration',165)]:
    v,n=re.subn('('+name+'[^>]*>)[0-9]+<',lambda m:m[1]+str(ms)+'<',v)
    assert n==1,name
values.write_text(v)
widget=lean/'java/androidx/leanback/widget'
replace(widget/'FocusHighlightHelper.java','DURATION_MS = 150;', 'DURATION_MS = 95;')
replace(widget/'GridLayoutManager.java','int ms = super.calculateTimeForScrolling(dx);','int ms = Math.round(super.calculateTimeForScrolling(dx) * 0.84f);')
replace(tv/'util/ViewUtil.java','FOCUS_ZOOM_FACTOR = FocusHighlight.ZOOM_FACTOR_SMALL;', 'FOCUS_ZOOM_FACTOR = FocusHighlight.ZOOM_FACTOR_XSMALL;')
replace(tv/'presenter/CustomListRowPresenter.java','setSelectEffectEnabled(ViewUtil.ROW_SELECT_EFFECT_ENABLED);','setSelectEffectEnabled(ViewUtil.ROW_SELECT_EFFECT_ENABLED); setShadowEnabled(false);')

def png(w,h):
    rows=[]
    for y in range(h):
        row=bytearray([0])
        for x in range(w):
            u=(x-w/2)/min(w,h);v=(y-h/2)/min(w,h)
            c=(15,15,15)
            if max(0,abs(u)-.31)**2+max(0,abs(v)-.165)**2<=.126**2: c=(255,0,51)
            if -.093<=u<=.169 and abs(v)<=.148*(.169-u)/.262: c=(255,255,255)
            row.extend(c)
        rows.append(bytes(row))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows),9))+chunk(b'IEND',b'')
res=app/'src/stfdroid/res'
for name,w,h in [('app_icon',192,192),('app_icon_alt',192,192),('app_banner',320,180)]:
    matches=list(res.glob('mipmap*/'+name+'.*'))
    for p in matches:
        if p.suffix=='.png': p.write_bytes(png(w,h))
    if not matches:
        p=res/'mipmap-nodpi'/(name+'.png')
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(png(w,h))
dest=tv/'ui/browse/BrowseActivity.java'
dest.with_name('Espaco.java').write_text(Path('../custom/Espaco.java').read_text())
replace(dest,'super.onCreate(savedInstanceState);','super.onCreate(savedInstanceState); Espaco.check(this,false);')
dest.write_text(dest.read_text().rstrip()[:-1]+'''
    @Override public boolean dispatchKeyEvent(android.view.KeyEvent e){
        return Espaco.menu(this,e) || super.dispatchKeyEvent(e);
    }
    @Override public void onStop(){
        super.onStop();
        Espaco.check(this,false);
    }
}
''')
glide=tv/'util/GlideCachingModule.java'
replace(glide,'Factory(context, CACHE_SIZE)','Factory(context, context.getCacheDir().getUsableSpace()<1000000000L ? 2000000L : 10000000L)')

dest.with_name('SalaMenu.java').write_text(Path('../custom/SalaMenu.java').read_text())
ctrl.with_name('SalaStats.java').write_text(Path('../custom/SalaStats.java').read_text())
replace(ctrl,'fireState(playWhenReady,playbackState);','SalaStats.change(playWhenReady && playbackState==Player.STATE_BUFFERING); fireState(playWhenReady,playbackState);')
replace(ctrl,'public void onPlayerError(ExoPlaybackException error) {','public void onPlayerError(ExoPlaybackException error) { SalaStats.error();')
replace(ctrl,'private void releasePlayer() {','private void releasePlayer() { SalaStats.change(false);')
