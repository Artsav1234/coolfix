const {chromium}=require('playwright');
(async()=>{
  const b=await chromium.launch();
  const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  pg.on('pageerror',e=>console.log('ERR',e.message));
  for(const s of [0,1,2,3,4,5,6,7,8]){
    await pg.goto('file:///home/user/coolfix/mik-creatives/video/src/overlay.html?s='+s);
    await pg.waitForFunction('window.__ready===true');
    await pg.screenshot({path:`/home/user/coolfix/mik-creatives/video/overlays/s${s}.png`,omitBackground:true});
  }
  await b.close();
})();
