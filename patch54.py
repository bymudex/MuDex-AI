p='out/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(s.count(old),old[:80])
    s=s.replace(old,new)

# 1) قاعدة جديدة في برومبت بناء المواقع (الصدق + تفاصيل الواجهة)
rep(r"""'قبل الإخراج تتبّع ذهنيًا: كل وسم مغلق، كل id وclass مستخدم معرّف""",
r"""'9) الصدق والاكتمال: ممنوع الإحصائيات والأرقام المخترعة (عدد متعلمين أو عملاء أو نسب نجاح أو تقييم بالنجوم)؛ استخدم أرقامًا مصدرها بيانات الموقع نفسه (مثل عدد الدورات) أو وصفًا بلا أرقام، وأي عدد تكتبه يجب أن يطابق العدد الفعلي في الصفحة. ممنوع وعد بميزة غير منفذة. أي اختبار ينتهي بشاشة نتيجة نهائية فيها درجة ومستوى وزر إعادة. مع الهيدر اللاصق أضف html{scroll-padding-top:84px}، وأغلق أي قائمة أو نافذة بزر Escape وبالنقر خارجها، وكل رابط #قسم له قسم بنفس الـ id.\n'+
'قبل الإخراج تتبّع ذهنيًا: كل وسم مغلق، كل id وclass مستخدم معرّف""")

# 2) إصلاحات تلقائية بالكود (بدون استدعاء الموديل)
rep(r"""  return {html:h,fixes:fx};
}
var FOREIGN=""",
r"""  if(/<\/style>/i.test(h)&&/href\s*=\s*["']#[A-Za-z][\w-]*["']/.test(h)&&/(?:header|nav|\.nav[\w-]*|\.top[\w-]*)[^{}]*\{[^}]*position\s*:\s*(?:sticky|fixed)/i.test(h)&&!/scroll-(?:padding|margin)-top/i.test(h)){ h=h.replace(/<\/style>/i,'html{scroll-padding-top:84px}</style>'); fx.push('scroll-padding'); }
  if(/class\s*=\s*["'][^"']*(?:modal|drawer|overlay)/i.test(h)&&!/Escape/.test(h)&&/<\/body>/i.test(h)){ h=h.replace(/<\/body>/i,'<script>document.addEventListener("keydown",function(e){if(e.key!=="Escape")return;try{document.querySelectorAll("[class*=modal],[class*=drawer],[class*=overlay]").forEach(function(x){["active","open","show"].forEach(function(c){x.classList.remove(c)})})}catch(_){}});<\/script></body>'); fx.push('Escape'); }
  return {html:h,fixes:fx};
}
var FOREIGN=""")

# 3) فحوصات جديدة في scan()
rep(r"""  if(/<button\b|<form\b/i.test(h)&&!/addEventListener|\son[a-z]+\s*=|\.on[a-z]+\s*=/i.test(h)) iss.push('الأزرار أو النماذج بلا أي كود تفاعلي');
  return iss;""",
r"""  if(/<button\b|<form\b/i.test(h)&&!/addEventListener|\son[a-z]+\s*=|\.on[a-z]+\s*=/i.test(h)) iss.push('الأزرار أو النماذج بلا أي كود تفاعلي');
  var st=vis.match(/[+\d٠-٩][\d,٬.]*\s*\+?\s*(?:متعلم|عميل|مستخدم|طالب|زبون|مشترك|متدرب)|\d{2,3}\s*%\s*(?:نسبة\s*)?(?:نجاح|رضا|رضى|إتقان)|\d\.\d\s*[★⭐]/);
  if(st) iss.push('إحصائيات أو أرقام ثقة مخترعة ("'+st[0].replace(/\s+/g,' ').trim()+'")؛ احذفها أو استبدلها بوصف بلا أرقام أو بعدد مأخوذ من بيانات الموقع');
  var hr=/href\s*=\s*["']#([A-Za-z][\w-]*)["']/g, miss={};
  while((m=hr.exec(h))){ if(!new RegExp('\\bid\\s*=\\s*["\']?'+m[1]+'\\b').test(h)&&all.indexOf(m[1])<0) miss[m[1]]=1 }
  var ms=Object.keys(miss); if(ms.length) iss.push('روابط تشير إلى أقسام غير موجودة: #'+ms.slice(0,4).join('، #'));
  if(/(?:إرسال|ارسال|تسجيل|حجز|اشتراك|الاشتراك)[^'"`\n]{0,40}بنجاح/.test(all)&&!/localStorage|sessionStorage|wa\.me|mailto:|fetch\(|XMLHttpRequest|emailjs/i.test(h)) iss.push('رسالة نجاح وهمية: تقول إن الإرسال أو التسجيل تم دون حفظ أو إرسال فعلي (استخدم wa.me أو mailto: أو حفظًا محليًا برسالة صادقة)');
  if(/quiz/i.test(all)&&!/نتيجة|النتيجة|نتيجتك|result|finish/i.test(all)) iss.push('الاختبار بلا شاشة نتيجة نهائية (درجة ومستوى وزر إعادة)');
  return iss;""")
open(p,'w',encoding='utf8').write(s)
w='out/sw.js'; t=open(w,encoding='utf8').read(); assert t.count("mudex-v22")==1
open(w,'w',encoding='utf8').write(t.replace("mudex-v22","mudex-v23"))
print('patched')
