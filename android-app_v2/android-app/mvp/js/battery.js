// Modelo conservador orientativo, no controlador ni límites certificados.
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const rad=Math.PI/180;
export function solarDay(date,lat,lon){
 if(!Number.isFinite(lat)||Math.abs(lat)>90||!Number.isFinite(lon)||Math.abs(lon)>180||!Number.isFinite(date.getTime())) throw Error('Coordenadas o fecha inválidas');
 const y=date.getFullYear(), n=(Date.UTC(y,date.getMonth(),date.getDate())-Date.UTC(y,0,1))/86400000+1;
 const days=(Date.UTC(y+1,0,1)-Date.UTC(y,0,1))/86400000;
 const a=2*Math.PI*(n-1)/days;
 const dec=.006918-.399912*Math.cos(a)+.070257*Math.sin(a)-.006758*Math.cos(2*a)+.000907*Math.sin(2*a)-.002697*Math.cos(3*a)+.00148*Math.sin(3*a);
 const eq=229.18*(.000075+.001868*Math.cos(a)-.032077*Math.sin(a)-.014615*Math.cos(2*a)-.040849*Math.sin(2*a));
 const h=24/Math.PI*Math.acos(clamp(-Math.tan(lat*rad)*Math.tan(dec),-1,1));
 const noon=12-lon/15-eq/60-date.getTimezoneOffset()/60;
 return {day:h,night:24-h,rise:noon-h/2,set:noon+h/2};
}
function interp(t,points){if(t<=points[0][0])return points[0][1];for(let i=1;i<points.length;i++){const [x,y]=points[i], [a,b]=points[i-1];if(t<=x)return b+(y-b)*(t-a)/(x-a);}return points.at(-1)[1];}
export function thermal(t){return {charge:interp(t,[[0,0],[5,.25],[10,.5],[15,1],[30,1],[35,.5],[40,0]]),discharge:interp(t,[[-20,0],[-10,.25],[0,.5],[10,1],[30,1],[35,.75],[40,.5],[45,0]])};}
export function batteryPlan({date,lat,lon,temp,min,initial=min,units,kwh,voltage=51.2}){
 if(![temp,min,initial,units,kwh,voltage].every(Number.isFinite)||min<0||min>60||initial<0||initial>100||units<=0||kwh<=0||voltage<=0)throw Error('Datos de batería inválidos');
 const sun=solarDay(date,lat,lon), capacity=units*kwh*1000/voltage, target=min+40, g=thermal(temp);
 const cap=10, q=capacity*Math.max(0,target-initial)/100;
 const charge=sun.day>0?Math.floor(Math.min(q/sun.day,cap*g.charge)):0;
 const stored=charge*sun.day, peak=initial+100*stored/capacity;
 const available=capacity*Math.max(0,peak-min)/100;
 const discharge=sun.night>0?Math.floor(Math.min(available/sun.night,cap*g.discharge)):0;
 const used=discharge*sun.night, end=peak-100*used/capacity;
 return {...sun,capacity,target,initial,min,charge,discharge,peak,end,storedKwh:stored*voltage/1000,usedKwh:used*voltage/1000};
}
