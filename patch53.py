import re
p='out/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(s.count(old),old[:80])
    s=s.replace(old,new)

# 1) files(): بلوك HTML بينتهي بـ </html> يُعتبر مقفولًا حتى لو الموديل نسي ``` الأخيرة
rep(r"closed:m[3]==='```',i:out.length",
    r"closed:m[3]==='```'||(!m[3]&&/^html?$/.test(lang(m[1]))&&/<\/html>\s*$/i.test(m[2])),i:out.length")

# 2) md(): نفس الشرط عشان البلوك الخام يختفي ويحل محله الكارت (يشمل المحادثات القديمة المحفوظة)
rep(r"out+=codeBlock(m[1].trim(),m[2].replace(/\n$/,''),/```$/.test(m[0]));",
    r"out+=codeBlock(m[1].trim(),m[2].replace(/\n$/,''),/```$/.test(m[0])||(/^\s*html?\s*$/i.test(m[1])&&/<\/html>\s*$/i.test(m[2])));")

# 3) قبل الفحص التلقائي: اقفل ``` الناقصة عشان polish يشتغل ويظهر ملاحظة الفحص
rep("      var qaNote='';\n",
    "      if(!cut&&(full.match(/```/g)||[]).length%2===1&&/<\\/html>\\s*$/i.test(full)) full=full.replace(/\\s+$/,'')+'\\n```';\n      var qaNote='';\n")

open(p,'w',encoding='utf8').write(s)
w='out/sw.js'; t=open(w,encoding='utf8').read(); assert t.count("mudex-v21")==1
open(w,'w',encoding='utf8').write(t.replace("mudex-v21","mudex-v22"))
print('patched')
