import assert from 'node:assert/strict';
import {mkdtemp,readFile,rm,readdir} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {verifyCredit,textRuns} from './check-pdf.mjs';
import {join} from 'node:path';
import {create} from './create.mjs';

import {pageDL} from '../engine/layout.js';
import {buildPDF} from '../engine/pdf.js';
import PDF from '../vendor/pdf.cjs';
import {W} from '../engine/fonts.js';
import {normalize,PT} from '../engine/model.js';
const tmp=await mkdtemp(fileURLToPath(new URL('../.zine-test-',import.meta.url)));
const input=JSON.parse(await readFile(new URL('../examples/walk.json',import.meta.url)));
const run=name=>create(input,join(tmp,name),{read:true,project:true});
try{
 for(const format of ['A4','Letter','A3']){
  input.format=format;
  if(format==='Letter'){input.pages[0].heading='Quiet walk';input.pages[3].field='hex'}
  await run(format);
  const file=n=>readFile(join(tmp,format,n));
  const raw=JSON.parse(await file('project.zine'));
  assert.equal(Object.hasOwn(raw.doc.sides[0].pages[0].blocks[0],'knock'),false);
  assert.equal(raw.doc.sides[0].pages[0].blocks[0].align,'left');
  if(format==='A3')assert.equal(raw.doc.sides[0].pages[0].blocks[0].size,'XL');
  assert.equal(raw.format,'list-zine');
  const pages=normalize(raw.doc).sides[0].pages;
  assert.equal(pages.length,8);
  const credit=pages.at(-1).blocks.at(-1);
  assert.equal(raw.doc.agentsCreditId,credit.id);
  assert.equal(credit.type,'text');
  assert.equal(credit.text,'made in 10minutezine.com');
  assert.equal(pages.flatMap(p=>p.blocks).filter(b=>b.text===credit.text).length,1);
  for(const [name,n] of [['print.pdf',1],['read.pdf',8]]){
   const pdf=await PDF.PDFDocument.load(await file(name));
   assert.equal(pdf.getPageCount(),n);
   const last=pdf.getPages().at(-1);
   verifyCredit(pdf);
   const annots=last.node.Annots();
   assert.equal(annots.size(),1);
   assert.match(annots.lookup(0).toString(),/https:\/\/10minutezine\.com\//);
   const [x,y,r,t]=annots.lookup(0).lookup(PDF.PDFName.of('Rect')).asArray().map(v=>v.asNumber());
   assert(x>=(n===1?.5:0)*last.getWidth() && r<=(n===1?.75:1)*last.getWidth());
   assert(y>0&&t<last.getHeight()/4);
  }
  // A model round trip only. Editor UI testing is a separate release check.
  const changed=normalize(structuredClone(raw.doc));
  changed.sides[0].pages[7].blocks.find(b=>b.id===credit.id).text='Edited credit';
  const reopened=normalize(JSON.parse(JSON.stringify(changed)));
  const block=reopened.sides[0].pages[7].blocks.find(b=>b.id===credit.id);
  assert.equal(block.text,'Edited credit');
  block.text=credit.text;
  const again=await buildPDF(reopened,{mode:'home',sides:[true,false],creditId:block.id});
  verifyCredit(await PDF.PDFDocument.load(again));
  console.log(format,'OK');
 }
 // Confirm the actual line, face and physical size, including after imposition.
 for(const [name,title] of [['city','ГОРОД'],['road','Дорога']]){
  const job=JSON.parse(await readFile(new URL('../examples/'+name+'.json',import.meta.url)));
  const dir=join(tmp,name);
  await create(job,dir,{project:true,read:true});
  const doc=normalize(JSON.parse(await readFile(join(dir,'project.zine'))).doc);
  const b=doc.sides[0].pages[0].blocks[0];
  assert.equal(b.text,title);
  assert.equal(b.knock,undefined);
  assert.equal(b.size,'XL');
  const {items,info}=pageDL(doc,0,0,{print:true});
  const {box,overflow}=info[b.id];
  assert(!overflow);
  const lines=items.filter(it=>it.t==='text'&&it.y>=box.y&&it.y<=box.y+box.h);
  assert.equal(lines.length,1);
  const [line]=lines;
  assert.equal(line.s,title);
  assert.equal(line.key,'unbounded:b');
  assert(Math.abs(line.size/PT-32)<0.01);
  const width=W(line.key,title,line.size);
  assert(line.x>=box.x-0.01 && line.x+width<=box.x+box.w+0.01);
  const caps=W(line.key,title.toUpperCase(),line.size);
  if(name==='road')assert(caps>box.w);
  for(const file of ['read.pdf','print.pdf']){
   const pdf=await PDF.PDFDocument.load(await readFile(join(dir,file)));
   verifyCredit(pdf);
   const hits=textRuns(pdf.getPage(0)).filter(r=>r.text===title);
   assert.equal(hits.length,1);
   assert.match(hits[0].face,/Unbounded.*Bold/i);
   assert(Math.abs(hits[0].size*Math.abs(hits[0].scale)-32)<0.01);
  }
  console.log(title,'one line, 32 pt, width',width.toFixed(2),'of',box.w.toFixed(2),'mm, uppercase',caps.toFixed(2));
 }
 const sample=JSON.parse(await readFile(new URL('../examples/night.json',import.meta.url)));
 for(const [name,options,expected] of [
  ['default',{},['print.pdf']],
  ['reader',{read:true},['print.pdf','read.pdf']],
  ['edit',{project:true},['print.pdf','project.zine']]
 ]){
  const dir=join(tmp,name);
  await create(sample,dir,options);
  assert.deepEqual((await readdir(dir)).sort(),expected);
 }
 // Only the explicit first-page choice may paint a panel.
 for(const reverse of [false,true]){
  const job=structuredClone(sample);
  job.pages[0].heading='Dusk';
  job.accent='#767676'; // 4.54:1 against white. The next lighter gray fails.
  if(reverse)job.pages[0].knock='fill';
  const dir=join(tmp,reverse?'knockout':'plain');
  await create(job,dir,{project:true,read:true});
  const raw=JSON.parse(await readFile(join(dir,'project.zine')));
  const doc=normalize(raw.doc);
  const title=doc.sides[0].pages[0].blocks[0];
  assert.equal(title.knock,reverse?'fill':undefined);
  assert.equal(title.size,'XL');
  const {items,info}=pageDL(doc,0,0,{print:true});
  const box=info[title.id].box;
  const panel=items.filter(it=>it.t==='rect'&&it.fill===job.accent&&Math.abs(it.w-box.w)<0.01&&Math.abs(it.h-box.h)<0.01);
  assert.equal(panel.length,Number(reverse));
  assert.equal(items.find(it=>it.s==='Dusk').fill,reverse?'#ffffff':job.accent);
  for(const name of ['print.pdf','read.pdf']){
   const pdf=await PDF.PDFDocument.load(await readFile(join(dir,name)));
   verifyCredit(pdf);
   const runs=textRuns(pdf.getPage(0)).filter(it=>it.text==='Dusk');
   assert.equal(runs.length,1);
   assert.deepEqual(runs[0].color.map(x=>Math.round(x*255)),Array(3).fill(reverse?255:118));
  }
  console.log(reverse?'Explicit knockout OK':'Plain cover OK');
 }
 // Compare actual fill operators on both the reader cover and imposed sheet.
 const fills={};
 for(const style of [null,'three','squares','line','dash']){
  const job=structuredClone(sample);
  if(style)job.pages[0].divider=style;
  const dir=join(tmp,'rule-'+style);
  await create(job,dir,{project:true,read:true});
  const raw=JSON.parse(await readFile(join(dir,'project.zine')));
  const blocks=normalize(raw.doc).sides[0].pages[0].blocks;
  assert.deepEqual(blocks.filter(b=>b.type==='divider').map(b=>b.style),style?[style]:[]);
  for(const file of ['read.pdf','print.pdf']){
   const pdf=await PDF.PDFDocument.load(await readFile(join(dir,file)));
   const ops=new TextDecoder().decode(PDF.decodePDFRawStream(pdf.getPage(0).node.Contents().lookup(0)).decode());
   const count=ops.split('\n').filter(op=>op==='f').length;
   if(!style)fills[file]=count;
   if(style==='three')assert.equal(count-fills[file],3);
   if(style==='squares')assert(count-fills[file]>3);
  }
 }
 console.log('Cover divider defaults and explicit styles OK');
 const existing=join(tmp,'default','print.pdf');
 const before=await readFile(existing);
 await assert.rejects(run('default'),{code:'EEXIST'});
 assert.deepEqual(await readFile(existing),before);

 const cases=[
  [{accent:'#777777'},/contrast/],
  [{accent:'#777777',pages:[{...input.pages[0],knock:'fill'},...input.pages.slice(1)]},/contrast/],
  [{format:'A5'},/A4/],[{accent:'#ffffff'},/contrast/],[{accent:'red'},/RRGGBB/],
  [{pages:input.pages.slice(1)},/8 pages/],[{pages:[...input.pages,{}]},/8 pages/],
  [{image:'x'},/Expected fields/]
 ];
 for(const [i,patch,pattern] of [
  [0,{divider:'none'},/divider/],[1,{divider:'three'},/Expected fields/],
  [0,{knock:true},/knock/],[0,{knock:null},/knock/],[0,{knock:'fit'},/knock/],
  [1,{knock:'fill'},/Expected fields/],[7,{knock:'fill'},/Expected fields/],
  [0,{heading:' '},/missing heading/],[0,{field:'hex'},/inside page/],
  [1,{text:'Long text '.repeat(400)},/Page 2.*overflows/],
  [7,{text:'Back '.repeat(800)},/Page 8.*overflows/],
  [1,{text:'made **in** 10minutezine.com'},/credit/],
  [7,{text:'made in 10minutezine.com'},/credit/],
  [1,{text:'🪐'},/missing glyph/],[1,{field:false},/field must/],
  [2,{table:null},/table must/],[2,{table:[['x'],['y']]},/rows/],
  [2,{field:'square'},/inside page/],
  [2,{table:Array(8).fill(['W'.repeat(90),'x'])},/table overflows/],
  [7,{table:[]},/inside page/]
 ]){
  const pages=structuredClone(input.pages);
  Object.assign(pages[i],patch);
  cases.push([{pages},pattern]);
 }
 for(const [patch,pattern] of cases){
  const dir=join(tmp,'invalid');
  await assert.rejects(create({...input,...patch},dir),pattern);
  await assert.rejects(readdir(dir),{code:'ENOENT'});
 }
 console.log(cases.length,'invalid inputs rejected, output selection and overwrite checks passed');
}finally{await rm(tmp,{recursive:true,force:true})}
