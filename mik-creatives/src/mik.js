(function(){
  const f=new URLSearchParams(location.search).get('f')||'sq';
  document.body.className=f;
  function fit(){
    document.querySelectorAll('[data-fit]').forEach(el=>{
      const par=el.parentElement,cs=getComputedStyle(par);
      const avail=par.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);
      el.style.display='inline-block';el.style.fontSize='100px';
      const w=el.getBoundingClientRect().width;
      el.style.fontSize=Math.floor(100*avail/w*10)/10+'px';el.style.display='block';
    });
  }
  document.fonts.load('900 40px Garet').then(()=>document.fonts.load('400 40px Garet')).then(()=>document.fonts.ready).then(()=>{
    fit(); if(window.build)window.build(f); window.__ready=true;
  });
})();
