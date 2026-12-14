import re
p='out/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(s.count(old),old[:80])
    s=s.replace(old,new)

# 1) getBlob يقبل init (POST)
rep("async function getBlob(url,sig,ms){","async function getBlob(url,sig,ms,init){")
rep("var res=await fetch(url,{signal:ac.signal});","var res=await fetch(url,Object.assign({signal:ac.signal},init||{}));")

# 2) مزود cloudflare + دوال مساعدة + ترتيب ديناميكي
rep("""    }}
  };
  var order=['pollinations'];
""","""    }},
    cloudflare:{label:'Cloudflare FLUX',max:1048576,gen:async function(o){
      var u=workerUrl(); if(!u) throw {code:'img_fail'};
      o.phase('أرسم الصورة عبر Cloudflare…');
      return await getBlob(u,o.signal,60000,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({prompt:o.prompt,steps:4,seed:o.seed})});
    }}
  };
  /* رابط Worker الصور من إعدادات المفاتيح (mdx_cfg_v1 ← urls.imgworker) */
  function workerUrl(){ try{ var c=JSON.parse(localStorage.getItem('mdx_cfg_v1')||'{}'), u=String(((c.urls||{}).imgworker)||'').trim(); if(!u) return ''; return /^https?:\\/\\//i.test(u)?u:'https://'+u }catch(e){ return '' } }
  function getOrder(){ return workerUrl()?['cloudflare','pollinations']:['pollinations'] }
  /* الموديل يرسم مربعًا ~1024: نقص من المنتصف لنسبة المقاس المطلوب بدون تمطيط */
  function cropTo(cv,w,h){
    var r=w/h, sw=cv.width, sh=cv.height;
    if(Math.abs(sw/sh-r)/r<0.01 && sw<=w*1.01) return cv;
    var cw=sw, ch=Math.round(sw/r); if(ch>sh){ ch=sh; cw=Math.round(sh*r); }
    var sx=Math.round((sw-cw)/2), sy=Math.round((sh-ch)/2), ow=cw, oh=ch;
    if(cw>w){ ow=w; oh=h; }
    var c=document.createElement('canvas'); c.width=ow; c.height=oh;
    var x=c.getContext('2d'); x.imageSmoothingQuality='high'; x.drawImage(cv,sx,sy,cw,ch,0,0,ow,oh);
    return c;
  }
""")

rep("""    var seed=o.seed||Math.floor(Math.random()*1e9), lastE=null;
    for(var i=0;i<order.length;i++){
      var p=providers[order[i]]; if(!p) continue;""","""    var seed=o.seed||Math.floor(Math.random()*1e9), lastE=null, order=getOrder();
    for(var i=0;i<order.length;i++){
      var p=providers[order[i]]; if(!p) continue;""")
rep("""        var cv=await toCanvas(b);
        return {cv:cv,seed:seed,provider:order[i],label:p.label,downscaled:cv.width*cv.height<o.w*o.h*0.9};""","""        var cv=await toCanvas(b);
        if(order[i]==='cloudflare') cv=cropTo(cv,o.w,o.h);
        return {cv:cv,seed:seed,provider:order[i],label:p.label,fellBack:order[0]==='cloudflare'&&i>0,downscaled:cv.width*cv.height<o.w*o.h*0.9};""")
rep("return {providers:providers,order:order,generate:generate,prompt:prompt};","return {providers:providers,getOrder:getOrder,workerUrl:workerUrl,cropTo:cropTo,generate:generate,prompt:prompt};")

# note في genPhoto
rep("var note='رُسمت الصورة بواسطة '+r.label+(r.downscaled?' (الخدمة المجانية تحدّ الحجم إلى '","var note=(r.fellBack?'Cloudflare غير متاح الآن، فاستخدمت Pollinations. ':'')+'رُسمت الصورة بواسطة '+r.label+(r.downscaled?' (الخدمة تحدّ الحجم إلى '")

# 3) نافذة المفاتيح
rep("""      '<details><summary>إعدادات متقدمة (اسم الموديل)</summary>""","""      '<div class="prov"><b>رسم الصور (Cloudflare FLUX)</b>' +
        '<div class="pnote">اختياري: رابط Worker الصور (الخطوات في image-worker/README.md). لو سبته فاضي يرسم الموقع بـ Pollinations.</div>' +
        '<input type="text" inputmode="url" autocomplete="off" autocapitalize="off" spellcheck="false" data-u="imgworker" placeholder="https://mudex-image.xxxx.workers.dev">' +
        '<div class="row"><button type="button" id="mdxImgTest">اختبار Worker الصور</button></div>' +
        '<div class="pnote" id="mdxImgRes" style="white-space:pre-wrap"></div></div>' +
      '<details><summary>إعدادات متقدمة (اسم الموديل)</summary>""")
rep("""    modal.querySelector('#mdxStat').onclick = function () { collect(); closeSettings(); openStatus(); };
  }""","""    modal.querySelector('#mdxStat').onclick = function () { collect(); closeSettings(); openStatus(); };
    modal.querySelector('#mdxImgTest').onclick = async function () {
      collect();
      var out = modal.querySelector('#mdxImgRes'), u = String((cfg.urls || {}).imgworker || '').trim();
      if (!u) { out.textContent = 'الصق رابط الـ Worker أولًا.'; return; }
      if (!/^https?:\\/\\//i.test(u)) u = 'https://' + u;
      out.textContent = 'جارٍ الاختبار…';
      try {
        var x = new URL(u); x.searchParams.set('ping', '1');
        var res = await fetch(x.toString());
        if (res.status === 401) { out.textContent = '✗ المفتاح في الرابط غلط (401)'; return; }
        if (!res.ok) { out.textContent = '✗ الـ Worker رد بخطأ ' + res.status; return; }
        var j = null; try { j = await res.json(); } catch (e) {}
        out.textContent = j && j.ok ? (j.ai ? '✓ يعمل' : '✗ ربط AI ناقص: أضف Workers AI باسم AI من Bindings') : '✗ هذا الرابط ليس Worker الصور';
      } catch (e) { out.textContent = '✗ تعذّر الاتصال (تأكد من الرابط والإنترنت)'; }
    };
  }""")
rep("    modal.querySelector('#mdxRes').textContent = '';\n  }\n  function collect()","    modal.querySelector('#mdxRes').textContent = '';\n    modal.querySelector('#mdxImgRes').textContent = '';\n  }\n  function collect()")
open(p,'w',encoding='utf8').write(s)

w='out/sw.js'; t=open(w,encoding='utf8').read(); assert t.count("mudex-v16")==1
open(w,'w',encoding='utf8').write(t.replace("mudex-v16","mudex-v17"))
print('patched')
