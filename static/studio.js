const form=document.querySelector('form')
const cards=document.querySelector('#cards'), summary=document.querySelector('#summary')
const sort=document.querySelector('#sort')
const rub=n=>n.toLocaleString('ru-RU')+' ₽'
let rows=[], ticket=0
function render(){
 if(!rows.length)return
 const count=rows.filter(c=>c.balance>=0).length
 summary.textContent='В пределах бюджета · '+count+' из '+rows.length
 cards.innerHTML=[...rows].sort((a,b)=>a[sort.value]-b[sort.value]).map(c=>`
 <article><div role="img" aria-label="${c.name}" class="photo" style="--x:${c.id%3*50}%;--y:${[9.6,51.8,94][Math.floor(c.id/3)]}%"></div>
 <div class="details"><div class="bar"><h3>${c.name}</h3><small>${c.year}</small></div>
 <p>Покупка<span>${rub(c.price)}</span></p>
 <p>Топливо · ${c.fuel.toLocaleString('ru-RU')} л/100 км<span>${rub(c.annual)}</span></p>
 <hr><div class="bar">Итого<b>${rub(c.total)}</b></div>
 <output class="${c.balance<0?'over':''}">${c.balance<0?'Сверх бюджета':'Остаток'} · ${rub(Math.abs(c.balance))}</output></div></article>`).join('')
}
async function calculate(e){
 e.preventDefault()
 const id=++ticket
 const body=Object.fromEntries([...new FormData(form)].map(([k,v])=>[k,Number(v)]))
 try{
  const response=await fetch('/plan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
  if(!response.ok)throw Error()
  const data=await response.json()
  if(id===ticket){rows=data;render()}
 }catch{if(id===ticket)summary.textContent='Не удалось рассчитать. Проверьте числа и подключение к серверу.'}
}
form.oninput=()=>{ticket++;rows=[];cards.replaceChildren();summary.textContent='Нажмите «Рассчитать» для обновления'}
form.onsubmit=calculate
sort.onchange=render
form.requestSubmit()
