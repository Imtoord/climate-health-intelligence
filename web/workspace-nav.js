const labels={en:{nav:'Workspace sections',explore:'Explore',research:'Research',evidence:'Evidence',decision:'Decision support',institution:'Institutions',stored:'Data platform'},ar:{nav:'أقسام المنصة',explore:'استكشاف',research:'البحث العلمي',evidence:'الأدلة',decision:'دعم القرارات',institution:'المؤسسات',stored:'منصة البيانات'}};
const nav=document.getElementById('workspace-nav');
function selected(){const hash=location.hash||'#searchTitle';for(const a of nav.querySelectorAll('a')){if(a.hash===hash)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');}}
export function translateWorkspace(lang){const d=labels[lang];nav.setAttribute('aria-label',d.nav);for(const a of nav.querySelectorAll('[data-workspace]'))a.textContent=d[a.dataset.workspace];selected();}
window.addEventListener('hashchange',selected);
