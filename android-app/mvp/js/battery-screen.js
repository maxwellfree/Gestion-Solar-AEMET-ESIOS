import {mountEmergency} from './emergency.js';
import {charts,annualChart} from './battery-charts.js';
const KEY='gs.battery.v2';
const fmt=(x,n=2)=>Number(x).toFixed(n);
export function triangleWeights(x,y){
  const b=Math.max(0,Math.min(1,(180-y)/150));
  const e=Math.max(0,Math.min(1-b,(x-20)/280-b/2));
  return [1-b-e,e,b];
}
export function localISO(d){const z=-d.getTimezoneOffset(), sign=z<0?'-':'+', pad=n=>String(n).padStart(2,'0');return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}${sign}${pad(Math.floor(Math.abs(z)/60))}:${pad(Math.abs(z)%60)}`;}
export function renderBattery(root,config,coords,api){
 let saved={};try{saved=JSON.parse(localStorage.getItem(KEY)||'{}');}catch{}
 root.innerHTML=`<div class="gs-bat"><h2>Gestión de baterías V2.1</h2><p>Motor Python compartido · asesoramiento manual</p><div class="gs-bat-card"><label>SOC actual (%)<input id="b-soc" type="number" min="0" max="100" step="0.5"></label><label>SOC mínimo (%)<input id="b-min" type="number" min="0" max="99" step="0.5"></label><label>Temperatura batería (°C)<input id="b-temp" type="number" min="-30" max="65" step="0.5"></label><label>Algoritmo<select id="b-strategy"><option value="estatico">Configuración manual (corrientes constantes)</option><option value="dinamico">Planificación dinámica</option></select></label><label>Modo<select id="b-mode"><option value="autoconsumo">Autoconsumo</option><option value="economia">Economía</option><option value="conservacion">Conservación</option><option value="equilibrado">Equilibrado</option><option value="personalizado">Personalizado</option><option value="autonomo">Autónomo (sin previsión)</option></select></label><svg id="b-triangle" viewBox="0 0 320 210" role="img" aria-label="Triángulo de ponderaciones"><path d="M20 180 L300 180 L160 30 Z" fill="#e0efe8" stroke="#47796b" stroke-width="2"/><text x="160" y="18" text-anchor="middle">Conservación</text><text x="5" y="200">Autoconsumo</text><text x="315" y="200" text-anchor="end">Economía</text><circle id="b-dot" r="7" fill="#145c48"/></svg><p id="b-weights"></p><label>Pesos personalizados (A, E, B)<input id="b-custom" type="text" placeholder="20, 10, 70"></label><button id="b-run" class="gs-bat-run">Calcular recomendación</button><p class="gs-hint">El cálculo predictivo reutiliza el balance del día; no consulta AEMET ni ESIOS. Actualiza el plan general si falta.</p></div><details class="gs-bat-card"><summary>Emergencia · apagón (sin Internet)</summary><div id="b-emergency"></div></details><div id="b-out" aria-live="polite"></div></div>`;
 const $=id=>root.querySelector('#b-'+id);let w=saved.weights||[1/3,1/3,1/3];
 $('soc').value=saved.soc??55;$('min').value=saved.min??35;$('temp').value=saved.temp??20;$('mode').value=saved.mode||'equilibrado';$('strategy').value=saved.strategy||'estatico';
 const invalidateEmergency=mountEmergency($('emergency'),config,()=>Number($('soc').value),()=>Number($('min').value));
 let revision=0,customValid=true;const invalidate=()=>{revision++;invalidateEmergency();$('out').textContent='Parámetros modificados. Calcula de nuevo.';};
 for(const k of ['soc','min','temp','strategy'])$(k).oninput=invalidate;
 function show(){ $('dot').setAttribute('cx',20+280*w[1]+140*w[2]);$('dot').setAttribute('cy',180-150*w[2]);$('weights').textContent=w.map((v,i)=>['Autoconsumo','Economía','Conservación'][i]+': '+fmt(100*v,1)+'%').join(' · ');$('custom').value=w.map(v=>fmt(v*100,3)).join(', '); }
 $('mode').onchange=()=>{customValid=true;invalidate();const p={autoconsumo:[1,0,0],economia:[0,1,0],conservacion:[0,0,1],equilibrado:[1/3,1/3,1/3],autonomo:[0,0,1]};w=p[$('mode').value]||w;show();};
 $('triangle').onclick=e=>{customValid=true;invalidate();const r=$('triangle').getBoundingClientRect();w=triangleWeights((e.clientX-r.left)*320/r.width,(e.clientY-r.top)*210/r.height);$('mode').value='personalizado';show();};
 $('custom').onchange=()=>{invalidate();const a=$('custom').value.split(',').map(Number),sum=a.reduce((x,y)=>x+y,0);if(a.length===3&&a.every(x=>Number.isFinite(x)&&x>=0)&&sum>0){customValid=true;w=a.map(x=>x/sum);$('mode').value='personalizado';show();}else {customValid=false;$('out').textContent='Pesos inválidos.';}};show();
 $('run').onclick=async()=>{const out=$('out'),button=$('run');const rev=++revision;button.disabled=true;out.textContent='Calculando…';try{
  if(!customValid)throw Error('Corrige los pesos personalizados.');
  if(!['soc','min','temp'].every(k=>$(k).value!==''&&$(k).validity.valid))throw Error('Revisa SOC y temperatura.');
  const soc=Number($('soc').value),min=Number($('min').value),temp=Number($('temp').value),mode=$('mode').value,strategy=$('strategy').value,now=localISO(new Date());
  const cfg=JSON.parse(JSON.stringify(config));cfg.location.latitude=cfg.location.latitude??coords?.latitude;cfg.location.longitude=cfg.location.longitude??coords?.longitude;
  if(mode==='autonomo'&&(cfg.location.latitude==null||cfg.location.longitude==null))throw Error('Introduce coordenadas en Ajustes.');
  const plan=api.lastResult;const balance=plan?.energy?.balance;
  if(mode!=='autonomo'&&(!balance?.length||Boolean(plan.demo)!==Boolean(api.demo)||plan.input?.date!==now.slice(0,10)||plan.input?.municipio!==cfg.location.municipality))throw Error('No hay balance válido de hoy para esta instalación. Actualiza el plan general o usa autónomo.');
  const engine=await api.ensureEngine();if(!engine.runBattery)throw Error('Motor Python no disponible. No se generarán recomendaciones ficticias.');
  if(rev!==revision)return;
  const r=await engine.runBattery({config:cfg,soc:soc/100,minimum:min/100,temperature:temp,mode,strategy,weights:w,now,balance});
  if(rev!==revision)return;
  try{localStorage.setItem(KEY,JSON.stringify({soc,min,temp,mode,strategy:$('strategy').value,weights:w}));}catch{}
  if(r.mode==='autonomo'){out.innerHTML=`<div class="gs-bat-card"><h3>Autónomo · ${r.daylight?'día':'noche'}</h3><p>Horas restantes: ${fmt(r.hours_remaining)}</p><p>Max A Charge: <strong>${r.charge_a} A</strong> · Max A Discharge: <strong>${r.discharge_a} A</strong></p><p>Techo teórico: ${fmt(r.soc_target*100,1)}%</p></div>`+annualChart(r);}
  else{const rows=r.schedule;out.innerHTML=`<div class="gs-bat-card"><h3>${plan.demo?'DEMO · datos sintéticos':'Plan predictivo'}</h3><p>Importación ${fmt(r.grid_import_kwh)} kWh · Exportación ${fmt(r.export_kwh)} kWh</p><p>Coste neto ${fmt(r.cost_eur)} € · Estrés ${fmt(r.stress_index,5)}</p><p>SOC final ${fmt(r.soc_final*100,1)}% · Techo ${fmt(r.soc_target*100,1)}%</p><table class="gs-bat-table"><thead><tr><th>Hora</th><th>Carga A</th><th>Desc. A</th><th>SOC final</th></tr></thead><tbody>${rows.map(v=>`<tr><td>${v.hora}</td><td>${fmt(v.charge_a,1)}</td><td>${fmt(v.discharge_a,1)}</td><td>${fmt(v.soc_end*100,1)}%</td></tr>`).join('')}</tbody></table><p>SOC inicial supuesto al inicio de la siguiente hora completa.</p><p id="b-source-note"></p></div>`;}
  if(r.mode==='estatico'){const top=document.createElement('section');top.className='gs-bat-card';top.innerHTML=`<h3>${plan.demo?'DEMO · ':''}Configuración manual del inversor</h3><div class="gs-bat-grid"><div>Max A Charge<strong>${r.charge_limit_a} A</strong></div><div>Max A Discharge<strong>${r.discharge_limit_a} A</strong></div></div><p>Horizonte ${r.schedule[0].hora}–24:00 · SOC inicial ${fmt(r.schedule[0].soc_start*100,1)}%</p><p>Coste ajustado: ${fmt(r.adjusted_cost_eur)} € · SOC máximo previsto: ${fmt(r.soc_peak*100,1)}%</p>`;for(const explanation of r.explanations){const p=document.createElement('p');p.textContent=explanation;top.append(p);}out.prepend(top);out.insertAdjacentHTML('beforeend',charts(r));}else if(r.mode!=='autonomo'){out.insertAdjacentHTML('beforeend',charts(r));}
  const note=out.querySelector('#b-source-note');if(note)note.textContent=Object.entries(plan.source_origins||{}).map(([k,v])=>k+': '+v).join(' · ')+(plan.sources?.pvgis?.status==='fallback'?' · PVGIS: estimación cielo despejado':'');
  out.insertAdjacentHTML('beforeend','<p class="gs-bat-warning">Solo asesoramiento. Corrientes medias previstas, no órdenes al inversor. BMS y fabricante prevalecen. El techo SOC no se impone físicamente. El estrés no predice vida útil.</p>');
 }catch(e){if(rev===revision)out.textContent=e.message||String(e);}finally{button.disabled=false;}};
}
