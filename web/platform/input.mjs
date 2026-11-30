// Browser input adapter for the existing game logic; no CPU emulation.
export const Keys=Object.freeze({A:1,B:2,SELECT:4,START:8,RIGHT:16,LEFT:32,UP:64,DOWN:128,R:256,L:512});
export class Input {
  constructor(){this.sources=new Map();}
  set(source,mask){if(mask)this.sources.set(source,mask&1023);else this.sources.delete(source);}
  clear(){this.sources.clear();}
  get held(){let mask=0;for(const value of this.sources.values())mask|=value;return mask;}
  get register(){return 1023^this.held;}
}
export function bindInput(input,root=window){
 const map={ArrowUp:Keys.UP,ArrowDown:Keys.DOWN,ArrowLeft:Keys.LEFT,ArrowRight:Keys.RIGHT,z:Keys.A,x:Keys.B,Enter:Keys.START,Shift:Keys.SELECT,a:Keys.L,s:Keys.R};
 root.addEventListener('keydown',e=>{if(map[e.key]){e.preventDefault();input.set('key:'+e.key,map[e.key]);}});
 root.addEventListener('keyup',e=>input.set('key:'+e.key,0));
 root.addEventListener('blur',()=>input.clear());
}
