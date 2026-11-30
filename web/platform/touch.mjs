// Bind buttons with data-key attributes to the shared input adapter.
import {Keys} from './input.mjs';
export function bindTouch(container,input){
 const active=new Map();
 const release=e=>{const source=active.get(e.pointerId);if(source){input.set(source,0);active.delete(e.pointerId);}};
 container.style.touchAction='none';
 container.addEventListener('pointerdown',e=>{const button=e.target.closest('[data-key]');if(!button||!container.contains(button)||!Keys[button.dataset.key])return;e.preventDefault();const source='touch:'+e.pointerId;active.set(e.pointerId,source);input.set(source,Keys[button.dataset.key]);button.setPointerCapture(e.pointerId);});
 for(const event of ['pointerup','pointercancel','lostpointercapture'])container.addEventListener(event,release);
}
