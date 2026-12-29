// إعدادات هذا التطبيق وحده: البادئة تفصلها عن التطبيقات الأخرى على العنوان نفسه.
const P='mj.'
export const ls=new Proxy({},{get:(_,k)=>typeof k==='string'?localStorage.getItem(P+k)??undefined:undefined,set:(_,k,v)=>{localStorage.setItem(P+k,v);return true},deleteProperty:(_,k)=>{localStorage.removeItem(P+k);return true},has:(_,k)=>localStorage.getItem(P+k)!==null})
