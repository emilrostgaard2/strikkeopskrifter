// strikkeopskrifter.dk v2 – menu, "vis flere", nyhedsbrev
(function(){
  var b=document.querySelector('.menu-btn'),n=document.getElementById('nav');
  if(b&&n)b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});

  var more=document.querySelector('[data-more]'),grid=document.getElementById('grid');
  if(more&&grid){
    var P=JSON.parse(more.dataset.more),list=null,shown=grid.children.length,cnt=more.parentNode.querySelector('.count');
    var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
    var ok=function(o){return(!P.type||o.t===P.type)&&(!P.target||o.g===P.target)&&(!P.designer||o.d===P.designer)&&(!P.free||o.f)&&(!P.level||o.v===P.level)&&(!P.needle||o.p.indexOf(P.needle)>-1)};
    var draw=function(){
      var h='';list.slice(shown,shown+24).forEach(function(o){h+='<a class="card" href="'+esc(o.u)+'" rel="sponsored nofollow noopener" target="_blank"><div class="ph" role="img" aria-label="'+esc(o.n)+'" style="background-image:url(\''+esc(o.i)+'\')">'+(o.f?'<i class="tag">Gratis opskrift</i>':'')+'</div><b>'+esc(o.n)+'</b><span>'+esc(o.d)+(o.z?' · '+esc(o.z):'')+'</span><em>'+esc(o.l)+' hos '+esc(o.s)+'</em></a>'});
      grid.insertAdjacentHTML('beforeend',h);shown=Math.min(shown+24,list.length);
      if(cnt)cnt.textContent='Viser '+shown+' af '+list.length+' opskrifter';if(shown>=list.length)more.remove();
    };
    more.addEventListener('click',function(){
      if(list)return draw();more.disabled=true;
      fetch('/data/kort.json').then(function(r){return r.json()}).then(function(d){list=d.filter(ok);more.disabled=false;draw()}).catch(function(){more.disabled=false});
    });
  }

  document.querySelectorAll('form.nl').forEach(function(f){f.addEventListener('submit',function(ev){
    ev.preventDefault();var bt=f.querySelector('button'),em=f.querySelector('input[type=email]');if(!/.+@.+\..+/.test(em.value)){em.focus();return}
    bt.disabled=true;fetch(f.action,{method:'POST',body:new FormData(f)}).then(function(r){return r.json().catch(function(){return{success:r.ok}})}).then(function(j){
      if(j&&j.success!==false){f.outerHTML='<p style="color:#fff;font-weight:600;margin-top:12px">Tak – du er tilmeldt.</p>'}else{bt.disabled=false}
    }).catch(function(){f.submit()});
  })});
})();
