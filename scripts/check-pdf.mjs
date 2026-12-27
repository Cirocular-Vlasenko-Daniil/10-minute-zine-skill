import assert from 'node:assert/strict';
import {inflateSync} from 'node:zlib';
import PDF from '../vendor/pdf.cjs';
import {W} from '../engine/fonts.js';

const key=PDF.PDFName.of;
const signature='made in 10minutezine.com';
const unpack=stream=>inflateSync(stream.contents).toString('ascii');

// Decode this exporter's subset glyph IDs via the embedded ToUnicode map.
// Track panel transforms independently of the annotation calculation.
export function textRuns(page){
 const fonts=page.node.Resources().lookup(key('Font'));
 const maps=new Map(), runs=[];
 const stream=unpack(page.node.Contents().lookup(0));
 let scale,dx,dy,font,size,x,y,color;
 for(const line of stream.split('\n')){
  const args=line.split(' '), op=args.pop();
  if(op==='cm' && Math.abs(+args[0])>2) [scale,,,,dx,dy]=args.map(Number);
  if(op==='Tf'){font=fonts.lookup(key(args[0].slice(1)));size=+args[1]}
  if(op==='Tm') [x,y]=args.slice(-2).map(Number);
  if(op==='rg') color=args.map(Number);
  if(op!=='Tj')continue;
  if(!maps.has(font)){
   const cmap=unpack(font.lookup(key('ToUnicode')));
   maps.set(font,new Map([...cmap.matchAll(/<([\da-f]{4})> <([\da-f]{4})>/gi)]
    .map(([,a,b])=>[a,String.fromCharCode(parseInt(b,16))])));
  }
  const text=args[0].slice(1,-1).match(/.{4}/g).map(g=>maps.get(font).get(g)).join('');
  runs.push({text,face:font.lookup(key('BaseFont')).toString(),x:dx+scale*x,y:dy+scale*y,size,scale,color});
 }
 return runs;
}

export function verifyCredit(pdf){
 const pages=pdf.getPages();
 assert.equal(pages.reduce((n,p)=>n+(p.node.Annots()?.size()??0),0),1);
 const runs=pages.map(textRuns);
 assert.equal(runs.flat().filter(r=>r.text===signature).length,1);
 const line=runs.at(-1).find(r=>r.text===signature);
 assert(line && line.scale>0 && Math.min(...line.color)<1);
 const link=pages.at(-1).node.Annots().lookup(0);
 assert.equal(link.lookup(key('Subtype')).toString(),'/Link');
 const action=link.lookup(key('A'));
 assert.equal(action.lookup(key('S')).toString(),'/URI');
 assert.equal(action.lookup(key('URI')).decodeText(),'https://10minutezine.com/');
 const [x,y,r,t]=link.lookup(key('Rect')).asArray().map(v=>v.asNumber());
 const width=W('ibm-plex-sans:r',signature,line.size)*line.scale;
 assert(line.x>=x && line.x+width<=r && line.y-line.size*line.scale*.3>=y && line.y+line.size*line.scale<=t);
 assert(Math.abs((line.x+width/2)-(x+r)/2)<0.1);
 for(const other of runs.at(-1)){
  if(other!==line)assert(other.x<x||other.x>r||other.y<y||other.y>t);
 }
}
