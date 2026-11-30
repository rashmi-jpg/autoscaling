const $ = id => document.getElementById(id);
const api = m => fetch('/api/vm', {method: m});
const setLoad = v => fetch('/api/load', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({load:v})});
$('load').oninput = e => setLoad(+e.target.value);
const col = c => c > 70 ? '#d93025' : c < 30 ? '#1f6feb' : '#12a150';
const fmt = s => s < 60 ? Math.floor(s) + 's' : Math.floor(s/60) + 'm ' + Math.floor(s%60) + 's';
function draw(ms, cfg){
  const c = $('chart'), g = c.getContext('2d'), W = c.width, H = c.height, L = 40, R = 40, T = 12, B = 22, pw = W-L-R, ph = H-T-B;
  g.clearRect(0,0,W,H); g.font = '11px Segoe UI'; g.fillStyle = '#6b778c'; g.strokeStyle = '#e8ecf3'; g.lineWidth = 1;
  for (let i = 0; i <= 4; i++){ const y = T + ph*i/4; g.beginPath(); g.moveTo(L,y); g.lineTo(W-R,y); g.stroke();
    g.textAlign = 'right'; g.fillText(100 - i*25 + '%', L-6, y+4); g.textAlign = 'left'; g.fillText(Math.round(cfg.max_vms*(1-i/4)), W-R+6, y+4); }
  const X = i => L + i*pw/59, Yc = v => T + ph*(1 - v/100), Yn = v => T + ph*(1 - v/cfg.max_vms);
  g.setLineDash([6,4]); g.strokeStyle = '#d93025'; g.lineWidth = 1;
  [cfg.scale_up_at, cfg.scale_down_at].forEach(t => { g.beginPath(); g.moveTo(L,Yc(t)); g.lineTo(W-R,Yc(t)); g.stroke(); }); g.setLineDash([]);
  if (!ms.length) return;
  g.beginPath(); ms.forEach((m,i) => i ? g.lineTo(X(i),Yc(m.avg_cpu)) : g.moveTo(X(i),Yc(m.avg_cpu)));
  g.lineTo(X(ms.length-1),T+ph); g.lineTo(X(0),T+ph); g.fillStyle = 'rgba(31,111,235,.12)'; g.fill();
  g.beginPath(); g.strokeStyle = '#1f6feb'; g.lineWidth = 2; ms.forEach((m,i) => i ? g.lineTo(X(i),Yc(m.avg_cpu)) : g.moveTo(X(i),Yc(m.avg_cpu))); g.stroke();
  g.beginPath(); g.strokeStyle = '#12a150'; ms.forEach((m,i) => { const y = Yn(m.vm_count); if (!i) g.moveTo(X(i),y); else { g.lineTo(X(i),Yn(ms[i-1].vm_count)); g.lineTo(X(i),y); } }); g.stroke();
}
async function refresh(){
  const s = await (await fetch('/api/state')).json(), now = Date.now()/1000, cfg = s.cfg, run = s.vms.filter(v => v.status === 'running');
  const avg = run.length ? run.reduce((a,v) => a+v.cpu, 0)/run.length : 0;
  $('n').textContent = run.length; $('range').textContent = `min ${cfg.min_vms} · max ${cfg.max_vms}`;
  $('avg').textContent = avg.toFixed(0) + '%'; $('avg').style.color = col(avg);
  $('avgState').textContent = avg > cfg.scale_up_at ? 'High — scale-out zone' : avg < cfg.scale_down_at ? 'Low — scale-in zone' : 'Healthy range';
  $('ld').textContent = s.load; $('lv').textContent = s.load; $('load').value = s.load;
  const e = s.events[0], recent = e && now - e.ts < 8;
  $('act').textContent = recent ? (e.kind === 'scale-up' ? 'Scaling Out' : 'Scaling In') : 'Stable';
  $('lastEv').textContent = e ? e.msg : 'No events yet';
  $('pUp').textContent = `CPU > ${cfg.scale_up_at}%`; $('pDown').textContent = `CPU < ${cfg.scale_down_at}%`;
  $('pMin').textContent = cfg.min_vms; $('pMax').textContent = cfg.max_vms; $('pCd').textContent = cfg.cooldown + ' s';
  $('cnt').textContent = s.vms.length + ' total';
  $('vms').innerHTML = s.vms.map(v => `<tr><td><b>${v.name}</b></td><td><span class="badge ${v.status}">${v.status}</span></td>
    <td><span class="bar"><i style="width:${v.cpu}%;background:${col(v.cpu)}"></i></span>${v.cpu.toFixed(0)}%</td><td>${fmt(now-v.created)}</td>
    <td>${new Date(v.created*1000).toLocaleTimeString()}</td></tr>`).join('');
  $('log').innerHTML = s.events.map(e => `<tr><td>${new Date(e.ts*1000).toLocaleTimeString()}</td>
    <td class="${e.kind === 'scale-up' ? 'ev-up' : 'ev-down'}">${e.kind === 'scale-up' ? 'Scale out' : 'Scale in'}</td><td>${e.msg}</td></tr>`).join('');
  $('clock').textContent = new Date().toLocaleString(); draw(s.metrics, cfg);
}
setInterval(refresh, 1000); refresh();
