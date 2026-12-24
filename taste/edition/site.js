const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],items=all('article'),cards=all('.card'),filters=all('[data-filter]'),main=$('main'),nav=$('nav'),input=$('input');
function menu(on){nav.classList.toggle('open',on);$('#menu').setAttribute('aria-expanded',on)}
function apply(i=0,query=''){
 menu(false);main.scrollTop=0;
 filters.forEach((v,k)=>v.setAttribute('aria-pressed',k===i));
 $('.grid').classList.toggle('filtered',!!i||!!query)
 cards.forEach(c=>c.hidden=i?c.dataset.type!==filters[i].textContent:!items[c.dataset.i].textContent.toLowerCase().includes(query.toLowerCase()))
 $('#empty').hidden=cards.some(c=>!c.hidden)
}
function reset(i=0){input.value='';$('#search').hidden=true;apply(i)}
filters.forEach((b,i)=>b.onclick=()=>i===4?show(5):reset(i))
function show(i){menu(false);items.forEach((a,k)=>a.hidden=k!==+i);$('dialog').showModal();$('dialog').scrollTop=0}
all('[data-i]').forEach(b=>b.onclick=()=>show(b.dataset.i))
$('.close').onclick=()=>$('dialog').close()
$('dialog').onclick=e=>{if(e.target===$('dialog'))$('dialog').close()}
$('#home').onclick=$('#all').onclick=()=>reset()
$('#up').onclick=()=>main.scrollTop=0
$('#menu').onclick=()=>menu(!nav.classList.contains('open'))
$('#find').onclick=()=>{if(!$('#search').hidden)return reset();reset();$('#search').hidden=false;input.focus()}
$('#search button').onclick=()=>reset()
input.oninput=()=>apply(0,input.value.trim())
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('dialog').open){menu(false);if(!$('#search').hidden)reset()}})
$('#share').onclick=async()=>{const text='Александр Борсин — бизнес-аналитик. Работы и заметки.'+(location.protocol.startsWith('http')?' '+location.href:'');try{await navigator.clipboard.writeText(text);$('#share').textContent='✓';setTimeout(()=>$('#share').textContent='↗',1600)}catch{prompt('Скопировать описание',text)}}
