import assert from 'node:assert/strict';
import {rgb555,convertFrame,WIDTH,HEIGHT} from './video.mjs';
assert.deepEqual(rgb555(31),[255,0,0,255]);
assert.deepEqual(rgb555(992),[0,255,0,255]);
assert.deepEqual(rgb555(31744),[0,0,255,255]);
const src=new Uint16Array(WIDTH*HEIGHT),dst=new Uint8ClampedArray(src.length*4);src[0]=32767;convertFrame(src,dst);assert.deepEqual([...dst.slice(0,8)],[255,255,255,255,0,0,0,255]);
