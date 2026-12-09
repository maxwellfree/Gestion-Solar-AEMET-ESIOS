import assert from 'node:assert/strict';
import {batteryPlan,thermal,solarDay} from '../../mvp/js/battery.js';
const base={date:new Date(2026,11,9,12),lat:37.18,lon:-3.63,temp:20,min:35,units:2,kwh:5.12};
const p=batteryPlan(base);assert.equal(p.capacity,200);assert.equal(p.target,75);assert.equal(p.charge,8);assert.equal(p.discharge,5);assert(p.peak<=75&&p.end>=35);
assert.equal(batteryPlan({...base,temp:40}).charge,0);assert.equal(batteryPlan({...base,temp:0}).charge,0);assert.equal(batteryPlan({...base,initial:75}).charge,0);assert(batteryPlan({...base,initial:75}).discharge>0);assert.equal(thermal(35).charge,.5);assert.equal(thermal(40).discharge,.5);
assert(solarDay(new Date(2026,5,21),37.18,-3.63).day>14);assert(solarDay(new Date(2026,11,21),37.18,-3.63).day<10);
for(let m=0;m<12;m++)for(let t=-20;t<=50;t++)for(const initial of [30,35,55,75,99]){const r=batteryPlan({...base,date:new Date(2026,m,15),temp:t,initial});assert(r.charge>=0&&r.charge<=10&&r.discharge>=0&&r.discharge<=10);assert(r.peak<=Math.max(initial,75)+1e-8);assert(r.end>=Math.min(initial,35)-1e-8);}
console.log('Batería: pruebas correctas (4260 escenarios y casos específicos).');
