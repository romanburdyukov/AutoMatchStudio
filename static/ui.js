const $=id=>document.getElementById(id)
const money=n=>n.toLocaleString('ru-RU')+' ₽'
let cars=[], only=false, picks=null, online=false, revision=0
let saved=new Set(JSON.parse(localStorage.getItem('autoFav')||'[]')), pair=new Set()
function filtered(){
 return cars.filter(c=>(!only||saved.has(c.id)) &&
 c.name.toLowerCase().includes($('search').value.toLowerCase().trim()) &&
 (!$('drive').value||c.drive===$('drive').value) &&
 ['year','hp'].every(k=>c[k]>=Number($(k).value)) &&
 ['price','fuel'].every(k=>!$(k).value||c[k]<=Number($(k).value)))
}
function render(){
 let list=picks?picks.map(i=>cars[i]):filtered(), key=$('sort').value
 if(key)list.sort((a,b)=>(a[key]-b[key])*(key==='hp'?-1:1))
 $('count').textContent=(picks?'Рекомендации · ':'Найдено · ')+list.length
 $('fav').textContent='Избранное · '+saved.size
 $('cmp').textContent='Сравнение · '+pair.size
 $('all').classList.toggle('on',!only)
 $('fav').classList.toggle('on',only)
 $('heading').textContent=only?'Избранное':'Подбор автомобиля'
 $('cards').innerHTML=list.map(c=>{
 let i=c.id,s=saved.has(i),p=pair.has(i)
 return `<article><div class="photo" role="img" aria-label="${c.name}" style="--x:${i%3*50}%;--y:${[9.6,51.8,94][Math.floor(i/3)]}%"></div>
 <button class="heart ${s?'saved':''}" data-save="${i}" aria-label="Избранное ${c.name}" aria-pressed="${s}">${s?'♥':'♡'}</button>
 <div class="details"><div class="bar"><h3>${c.name}</h3><small>${c.year}</small></div>
 <div class="spec">${c.body} · ${c.drive} привод<br>${c.hp} л.с. &nbsp; / &nbsp; ${c.fuel} л/100 км</div>
 <div class="bar"><b>${money(c.price)}</b><button data-pair="${i}" aria-pressed="${p}" class="compare ${p?'on':''}">${p?'✓ Выбрано':'+ Сравнить'}</button></div></div></article>`
 }).join('') || '<p>Нет моделей. Проверьте избранное или сбросьте фильтры.</p>'
}
function refresh(){
 revision++;picks=null;$('send').disabled=false
 $('info').textContent=online?'OpenRouter · При подборе запрос и модели отправляются в ИИ.':'Локальный подбор · Задайте бюджет в фильтрах, а в запросе укажите пожелания.'
 render()
}
const filters=['price','year','hp','drive','fuel','search']
filters.forEach(id=>$(id).oninput=refresh)
$('reset').onclick=()=>{[...filters,'sort','query'].forEach(id=>$(id).value='');refresh()}
$('all').onclick=()=>{only=false;refresh()}
$('fav').onclick=()=>{only=true;refresh()}
$('sort').onchange=render
$('cards').onclick=e=>{
 const b=e.target.closest('button');if(!b)return
 const save=b.hasAttribute('data-save'), set=save?saved:pair,i=Number(save?b.dataset.save:b.dataset.pair)
 if(set.has(i))set.delete(i)
 else if(!save&&pair.size===3){$('info').textContent='Можно сравнить до трёх авто. Снимите одну отметку.';return}
 else set.add(i)
 if(save)localStorage.setItem('autoFav',JSON.stringify([...saved]))
 if(save&&only)refresh();else render()
}
$('cmp').onclick=()=>{
 if(pair.size<2){$('info').textContent='Нажмите «+ Сравнить» на двух или трёх карточках.';return}
 const items=[...pair].map(i=>cars[i])
 const fields={name:'Модель',price:'Цена',year:'Год',hp:'Мощность, л.с.',drive:'Привод',fuel:'Расход, л/100 км',body:'Кузов'}
 $('table').innerHTML='<table>'+Object.entries(fields).map(([k,v])=>{
 const tag=k==='name'?'th':'td'
 return '<tr><td>'+v+'</td>'+items.map(c=>'<'+tag+'>'+(k==='price'?money(c[k]):c[k])+'</'+tag+'>').join('')+'</tr>'
 }).join('')+'</table>'
 $('modal').showModal()
}
$('close').onclick=()=>$('modal').close()
$('assist').onsubmit=async e=>{
 e.preventDefault()
 const token=++revision, ids=filtered().map(c=>c.id)
 if(!ids.length){$('info').textContent='Сначала расширьте фильтры.';return}
 $('send').disabled=true;$('info').textContent='Подбираем автомобили…'
 try{
 const res=await fetch('/recommend',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ids,query:$('query').value})})
 const data=await res.json()
 if(token!==revision)return
 if(!res.ok)throw Error(data.error)
 picks=data.ids;$('sort').value=''
 $('info').textContent=data.mode+' · Лучшее совпадение — '+cars[picks[0]].name
 render()
 }catch(err){if(token===revision)$('info').textContent=err.message}
 finally{if(token===revision)$('send').disabled=false}
}
fetch('/cars').then(r=>r.json()).then(data=>{cars=data.cars;online=data.online;refresh()}).catch(()=>$('info').textContent='Не удалось загрузить каталог. Обновите страницу.')
