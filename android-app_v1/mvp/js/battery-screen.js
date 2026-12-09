import {batteryPlan} from './battery.js';
const key='gs.battery.conservation.v1';
const fmt=(x,n=1)=>x.toFixed(n).replace('.',',');
const clock=h=>{let m=((Math.round(h*60)%1440)+1440)%1440;return `${String(Math.floor(m/60)).padStart(2,'0')}:${String(m%60).padStart(2,'0')}`;};
export function renderBattery(root,config,coords){
 let saved={};try{saved=JSON.parse(localStorage.getItem(key)||'{}')||{};}catch{}
 root.innerHTML=`<div class="gs-bat"><h2>Conservación de baterías</h2><p class="gs-muted" id="bat-location"></p><p>Consignas orientativas para introducir manualmente en el inversor.</p><div class="gs-bat-card"><label>Temperatura interior (°C)<input id="bat-temp" type="number" step="0.5" min="-30" max="65"></label><label>SOC mínimo del inversor (%)<input id="bat-min" type="number" min="0" max="60" step="1"></label><label>SOC real al amanecer (%) · opcional<input id="bat-initial" type="number" min="0" max="100" step="1" placeholder="Igual al mínimo"></label><p class="gs-hint">Ventana objetivo: 40 puntos porcentuales. La temperatura ambiente no equivale necesariamente a la de las celdas.</p></div><div id="bat-output" aria-live="polite"></div></div>`;
 const $=id=>root.querySelector('#bat-'+id), loc=config.location||{}, b=config.battery||{};
 const lat=loc.latitude??coords?.latitude, lon=loc.longitude??coords?.longitude;
 $('location').textContent=[loc.municipality,loc.region].filter(Boolean).join(' · ');
 $('temp').value=saved.temp??20; $('min').value=saved.min??35; $('initial').value=saved.initial??'';
 function update(){
 const out=$('output');try{
 if(lat==null||lon==null)throw Error('Introduce latitud y longitud en Ajustes o actualiza los datos de ubicación con conexión.');
 if($('temp').value===''||$('min').value===''||!['temp','min','initial'].every(k=>$(k).validity.valid))throw Error('Revisa los valores introducidos.');
 const temp=Number($('temp').value), min=Number($('min').value), initial=$('initial').value===''?min:Number($('initial').value), date=new Date();
 if(!/SE-G5\.1/i.test(b.model||''))throw Error('Modelo calibrado como propuesta para Deye SE-G5.1 de 51,2 V; verifica el modelo configurado.');
 const args={date,lat:Number(lat),lon:Number(lon),temp,min,initial,units:Number(b.units),kwh:Number(b.capacity_kwh_unit)};
 const p=batteryPlan(args);try{localStorage.setItem(key,JSON.stringify({temp,min,initial:$('initial').value}));}catch{}
 const x=h=>35+h/24*285,y=s=>165-s*1.45;
 const daily=`<svg viewBox="0 0 335 205" role="img" aria-label="SOC teórico desde amanecer hasta amanecer siguiente"><rect x="35" y="${y(p.target)}" width="285" height="58" fill="#dcefe5"/>${[0,25,50,75,100].map(s=>`<path d="M35 ${y(s)} H320" stroke="#ddd"/><text x="30" y="${y(s)+4}" text-anchor="end">${s}%</text>`).join('')}<path d="M35 ${y(initial)} L${x(p.day)} ${y(p.peak)}" stroke="#b67800" stroke-width="3" fill="none"/><path d="M${x(p.day)} ${y(p.peak)} L320 ${y(p.end)}" stroke="#286bb0" stroke-width="3" fill="none"/><text x="35" y="181">Inicio</text><text x="${x(p.day)}" y="181" text-anchor="middle">Ocaso</text><text x="320" y="181" text-anchor="end">+24 h</text><text x="35" y="196">${clock(p.rise)}</text><text x="${x(p.day)}" y="196" text-anchor="middle">${clock(p.set)}</text></svg>`;
 const annual=Array.from({length:12},(_,m)=>batteryPlan({...args,date:new Date(date.getFullYear(),m,15,12)}));
 const ax=i=>35+i*285/11, ay=v=>125-v*10;
 const graph=`<svg viewBox="0 0 335 155" role="img" aria-label="Corrientes mensuales a temperatura constante">${[0,5,10].map(v=>`<path d="M35 ${ay(v)} H320" stroke="#ddd"/><text x="30" y="${ay(v)+4}" text-anchor="end">${v} A</text>`).join('')}${['charge','discharge'].map((k,i)=>`<polyline points="${annual.map((v,j)=>`${ax(j)},${ay(v[k])}`).join(' ')}" stroke="${i?'#286bb0':'#b67800'}" stroke-width="2.5" fill="none"/>`).join('')}${'EFMAMJJASOND'.split('').map((m,i)=>`<text x="${ax(i)}" y="143" text-anchor="middle">${m}</text>`).join('')}</svg>`;
 out.innerHTML=`<div class="gs-bat-card"><p>${date.toLocaleDateString('es-ES')} · ${fmt(Number(lat),2)}° latitud</p><p>Luz: ${fmt(p.day,2)} h · Noche: ${fmt(p.night,2)} h</p><p>Ventana objetivo: <strong>${min}–${p.target}%</strong></p><div class="gs-bat-grid"><div><small>Max A Charge</small><strong class="gs-bat-charge">${p.charge} A</strong><small>${Math.round(p.charge*51.2)} W nominales</small></div><div><small>Max A Discharge</small><strong class="gs-bat-discharge">${p.discharge} A</strong><small>${Math.round(p.discharge*51.2)} W nominales</small></div></div>${temp>=35||temp<=5?'<p class="gs-bat-warning">Restricción térmica activa. Verifica la temperatura real del BMS.</p>':''}<h3>Evolución teórica del SOC</h3>${daily}<p>SOC al ocaso: ${fmt(p.peak)}% · al amanecer: ${fmt(p.end)}%</p><p>Energía nominal: ${fmt(p.storedKwh,2)} kWh cargados / ${fmt(p.usedKwh,2)} kWh descargados.</p><h3>Corrientes durante el año</h3>${graph}<p class="gs-hint"><span class="gs-bat-charge">Carga</span> · <span class="gs-bat-discharge">Descarga</span>. Temperatura y SOC inicial constantes.</p></div><p class="gs-bat-warning">El SOC máximo no está impuesto al inversor. Si cambia el SOC inicial o la ventana efectiva, recalcula. Los límites no fuerzan la corriente. No desactives protecciones del BMS ni el respaldo de emergencia. Si el inversor no admite 0 A, no sustituyas por una corriente positiva: verifica cómo inhibir esa operación.</p><p class="gs-hint">Modelo ideal sin pérdidas, con suficiente sol y demanda; horas locales según zona horaria del teléfono (debe coincidir con la instalación). Límites térmicos heurísticos, no certificados. Respeta las instrucciones de equilibrado del fabricante.</p>`;
 }catch(e){out.textContent=e.message;}
 }
 root.querySelectorAll('input').forEach(el=>el.addEventListener('input',update));update();
}
