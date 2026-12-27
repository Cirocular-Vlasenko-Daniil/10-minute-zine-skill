import {pathToFileURL} from 'node:url';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {join} from 'node:path';
import {blankDoc,mkBlock,normalize,canRect,pageSf} from '../engine/model.js';
import {initFonts,ensureFont,fontBytes,W} from '../engine/fonts.js';
import {pageDL} from '../engine/layout.js';
import {buildPDF} from '../engine/pdf.js';
import fontkit from '../vendor/fontkit.cjs';

const signature='made in 10minutezine.com';
function check(ok,msg){if(!ok) throw Error(msg)}
const fields=(obj,keys)=>check(obj && typeof obj==='object' && !Array.isArray(obj) &&
 Object.keys(obj).every(k=>keys.includes(k)), 'Expected fields: '+keys.join(', '));

// Relative luminance for either direction of the accent and white pair.
function contrast(hex){
 const [r,g,b]=hex.slice(1).match(/../g).map(pair=>{
  const v=parseInt(pair,16)/255;
  return v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4;
 });
 return 1.05/(0.2126*r+0.7152*g+0.0722*b+0.05);
}

export async function create(input,out,{read=false,project=false}={}){
 check(Number(process.versions.node.split('.')[0])>=22,'Use Node.js 22 or newer');
 fields(input,['pages','format','accent']);
 const {pages,format='A4',accent='#006067'}=input;
 check(['A4','Letter','A3'].includes(format),'Use A4, Letter or A3');
 check(typeof accent==='string' && /^#[0-9a-f]{6}$/i.test(accent),'Use #RRGGBB');
 check(contrast(accent)>=4.5,'Choose a darker accent with contrast >= 4.5 on white');
 check(Array.isArray(pages)&&pages.length===8,'Expected exactly 8 pages, including covers');
 const doc=blankDoc();
 doc.format=format;
 doc.colors.accent=accent;
 doc.colors.ink='#172335';
 doc.hf.footer.left='';
 doc.hf.footer.right='{nn}';
 await initFonts();
 await Promise.all(Object.values(doc.fonts).map(ensureFont));
 let creditId;
 const glyphs=new Map();
 for(const [i,p] of pages.entries()){
  const label='Page '+(i+1)+': ';
  const keys=['heading','text','table','field'];
  if(i===0)keys.push('knock','divider');
  fields(p,keys);
  if(Object.hasOwn(p,'knock'))check(p.knock==='fill',label+"use knock 'fill' or omit it");
  if(Object.hasOwn(p,'divider'))check(['line','dash','three','squares'].includes(p.divider),
   label+'divider must be line, dash, three or squares');
  const {heading='',text='',table,field}=p;
  check(typeof heading==='string' && typeof text==='string' && heading.length<200 && text.length<5000,label+'invalid or excessive text');
  check(heading.trim()||i===7,label+'missing heading');
  check(!text.includes(signature)&&!heading.includes(signature),label+'credit is automatic');
  check(table===undefined||Array.isArray(table),label+'table must be an array');
  check(field===undefined||['square','hex'].includes(field),label+'field must be square or hex');
  check(!(table&&field)&&(!(table||field)||(i>0&&i<7)),label+'one table or field per inside page');
  const page=doc.sides[0].pages[i];
  const add=(type,y,h,props)=>{
   const b=mkBlock(type,{x:0,y,w:3,h},props);
   check(canRect(page,pageSf(doc,0,i),b),label+'invalid block placement');
   page.blocks.push(b); return b;
  };
  if(i===0){
   doc.title=heading.trim();
   add('heading',0,3,{text:heading,size:'XL',...(p.knock==='fill'?{knock:'fill'}:{}),color:'accent',valign:'middle',align:'left'});
   if(p.divider)add('divider',3,1,{style:p.divider,color:'accent'});
   if(text)add('text',4,2,{text,size:'large',align:'left'});
  }else{
   const start=heading?2:0;
   if(heading)add('heading',0,2,{text:heading,size:'M',color:'accent',valign:'middle'});
   const end=i===7?5:6;
   if(table||field){
    const top=text?3:2;
    if(text)add('text',2,1,{text});
    if(table){
     check(Array.isArray(table)&&table.length>=2&&table.length<=8&&table.every(row=>Array.isArray(row)&&row.length===2&&row.every(cell=>typeof cell==='string'&&cell.length<=100&&!cell.includes(signature))),label+'expected 2–8 rows of two short strings');
     add('table',top,6-top,{cells:table,weights:[1,3]});
    }else{
     add('field',top,6-top,{pattern:field,fieldrows:6,fieldcols:8,color:'accent'});
    }
   }else if(text)add('text',start,end-start,{text,size:'large'});
   if(i===7)creditId=add('text',5,1,{text:signature,color:'accent',align:'center',valign:'middle'}).id;
  }
  const layout=()=>pageDL(doc,0,i,{print:true});
  for(const b of page.blocks){
   const sizes=b.type==='heading'?['XL','L','M','S']:['large','body','small'];
   while(layout().info[b.id].overflow){
    const next=sizes.indexOf(b.size)+1;
    check(next>0&&next<sizes.length,label+b.type+' overflows. Shorten or redistribute content.');
    b.size=sizes[next];
   }
  }
  const {items,L}=layout();
  for(const it of items.filter(it=>it.t==='text')){
   check(it.x>=-0.01&&it.x+W(it.key,it.s,it.size)<=L.sf.w+0.01,label+'line too wide');
   if(!glyphs.has(it.key))glyphs.set(it.key,fontkit.create(new Uint8Array(fontBytes(it.key))));
   for(const ch of it.s)check(glyphs.get(it.key).hasGlyphForCodePoint(ch.codePointAt(0)),label+'missing glyph '+ch);
  }
 }
 doc.agentsCreditId=creditId;
 const source=JSON.stringify({format:'list-zine',v:1,doc,assets:{}});
 const reopened=normalize(JSON.parse(source).doc);
 // Check actual runs after markup, wrapping and editor normalization.
 for(const [i,page] of reopened.sides[0].pages.entries()){
  const {items,info}=pageDL(reopened,0,i,{print:true});
  const label='Page '+(i+1)+': ';
  check(page.blocks.every(b=>info[b.id]&&!info[b.id].overflow),label+'overflow after normalization');
  const runs=items.filter(it=>it.t==='text');
  const content=runs.map(it=>it.s).join('').toLowerCase().replace(/\s/g,'');
  const count=content.split(signature.replaceAll(' ','')).length-1;
  check(count===(i===7?1:0),label+'credit is automatic');
  if(i===7){
   const row=info[creditId].box;
   const line=runs.find(it=>it.s===signature);
   check(line && line.y-line.size>=row.y && line.y+line.size*0.3<=row.y+row.h &&
    line.x>=row.x && line.x+W(line.key,line.s,line.size)<=row.x+row.w &&
    runs.every(it=>it===line||it.y+it.size*0.3<row.y),label+'credit placement conflict');
  }
 }
 const opts={mode:'home',sides:[true,false],creditId};
 const print=await buildPDF(reopened,{...opts,guides:true});
 const files=[['print.pdf',print]];
 if(read)files.push(['read.pdf',await buildPDF(reopened,{...opts,reader:true})]);
 if(project)files.push(['project.zine',source]);
 await mkdir(out);
 for(const [name,data] of files){
  await writeFile(join(out,name),data,{flag:'wx'});
  console.log(join(out,name));
 }
}
if(import.meta.url===pathToFileURL(process.argv[1]||'').href)try{
 const [file,out,...flags]=process.argv.slice(2);
 check(file&&out&&!out.startsWith('--')&&flags.every(f=>['--read','--project'].includes(f)),
  'Usage: node scripts/create.mjs input.json NEW_OUTPUT_DIRECTORY [--read] [--project]');
 await create(JSON.parse(await readFile(file,'utf8')),out,{read:flags.includes('--read'),project:flags.includes('--project')});
}catch(e){console.error(e.message);if(process.env.DEBUG_ZINE)console.error(e.stack);process.exitCode=1}
