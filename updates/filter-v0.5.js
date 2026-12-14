(() => {
  'use strict';
  if (window.__audioLivreLoaded) return;
  window.__audioLivreLoaded = true;
  if(typeof window.__audioLivreBackground !== 'boolean') window.__audioLivreBackground = true;
  if (!/(^|\.)youtube\.com$/.test(location.hostname)) return;
  for (const key of ['hidden','visibilityState','webkitHidden','webkitVisibilityState']) {
    try {
      const original = Object.getOwnPropertyDescriptor(Document.prototype,key);
      if (original && original.get && original.configurable) {
        Object.defineProperty(Document.prototype,key,{configurable:true,get(){
          if(window.__audioLivreBackground) return /hidden/i.test(key)?false:'visible';
          return original.get.call(this);
        }});
      }
    } catch (_) {}
  }
  for(const type of ['visibilitychange','webkitvisibilitychange']) {
    const keepVisible=e=>{if(window.__audioLivreBackground)e.stopImmediatePropagation();};
    window.addEventListener(type,keepVisible,true);
    document.addEventListener(type,keepVisible,true);
  }
  const adKeys = ['adPlacements','playerAds','adSlots'];
  function cleanPlayer(obj) {
    if (!obj || typeof obj !== 'object') return obj;
    if (obj.playabilityStatus && (obj.videoDetails || obj.streamingData || obj.playerConfig)) {
      for (const k of adKeys) if (Object.prototype.hasOwnProperty.call(obj,k)) delete obj[k];
    }
    if(obj.playerResponse && typeof obj.playerResponse==='object' && obj.playerResponse!==obj) {
      const r=obj.playerResponse;
      if(r.playabilityStatus && (r.videoDetails||r.streamingData||r.playerConfig)) for(const k of adKeys) delete r[k];
    }
    return obj;
  }
  const parse=JSON.parse;
  JSON.parse=function(text,reviver){
    const result=parse.apply(this,arguments);
    if(result && typeof result==='object' && (result.playabilityStatus || result.playerResponse)) {
      try{cleanPlayer(result);}catch(_){}
    }
    return result;
  };
  try {
    const proto=window.Response&&Response.prototype;
    if(proto&&proto.json){const json=proto.json;proto.json=function(){
      const promise=json.apply(this,arguments);
      if(!/\/youtubei\/v1\/player(?:[?]|$)/.test(this.url||''))return promise;
      return promise.then(obj=>{try{return cleanPlayer(obj);}catch(_){return obj;}});
    };}
  }catch(_){}
  try {
    const key='ytInitialPlayerResponse';let value=cleanPlayer(window[key]);
    const desc=Object.getOwnPropertyDescriptor(window,key);
    if(!desc||desc.configurable) Object.defineProperty(window,key,{configurable:true,enumerable:true,get(){return value;},set(v){try{value=cleanPlayer(v);}catch(_){value=v;}}});
  }catch(_){}
  const adSelector='.html5-video-player.ad-showing,.html5-video-player.ad-interrupting,ytlr-ad-player-renderer,ytlr-player-ad-overlay-renderer';
  const skipSelector='.ytp-ad-skip-button-modern,.ytp-ad-skip-button,.ytp-skip-ad-button,.ytp-ad-skip-button-container button,button[id="skip-button"],ytlr-ad-skip-button-renderer,ytlr-skip-ad-button-renderer';
  const skipText=/^(pular|ignorar|saltar|skip)(\s+(an[uú]ncios?|publicidade|propaganda|ads?|advertisement))?[.!…\s]*$/i;
  const promo='ytd-display-ad-renderer,ytd-promoted-sparkles-web-renderer,ytd-ad-slot-renderer,ytm-promoted-sparkles-web-renderer,ytm-display-ad-renderer,ytm-companion-ad-renderer,ytlr-display-ad-renderer,ytlr-promoted-sparkles-web-renderer';
  function style(){
    if(!document.documentElement||document.getElementById('audio-livre-style'))return;
    document.documentElement.setAttribute('dark','');
    const st=document.createElement('style');st.id='audio-livre-style';
    st.textContent=promo+'{display:none!important} html,body{background:#0f0f0f!important;color-scheme:dark} ytm-app{background:#0f0f0f!important;color:#f1f1f1!important;--yt-spec-base-background:#0f0f0f;--yt-spec-raised-background:#212121;--yt-spec-text-primary:#f1f1f1;--yt-spec-text-secondary:#aaa} '+
    '.html5-video-player.ad-showing video,.html5-video-player.ad-interrupting video,ytlr-ad-player-renderer video,.al-ad-mask video{visibility:hidden!important} '+
    'ytlr-player-ad-overlay-renderer,ytlr-ad-player-renderer,.ytp-ad-player-overlay,.ytp-ad-text,.ytp-ad-preview-container{opacity:0!important}';
    (document.head||document.documentElement).appendChild(st);
  }
  function visible(el){return !!(el&&el.getClientRects().length&&getComputedStyle(el).visibility!=='hidden');}
  function enabled(el){return visible(el)&&!el.disabled&&el.getAttribute('aria-disabled')!=='true'&&!el.closest('[aria-disabled="true"],[disabled]');}
  function click(el){const b=el.querySelector('button,[role="button"]')||el;if(enabled(b)){b.click();return true;}return false;}
  function adMarkers(){return Array.from(document.querySelectorAll(adSelector)).filter(visible);}
  window.__alAdShowing=()=>adMarkers().length>0;
  let muted=null,mask=null,lastSkip=0,lastSeek=0;
  function clearMask(){if(mask){mask.classList.remove('al-ad-mask');mask=null;}if(muted){muted.el.muted=muted.before;muted=null;}}
  function filter(){
    style();if(!document.body)return;
    const markers=adMarkers();
    if(!markers.length){
      clearMask();
      if(Date.now()-lastSkip>500)for(const el of document.querySelectorAll(skipSelector))if(click(el)){lastSkip=Date.now();break;}
      return;
    }
    const player=markers.map(e=>e.closest('.html5-video-player,ytlr-player-renderer,ytlr-player-page-renderer')||e).find(e=>e.querySelector('video'));
    const v=player&&player.querySelector('video');
    if(v){if(mask!==player||!muted||muted.el!==v){clearMask();mask=player;mask.classList.add('al-ad-mask');muted={el:v,before:v.muted};}if(!v.muted)v.muted=true;}
    const now=Date.now();
    if(now-lastSkip>500){
      for(const el of document.querySelectorAll(skipSelector)) if(click(el)){lastSkip=now;return;}
      for(const area of markers)for(const el of area.querySelectorAll('button,[role="button"],ytlr-button-renderer')){
        const label=(el.getAttribute('aria-label')||el.textContent||'').trim().replace(/\s+/g,' ');
        if(skipText.test(label)&&click(el)){lastSkip=now;return;}
      }
    }
    if(v&&now-lastSeek>1200&&Number.isFinite(v.duration)&&v.duration>0&&v.currentTime<v.duration-.25){lastSeek=now;try{v.currentTime=v.duration-.1;}catch(_){}}
  }
  let pending=false;
  function schedule(){if(pending)return;pending=true;setTimeout(()=>{pending=false;filter();},80);}
  function observe(){
    style();if(!document.documentElement)return;
    const related=adSelector+','+skipSelector;
    new MutationObserver(records=>{
      if(muted){schedule();return;}
      for(const r of records){
        if(r.type==='attributes'){
          const e=r.target;if(e.matches&&(e.matches(related)||e.classList.contains('html5-video-player'))){schedule();return;}
        }else for(const e of r.addedNodes){if(e.nodeType===1&&(e.matches(related)||e.querySelector(related))){schedule();return;}}
      }
    }).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['class','aria-disabled','disabled']});
    filter();
  }
  if(document.documentElement)observe();else document.addEventListener('DOMContentLoaded',observe,{once:true});
  setInterval(filter,1100);
})();
