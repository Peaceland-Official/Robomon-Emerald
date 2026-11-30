import assert from 'node:assert/strict';
import {SaveFlash} from './save.mjs';
const map=new Map();const storage={getItem:k=>map.get(k)??null,setItem:(k,v)=>map.set(k,v)};
const a=new SaveFlash(storage);assert.equal(a.load(),false);a.program(0,[42]);a.flush();const b=new SaveFlash(storage);assert.equal(b.load(),true);assert.equal(b.bytes[0],42);b.eraseSector(0);assert.equal(b.bytes[0],255);assert.throws(()=>b.eraseSector(32));console.log('save contract passed');
