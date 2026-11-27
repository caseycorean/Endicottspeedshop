(function(){var t=document.getElementById('menuToggle'),s=document.getElementById('sidebar'),c=document.getElementById('closeBtn');if(!t)return;
function o(){s.classList.add('open');t.setAttribute('aria-expanded','true');c.focus()}function x(){if(!s.classList.contains('open'))return;s.classList.remove('open');t.setAttribute('aria-expanded','false');t.focus()}
t.addEventListener('click',o);c.addEventListener('click',x);document.addEventListener('keydown',function(e){if(e.key==='Escape')x()});})();

(() => {
  const directory = document.querySelector('.ess-directory');
  if (!directory) return;
  const summary = directory.querySelector('summary');
  const wide = matchMedia('(min-width: 700px)');
  const sync = () => { directory.open = wide.matches; };
  sync();
  wide.addEventListener('change', sync);
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !wide.matches && directory.open) {
      directory.open = false;
      summary.focus();
    }
  });
  directory.querySelector('nav').addEventListener('click', event => {
    if (!wide.matches && event.target.closest('a')) directory.open = false;
  });
})();
