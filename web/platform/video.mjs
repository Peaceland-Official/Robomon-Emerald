// Native engine framebuffer presentation. Does not execute ROM instructions.
export const WIDTH=240, HEIGHT=160;
export function rgb555(value){const expand=n=>(n<<3)|(n>>2);return [expand(value&31),expand((value>>5)&31),expand((value>>10)&31),255];}
export function convertFrame(source,target){if(source.length!==WIDTH*HEIGHT||target.length!==WIDTH*HEIGHT*4)throw new RangeError('Invalid framebuffer');for(let i=0;i<source.length;i++){const v=source[i],r=v&31,g=(v>>5)&31,b=(v>>10)&31;target[i*4]=(r<<3)|(r>>2);target[i*4+1]=(g<<3)|(g>>2);target[i*4+2]=(b<<3)|(b>>2);target[i*4+3]=255;}}
export class Video {
 constructor(canvas){canvas.width=WIDTH;canvas.height=HEIGHT;canvas.style.imageRendering='pixelated';this.ctx=canvas.getContext('2d',{alpha:false});this.image=this.ctx.createImageData(WIDTH,HEIGHT);}
 present(frame){convertFrame(frame,this.image.data);this.ctx.putImageData(this.image,0,0);}
}
