const {chromium}=require('playwright');const fs=require('fs');
const W=process.env.WORK;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5});
await p.goto('file://'+__dirname+'/template.html');await p.evaluate(async()=>{await document.fonts.load('900 30px "Zen Maru Gothic"','あア漢');await document.fonts.ready});
console.log('font',await p.evaluate(()=>document.fonts.check('900 20px "Zen Maru Gothic"')));
await p.evaluate(s=>show(s),JSON.parse(fs.readFileSync(W+'/part2.json'))[40]);await p.waitForTimeout(1500);console.log('font2',await p.evaluate(()=>document.fonts.check('900 20px "Zen Maru Gothic"','漢字')));
for(const P of [1,2]){const segs=JSON.parse(fs.readFileSync(`${W}/part${P}.json`));fs.mkdirSync(`${W}/f${P}`,{recursive:true});
 for(let i=0;i<segs.length;i++){await p.evaluate(s=>show(s),segs[i]);await p.screenshot({path:`${W}/f${P}/${String(i).padStart(4,'0')}.png`});}
 console.log('rendered',P,segs.length)}
await b.close()})();
