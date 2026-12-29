import random
def b(n,t):
    return '<html dir="rtl"><meta charset="utf-8"><body style="font-size:20pt">'+''.join(f'<p style="page-break-before:{"always" if i>1 else "auto"}">{t} ص {i}</p>'+'<p>الحمد لله رب العالمين، هذا نص للتجربة في درس عربي.</p>'*6 for i in range(1,n+1))
for k,(n,t) in enumerate([(4,'باب المياه'),(3,'باب الآنية'),(5,'باب الوضوء')]): open(f'l{k}.html','w').write(b(n,t))
