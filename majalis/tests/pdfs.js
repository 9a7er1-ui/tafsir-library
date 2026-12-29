const L=require('./lib');L.go(async b=>{for(const k of [0,1,2]){const g=await b.newPage();await g.goto('file://'+L.D+`/l${k}.html`);await g.pdf({path:L.D+`/l${k}.pdf`,format:'A5'})}})
