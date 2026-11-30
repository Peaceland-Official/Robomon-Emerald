import assert from 'node:assert/strict';
import {Input,Keys} from './input.mjs';
const i=new Input();
assert.equal(i.register,1023);
i.set('touch:1',Keys.RIGHT);i.set('touch:2',Keys.A);
assert.equal(i.held,17);assert.equal(i.register,1006);
i.set('touch:3',Keys.A);i.set('touch:2',0);assert.equal(i.held,17);
i.clear();assert.equal(i.held,0);
console.log('input contract passed');
