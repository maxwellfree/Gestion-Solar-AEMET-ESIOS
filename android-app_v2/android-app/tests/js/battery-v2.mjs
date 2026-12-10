import assert from 'node:assert/strict';
import {triangleWeights,localISO} from '../../mvp/js/battery-screen.js';
assert.deepEqual(triangleWeights(20,180),[1,0,0]);
assert.deepEqual(triangleWeights(300,180),[0,1,0]);
assert.deepEqual(triangleWeights(160,30),[0,0,1]);
assert.ok(Math.abs(triangleWeights(160,130).reduce((a,b)=>a+b,0)-1)<1e-12);
assert.match(localISO(new Date()),/T\d\d:\d\d:\d\d[+-]\d\d:\d\d$/);
console.log('5 checks V2 JS OK');
