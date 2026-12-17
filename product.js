(()=>{
function accessibility(){document.querySelectorAll('.nav-item,.card[data-slug]').forEach(e=>{e.tabIndex=0;e.setAttribute('role','button');if(!e.dataset.keyboard){e.dataset.keyboard='1';e.addEventListener('keydown',v=>{if(v.key==='Enter'||v.key===' '){v.preventDefault();e.click();}})}})}
function setMenu(open){const side=document.getElementById('sidebar'),button=document.getElementById('menuToggle');if(!side||!button)return;side.classList.toggle('is-open',open);button.setAttribute('aria-expanded',String(open));button.textContent=open?'Close':'Catalog';}
document.addEventListener('DOMContentLoaded',()=>{const btn=document.getElementById('menuToggle');if(btn)btn.addEventListener('click',()=>setMenu(btn.getAttribute('aria-expanded')!=='true'));accessibility();const app=document.querySelector('.app');if(app)new MutationObserver(accessibility).observe(app,{childList:true,subtree:true});});
document.addEventListener('keydown',e=>{if(e.key==='Escape')setMenu(false)});
window.addEventListener('hashchange',()=>{const slug=location.hash.slice(1);if(slug&&typeof openPost==='function')openPost(slug);});
document.addEventListener('click',async e=>{
 if(e.target.closest('.nav-item,.card[data-slug],[data-open]'))setMenu(false);
 const share=e.target.closest('.share-article');if(!share)return;
 const slug=location.hash.slice(1)||location.pathname.split('/').pop().replace(/\.html$/,'');
 const url=location.origin+'/content/'+slug;
 const status=share.parentElement.querySelector('.share-status');
 try{await navigator.clipboard.writeText(url);if(status)status.textContent='Link copied';}catch(err){if(status)status.textContent=url;}
});
})();
