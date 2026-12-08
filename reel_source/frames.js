// 3) Рендер прозрачных кадров текста. Использование: node frames.js overlay_v7_brand.html out_dir 0 1095
const {chromium}=require('playwright');const fs=require('fs');
const [html,out,a,b]=[process.argv[2],process.argv[3],parseInt(process.argv[4]),parseInt(process.argv[5])];
(async()=>{
 fs.mkdirSync(out,{recursive:true});
 const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+process.cwd()+'/'+html);await p.waitForTimeout(1500);
 for(let i=a;i<b;i++){
  await p.evaluate(t=>setT(t),i/30);
  await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.png`,omitBackground:true});
 }
 await br.close();
})();
