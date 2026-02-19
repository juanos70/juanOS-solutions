async function api(path, method='GET', body=null){
  const opts = { method, headers: {} };
  if (body){ opts.headers['Content-Type']='application/json'; opts.body = JSON.stringify(body); }
  const r = await fetch(path, opts);
  return r.json();
}

function render(list){
  const c = document.getElementById('list'); c.innerHTML='';
  if (!list || list.length==0){ c.innerText='No devices'; return; }
  list.forEach(d=>{
    const el = document.createElement('div'); el.className='dev';
    let info = `<b>${d.name}</b> (${d.type}) pin ${d.pin} <br/>`;
    if (d.type=='relay') info += `Estado: ${d.value? 'ON':'OFF'} <button onclick="ctl(${d.id},'relay',${d.value?0:1})">${d.value? 'OFF':'ON'}</button>`;
    else if (d.type=='servo') info += `Ángulo: ${d.value} <input id="s${d.id}" type="range" min="0" max="180" value="${d.value}" onchange="servo(${d.id},this.value)"><span id="sv${d.id}">${d.value}</span>`;
    else if (d.type=='dht11') info += `Lectura: ${d.value==-1? 'err': Math.floor(d.value/100)+'°C '+(d.value%100)+'%' }`;
    info += ` <button style="float:right;background:#dc3545" onclick="del(${d.id})">Eliminar</button>`;
    el.innerHTML = info;
    c.appendChild(el);
  });
}

async function refresh(){
  try {
    const r = await api('/api/devices');
    render(r.devices);
  } catch(e){ console.error(e); }
}

async function addDevice(){
  const name = document.getElementById('name').value || 'device';
  const type = document.getElementById('type').value;
  const pin = parseInt(document.getElementById('pin').value);
  await api('/api/devices','POST',{name,type,pin});
  refresh();
}

async function del(id){ if(!confirm('Eliminar?')) return; await fetch('/api/devices/'+id, { method:'DELETE' }); refresh(); }

async function ctl(id,type,value){ await api('/api/control','POST',{id,type,value}); refresh(); }

async function servo(id,angle){ document.getElementById('sv'+id).innerText = angle; await api('/api/control','POST',{id,type:'servo',value:parseInt(angle)}); }

async function setWifi(){ const s=document.getElementById('ssid').value; const p=document.getElementById('pw').value; const r=await api('/api/wifi','POST',{ssid:s,pass:p}); document.getElementById('wifiRes').innerText = JSON.stringify(r); }

setInterval(refresh,2000);
window.onload = refresh;
