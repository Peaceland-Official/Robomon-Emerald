// Original GBA frame cadence: 280896 cycles at 16777216 Hz.
export const FRAME_MS=280896/16777216*1000;
export class FrameClock {
 constructor(step,draw){this.step=step;this.draw=draw;this.last=null;this.acc=0;this.id=null;}
 tick=(now)=>{if(this.last!==null)this.acc+=Math.min(now-this.last,FRAME_MS*4);this.last=now;while(this.acc>=FRAME_MS){this.step();this.acc-=FRAME_MS;}this.draw();this.id=requestAnimationFrame(this.tick);};
 start(){if(this.id!==null)return;this.last=null;this.acc=0;this.id=requestAnimationFrame(this.tick);}
 stop(){if(this.id!==null)cancelAnimationFrame(this.id);this.id=null;this.last=null;this.acc=0;}
}
