// Persistent 128 KiB flash backing store; engine integration remains separate.
export const FLASH_SIZE=128*1024;
export class SaveFlash {
 constructor(storage,key='robomon.flash.v1'){this.storage=storage;this.key=key;this.bytes=new Uint8Array(FLASH_SIZE).fill(255);}
 load(){const raw=this.storage.getItem(this.key);if(raw===null)return false;const decoded=atob(raw);if(decoded.length!==FLASH_SIZE)throw new Error('Invalid save length');for(let i=0;i<FLASH_SIZE;i++)this.bytes[i]=decoded.charCodeAt(i);return true;}
 flush(){let raw='';for(let i=0;i<this.bytes.length;i+=8192)raw+=String.fromCharCode(...this.bytes.subarray(i,i+8192));this.storage.setItem(this.key,btoa(raw));}
 eraseSector(index){if(!Number.isInteger(index)||index<0||index>=32)throw new RangeError('Invalid flash sector');this.bytes.fill(255,index*4096,(index+1)*4096);}
 program(offset,data){if(!Number.isInteger(offset)||offset<0||offset+data.length>FLASH_SIZE)throw new RangeError('Invalid flash range');for(let i=0;i<data.length;i++)this.bytes[offset+i]&=data[i];}
}
