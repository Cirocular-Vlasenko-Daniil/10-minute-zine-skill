// Appended to the pinned main module inside the temporary browser only.
import {setLang as chooseLanguage} from './i18n.js?v=407f23c4';
import {ensureLoaded as waitImages} from './images.js?v=407f23c4';
import {fontBytes as agentFont} from './fonts.js?v=407f23c4';
// Called by the local editor before it moves any blocks, including gridAll.
function agentsGridFits(pi,cols,rows){
 const d=S.doc,si=S.side,pair=M.spreadGridOf(d,si,pi);
 const page=M.getPage(d,si,pair?pair[0]:pi);
 const previous=page.grid;
 try{
  page.grid=[cols,rows];
  return page.blocks.length<=M.pageSf(d,si,pair?pair[0]:pi).maxBlocks*(pair?2:1);
 }finally{
  if(previous===undefined)delete page.grid;
  else page.grid=previous;
 }
}
window.agents=(()=>{
 const skippedGrids=[];
 const outputs=new Map();
 const credit='made in 10minutezine.com';
 const check=(ok,msg)=>{if(!ok)throw Error(msg)};
 const wait=async predicate=>{
  for(let n=0;n<500;n++){
   if(predicate())return;
   await new Promise(resolve=>setTimeout(resolve,20));
  }
  throw Error('Editor timeout '+$('#toast').textContent);
 };
 async function capture(action){
  let result;
  const original=HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click=function(){
   check(this.href.startsWith('blob:'),'Unexpected download');
   result=fetch(this.href).then(response=>response.blob());
  };
  try{action();await wait(()=>result);return await result}
  finally{HTMLAnchorElement.prototype.click=original}
 }
 function printSettings({stock,gutter,paperPrint}){
  check(stock===undefined||(Number.isInteger(stock)&&Object.hasOwn(M.STOCKS,stock)),
   'Invalid stock. Choose 80, 100, 120 or 150 gsm');
  check(gutter==null||(Number.isFinite(gutter)&&gutter>=0&&gutter<=20&&Number.isInteger(gutter*2)),
   'Invalid gutter. Use null or 0 to 20 mm in 0.5 mm steps');
  check(paperPrint===undefined||typeof paperPrint==='boolean','paperPrint must be boolean');
 }
 // The editor migrates legacy rows and drops unrecognized blocks during import.
 // Reject lossy inputs before handing the file to that handler.
 function checkImport(doc,embedded){
  printSettings(doc);
  check(Array.isArray(doc.sides)&&doc.sides.length>=1&&doc.sides.length<=2,'Expected one or two sides');
  for(const [si,side] of doc.sides.entries()){
   const prefix='Side '+(si+1)+' ';
   const pages=side.pages??[];
   check(Array.isArray(pages),prefix+'invalid pages');
   if(side.type==='booklet'){
    check(pages.length>=8&&pages.length<=64&&pages.length%4===0,prefix+'invalid booklet page count');
   }else check(pages.length<=8,prefix+'unexpected page 9. A sheet allows at most eight pages');
   for(const [pi,p] of [...pages,side.poster??{}].entries()){
    const label=prefix+(pi===pages.length?'poster':'page '+(pi+1));
    check(Array.isArray(p.blocks??[]),label+' invalid blocks');
    for(const [index,b] of (p.blocks??[]).entries()){
     const legacy=['vheading','vtext'].includes(b.type)||
      (b.type==='spacer'&&b.x===undefined&&!b.text&&!b.asset);
     check(legacy||Object.hasOwn(M.BLOCKS,b.type),label+' block '+(index+1)+' unknown block type '+b.type);
    }
   }
  }
  for(const key of usedAssets(doc))check(Object.hasOwn(embedded,key),'Missing asset '+key);
 }
 async function openProject(project){
  check(project.format==='list-zine'&&project.v===1&&project.doc,'Expected list-zine v1');
  checkImport(project.doc,project.assets||{});
  for(const asset of Object.values(project.assets||{}))check(/^data:image\/(png|jpeg|webp);base64,/.test(asset.src),'Embedded image required');
  const prev=S.doc, transfer=new DataTransfer();
  transfer.items.add(new File([JSON.stringify(project)],'input.zine',{type:'application/json'}));
  const el=$('#fileZine');
  el.files=transfer.files;
  el.dispatchEvent(new Event('change',{bubbles:true}));
  await wait(()=>S.doc!==prev);
  await waitImages(usedAssets(S.doc));
 }
 function knockoutDefaults(type,props={}){
  if(props.headingGroup && !Object.hasOwn(props,'valign'))return {...props,valign:'middle'};
  if(['heading','text','quote'].includes(type)&&['fill','fit'].includes(props?.knock)&&
     !Object.hasOwn(props,'valign'))return {...props,valign:'middle'};
  return props;
 }
 async function createDoc(spec){
  printSettings(spec);
  if(spec.lang){check(['en','ru'].includes(spec.lang),'Unknown language');chooseLanguage(spec.lang)}
  if(spec.sample||spec.edition){
   if(spec.sample)await loadSample();
   else check(spec.edition==='guide'&&store.galleryCopy?.id==='guide','Only the local guide edition is bundled');
   // These two known samples have one empty row above their back-cover content.
   const page=S.doc.sides[0].pages[7];
   check(page.blocks.length===2&&page.blocks[0].y===1&&page.blocks[1].y===3,'Sample layout changed');
   for(const b of page.blocks)b.y--;
   S.doc.colors.ink='#152131';
   renderAll();commit();return;
  }
  if(spec.project){
   check(!spec.pages&&!spec.poster&&!spec.back,'Use actions to modify an imported project');
   await openProject(spec.project);return;
  }
  for(const prop of [spec.colors?.ink,spec.colors?.accent,spec.colors?.meta,spec.paper]){
   if(prop!==undefined)check(/^#[0-9a-f]{6}$/i.test(prop),'Expected #RRGGBB');
  }
  const {booklet,count=8,shape='classic',format='A4',pages,back}=spec;
  check(Object.hasOwn(M.FORMATS,format),'Unknown paper');
  check(['classic','square'].includes(shape),'Unknown shape');
  if(Object.hasOwn(spec,'booklet')){
   check(Object.hasOwn(M.BOOKLET_SIZES,booklet),'Unknown booklet size');
   const sheet=M.BOOKLET_SIZES[booklet].paper;
   check(shape!=='square'&&(!Object.hasOwn(spec,'format')||format===sheet),
    'Booklet '+booklet+' requires '+sheet+' paper and cannot use a square fold. Received shape '+shape+
    ' and paper '+(spec.format??'unspecified')+'. Resolve the conflicting choices before export.');
  }else check(count===8,'A count other than 8 requires a booklet');
  if(booklet)check(Number.isInteger(count)&&count>=8&&count<=64&&count%4===0&&!back,'Invalid booklet size, count or reverse');
  const doc=booklet?M.blankBooklet(booklet,count):M.blankDoc();
  if(!booklet){doc.format=format;doc.shape=shape}
  doc.title=spec.title||'Zine';
  Object.assign(doc.colors,{accent:'#165D59'},spec.colors);
  Object.assign(doc.fonts,spec.fonts);
  for(const key of ['paper','paperPrint','stock','gutter'])if(key in spec)doc[key]=spec[key];
  if(spec.hf){
   for(const k of ['header','footer'])Object.assign(doc.hf[k],spec.hf[k]);
   for(const k of ['skipCovers','mirror','rule'])if(k in spec.hf)doc.hf[k]=spec.hf[k];
  }
  for(const font of Object.values(doc.fonts))check(hasFont(font),'Unknown font '+font);
  function fill(page,data){
   check(Object.keys(data).every(k=>['type','blocks','grid','bg','orient'].includes(k)),'Unknown page field. Put text in blocks');
   if('orient' in data)check(['portrait','landscape'].includes(data.orient),'Invalid poster orientation');
   Object.assign(page,data);
   page.blocks=(data.blocks||[]).map(({type,...props})=>{
    check(Object.hasOwn(M.BLOCKS,type),'Unknown block '+type);
    const block=M.mkBlock(type,{},knockoutDefaults(type,props));
    blockSettings(block,'New block ');
    return block;
   });
  }
  function fillPages(si,list){
   check(Array.isArray(list)&&list.length===M.pageCount(doc,si),'Wrong page count');
   list.forEach((data,i)=>fill(doc.sides[si].pages[i],data));
  }
  if(spec.poster){
   check(!booklet&&!pages,'Use poster instead of pages');
   doc.sides[0].type='poster';fill(doc.sides[0].poster,spec.poster);
  }else fillPages(0,pages);
  if(back){
   check(['poster','zine'].includes(back.type),'Unknown reverse');
   doc.sides[1].type=back.type;
   if(back.type==='poster')fill(doc.sides[1].poster,back);
   else fillPages(1,back.pages);
  }
  for(const [i,side] of doc.sides.entries()){
   const cfg=i?back:spec;
   for(const key of ['joinCovers','spreadBg','spreadGrid'])if(cfg?.[key]!=null)side[key]=cfg[key];
   for(const key of ['spreadBg','spreadGrid'])for(const left of Object.keys(cfg?.[key]||{})){
    const pair=M.pairOf(doc,i,Number(left));
    check(pair&&String(pair[0])===left,'Invalid '+key+' left page index '+left);
    if(key==='spreadGrid'&&side[key][left])check(!side.pages[pair[1]].blocks.length,
     'Place shared blocks on the left page or use the join action');
   }
  }
  await loadDoc(M.normalize(doc));commit();
 }
 function pageAt(action){
  const si=action.side??0,pi=(action.page??1)-1;
  check([0,1].includes(si)&&Number.isInteger(pi)&&pi>=0&&pi<M.pageCount(S.doc,si),'Invalid page');
  return {si,pi,page:M.getPage(S.doc,si,pi)};
 }
 function edit(action){
  if(action.op==='undo')return undo();
  if(action.op==='redo')return redo();
  const {si,pi,page}=pageAt(action);
  const b=page.blocks[action.index??0];
  const focus=()=>{
   S.side=si;S.page=pi;S.sel=action.index==null?null:b?.id;
   S.view=action.view||'pages';renderAll();
  };
  switch(action.op){
   case 'view':focus();if(action.zoom)setZoom(action.zoom,action.tx||0,action.ty||0);return;
   case 'inline':{
    focus();
    check(b&&copyKeys(b).includes(action.key),'Choose a valid copy field');
    editOnPage(sel(),action.key);
    const field=$('.inline-copy');
    check(field,'No on-page editor');
    field.innerText=action.value;
    field.dispatchEvent(new Event('input',{bubbles:true}));
    closeInline();
    check((b.type==='table'?action.key.split(':').reduce((v,k)=>v[k],b.cells):b[action.key])===action.value,'Inline edit did not round trip');
    break;
   }
   case 'replace':{
    check(['image','imagecap'].includes(b?.type)&&assets[action.asset],'Choose an image and a local alias');
    Object.assign(b,{asset:action.asset,zoom:1,px:.5,py:.5});break;
   }
   case 'control':{
    focus();
    const target=insp.querySelector(action.selector);
    check(target&&!target.disabled,'Unavailable inspector control '+action.selector);
    if(target.matches('button')){
     check(!target.dataset.act?.startsWith('pick'),'Use a file alias for uploads');
     target.click();
     if(b&&target.dataset.setKnock)Object.assign(b,knockoutDefaults(b.type,{knock:b.knock}));
    }else{
     check(target.matches('input:not([type=file]),textarea,select'),'Expected form field');
     if(target.type==='checkbox')target.checked=!!action.value;
     else target.value=String(action.value);
     target.dispatchEvent(new Event('input',{bubbles:true}));
     target.dispatchEvent(new Event('change',{bubbles:true}));
    }
    break;
   }
   case 'native':{
    check(['dup','del','fitImg','fitQr','fitBg','rotImg','rotBg','rmImg','rmBg','rmQr','clearPage','gridAll','randPalette'].includes(action.name),'Unsupported native action');
    const count=page.blocks.length;
    focus();act(action.name);
    if(action.name==='gridAll'){
     const target=M.pageSf(S.doc,si,pi);
     for(let k=0;k<M.pageCount(S.doc,si);k++){
      const actual=M.pageSf(S.doc,si,k);
      if(actual.cols!==target.cols||actual.rows!==target.rows)
       skippedGrids.push({side:si,page:k+1,kept:[actual.cols,actual.rows]});
     }
    }
    if(action.name==='dup')check(page.blocks.length===count+1,
     'Side '+(si+1)+' page '+(pi+1)+' duplicate failed. Select a block and check the block limit and free space');
    break;
   }
   case 'grid':focus();check(applyGrid(pi,...action.grid),'Cannot remap grid');break;
   case 'length':check(S.doc.booklet&&action.count>=8&&action.count<=64&&action.count%4===0,'Invalid booklet size');M.setBookletPages(S.doc,action.count);fixPos();break;
   case 'move':{
    check(b,'No block to move');
    const dest=pageAt(action.to);
    page.blocks.splice(action.index??0,1);
    Object.assign(b,{x:action.to.x,y:action.to.y});dest.page.blocks.push(b);break;
   }
   case 'flow':{
    const result=flowMarkdown(S.doc,si,pi,action.markdown);
    check(!result.leftBlocks,'Markdown overflow');break;
   }
   case 'set':check(b,'No such block');Object.assign(b,knockoutDefaults(b.type,action.props));break;
   case 'add':check(Object.hasOwn(M.BLOCKS,action.type),'Unknown type');page.blocks.push(M.mkBlock(action.type,{},knockoutDefaults(action.type,action.props)));break;
   case 'remove':check(b,'No such block');page.blocks.splice(action.index??0,1);break;
   case 'page':Object.assign(page,action.props);break;
   case 'document':Object.assign(S.doc,action.props);break;
   case 'join':check(M.joinSpreadGrid(S.doc,si,M.pairOf(S.doc,si,pi)),'Cannot join grids');break;
   case 'split':check(!M.splitSpreadGrid(S.doc,si,M.pairOf(S.doc,si,pi)).length,'Split would discard blocks');break;
   case 'shape':check(['classic','square'].includes(action.shape),'Invalid shape');M.setShape(S.doc,action.shape);break;
   case 'palette':{const {ink,accent,meta,paper}=randomPalette();Object.assign(S.doc.colors,{ink,accent,meta});S.doc.paper=paper;break}
   default:throw Error('Unknown action '+action.op);
  }
  for(const block of page.blocks)blockSettings(block,'Page '+(pi+1)+' ');
  commit();renderAll();
 }
 function reserve(){
  const d=S.doc,pi=M.lastPage(d,0),page=M.getPage(d,0,pi),sf=M.pageSf(d,0,pi);
  const existing=page.blocks.find(b=>b.type==='text'&&b.text===credit);
  if(existing){
   check(existing.x===0&&existing.y===sf.rows-1&&existing.w===sf.cols&&existing.h===1,'Move the credit to its own last row');
   return existing.id;
  }
  const line=M.mkBlock('text',{x:0,y:sf.rows-1,w:sf.cols,h:1},
    {text:credit,color:'ink',align:'center',valign:'middle',size:'body'});
  check(M.canRect(page,sf,line),'Back cover needs a free last row');
  page.blocks.push(line);
  return line.id;
 }
 function imageSettings(image,label,frame){
  const {rot=0,zoom=1,px=.5,py=.5,grain=.4}=image;
  check([0,90,180,270].includes(rot),label+'rot must be 0, 90, 180 or 270');
  for(const [key,v] of Object.entries({px,py}))
   check(Number.isFinite(v)&&v>=0&&v<=1,label+key+' must be in 0..1');
  check(Number.isFinite(grain)&&grain>=.15&&grain<=1.2&&Math.abs(grain*20-Math.round(grain*20))<1e-8,
   label+'grain must be 0.15..1.20 mm in 0.05 steps');
  // Match zoomUI. Fit is stored to four places and can be below the slider
  // minimum for a very wide or tall source.
  const fit=frame&&image.asset&&assets[image.asset]?containZoom(image.asset,rot,frame.w,frame.h):null;
  const min=fit===null ? .05 : Math.max(.05,Math.floor(Math.min(1,fit)*50)/100);
  check(Number.isFinite(zoom)&&zoom>0&&zoom<=3&&(zoom>=min||(fit!==null&&zoom===+fit.toFixed(4))),
   label+'zoom must be '+min+'..3 or the fitted size');
 }
 function blockSettings(block,label){
  const def=M.BLOCKS[block.type];
  check(Object.hasOwn(M.BLOCKS,block.type),label+'unknown block');
  check(Number.isInteger(block.w)&&block.w>=def.minW,label+block.type+' width must be at least '+def.minW);
  check(Number.isInteger(block.h)&&block.h>=def.minH&&block.h<=def.maxH,
   label+block.type+' height must be '+def.minH+'..'+def.maxH);
  if(['heading','text','quote'].includes(block.type)&&block.orientation!=null){
   check(block.orientation==='horizontal'||(block.type!=='quote'&&['vertical','clockwise'].includes(block.orientation)),
    label+'unsupported text orientation');
  }
  if(['image','imagecap'].includes(block.type))imageSettings(block,label);
 }
 function validate(id){
  const d=S.doc,ids=new Set(),fonts=new Map(),stats=[],types=new Set();
  const groups=new Map(),dpi=[];let visible=0;
  for(const si of [0,1])for(let pi=0;pi<M.pageCount(d,si);pi++){
   const p=M.getPage(d,si,pi),sf=M.pageSf(d,si,pi),label='Side '+(si+1)+' page '+(pi+1)+' ';
   const pair=M.spreadGridOf(d,si,pi);
   check(M.GRIDS[sf.kind].some(([x,y])=>x===sf.cols&&y===sf.rows),label+'unknown grid');
   if(pair)sf.cols*=2;
   check(p.blocks.length<=sf.maxBlocks*(pair?2:1),label+'block limit');
   if(p.orient)check(['landscape','portrait'].includes(p.orient),label+'unknown orientation');
   for(const b of p.blocks){
    blockSettings(b,label);
    check(!ids.has(b.id),label+'duplicate ID');ids.add(b.id);types.add(b.type);
    check([b.x,b.y,b.w,b.h].every(Number.isInteger)&&b.w>0&&b.h>0&&M.canRect(p,sf,b,b.id),label+'overlap or invalid bounds');
    if(['image','imagecap'].includes(b.type)){
     if(b.asset!=null)check(typeof b.asset==='string'&&Object.hasOwn(assets,b.asset),label+'missing image '+b.asset);
     check(['gray','color','dither'].includes(b.filter)&&b.zoom>0&&b.grain>0,label+'invalid image settings');
    }
    if(b.type==='table')check(b.cells.length&&b.cells.every(row=>row.length===b.weights.length),label+'invalid table');
   }
   const bg=M.spreadBgOf(d,si,pi)||p.bg;
   if(bg)check(bg.asset&&Object.hasOwn(assets,bg.asset),label+'missing background image');
   if(bg)imageSettings(bg,label+'background ',{w:sf.w*(M.spreadBgOf(d,si,pi)?2:1),h:sf.h});
   const {items,info}=pageDL(d,si,pi,{print:true});
   for(const b of p.blocks)if(info[b.id]?.img)imageSettings(b,label,info[b.id].img);
   for(const it of Object.values(info))check(!it.overflow,label+'overflow');
   const flat=items=>items.flatMap(it=>it.items?flat(it.items):[it]);
   for(const item of flat(items))if(item.t==='image')dpi.push(Math.round(effectiveDpi(item)));
   const runs=flat(items).filter(it=>it.t==='text');
   if(info[id]&&si===0&&pi===M.lastPage(d,0)){
    const line=runs.find(it=>it.s===credit);
    check(line,label+'credit must fit on one line');
    const box=info[id].box;
    check(line.y-line.size>=box.y-.01&&line.y+line.size*.3<=box.y+box.h+.01,label+'credit exceeds reserved row');
    const luminance=hex=>{
     const rgb=hex.slice(1).match(/../g).map(n=>parseInt(n,16)/255).map(n=>n<=.04045?n/12.92:((n+.055)/1.055)**2.4);
     return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]+.05;
    };
    for(const background of new Set([d.paper,d.paperPrint===false?'#ffffff':d.paper])){
     const ratio=luminance(line.fill)/luminance(background);
     check(Math.max(ratio,1/ratio)>=4.5,label+'low credit contrast against '+background+
      '. Choose darker ink or enable paperPrint for a dark PDF background');
    }
   }
   visible+=runs.map(it=>it.s).join('').toLowerCase().replace(/\s/g,'').split('madein10minutezine.com').length-1;
   for(const it of runs){
    if(!fonts.has(it.key))fonts.set(it.key,window.fontkit.create(new Uint8Array(agentFont(it.key))));
    for(const ch of it.s)check(fonts.get(it.key).hasGlyphForCodePoint(ch.codePointAt(0)),label+'missing glyph '+ch);
   }
   for(const b of p.blocks){
    const group=b.headingGroup;
    if(group==null)continue;
    check(typeof group==='string'&&group.trim()&&b.type==='heading'&&b.valign==='middle'&&!pair,
      label+'expected middle headings on independent grids');
    const row=runs.filter(it=>it.headingId===b.id),box=info[b.id].box;
    const compact=s=>s.replace(/\s/g,'');
    check(row.length&&compact(row.map(it=>it.s).join(''))===compact(b.text)&&compact(b.text),
      label+'missing or incomplete heading');
    const baseline=row[0].y;
    let clearance=Infinity;
    for(const it of row){
     check(Math.abs(it.y-baseline)<.01,label+'wrapped heading');
     const font=fonts.get(it.key),scale=it.size/font.unitsPerEm;
     const {glyphs,positions}=font.layout(it.s);
     for(const [i,glyph] of glyphs.entries()){
      const {minY,maxY}=glyph.bbox,dy=positions[i].yOffset;
      if(maxY>minY)clearance=Math.min(clearance,baseline-box.y-(maxY+dy)*scale,
        box.y+box.h-baseline+(minY+dy)*scale);
     }
    }
    check(Number.isFinite(clearance)&&clearance>.1,label+'heading ink outside safe row');
    if(!groups.has(group))groups.set(group,[]);
    const peers=groups.get(group);
    check(!peers.length||Math.abs(peers[0].baseline-baseline)<.05,label+'heading baseline mismatch');
    peers.push({side:si,page:pi+1,text:b.text,baseline,clearance});
   }
   stats.push(p.blocks.length);
  }
  check(visible===1,'Missing or duplicate credit');
  for(const [name,rows] of groups)check(rows.length>=2,'Unpaired heading '+name);
  return {headingGroups:Object.fromEntries(groups),fontKeys:[...fonts.keys()],dpi,blocks:stats,types:[...types]};
 }
 // Build real square crops. The editor's grid cells alone are rectangular.
 async function squareCover(spec){
  const tiles=spec.squareCover,n=tiles?.length;
  check(Array.isArray(tiles)&&[4,8,9,16].includes(n),'squareCover needs 4, 8, 9 or 16 photos');
  check(Array.isArray(spec.pages)&&spec.pages.length===8&&!spec.booklet&&
   (spec.shape??'classic')==='classic'&&spec.pages[0]&&Object.keys(spec.pages[0]).length===0,
   'Use an empty first page on a classic sheet for squareCover');
  check(typeof spec.title==='string'&&spec.title.trim(),'Set a short squareCover title');
  const below=spec.squareTitlePosition!=='above';
  const [cols,rows,across,w,h,first]={
   4:[4,6,2,2,2,1],8:[4,10,4,1,2,3],9:[3,10,3,1,2,3],16:[3,6,4,3,5,1]
  }[n];
  const start=below&&n===16?0:first;
  const end=start+(n===16?1:n/across)*h;
  const title={type:'heading',size:'S',align:'center',valign:below?'top':'middle',text:spec.title,
   x:0,y:below?end:(first===1?0:1),w:cols,h:below?rows-end:(first===1?1:2)};
  const blocks=[title],dim=n===16?4:1,gap=16;
  const crops=tiles.map(t=>{
   check(t&&Object.keys(t).every(k=>['asset','px','py','zoom'].includes(k))&&
    Object.hasOwn(assets,t.asset),'Expected a local squareCover asset');
   const {asset,px=.5,py=.5,zoom=1}=t;
   check([px,py].every(v=>Number.isFinite(v)&&v>=0&&v<=1)&&Number.isFinite(zoom)&&zoom>=1&&zoom<=3,
    'Invalid squareCover crop');
   const a=assets[asset],side=Math.min(a.w,a.h)/zoom;
   return {a,side,x:(a.w-side)*px,y:(a.h-side)*py};
  });
  const tile=Math.floor(Math.min(n===16?720:1500,...crops.map(c=>c.side)));
  check(tile>=16,'Square photo source too small');
  const span=tile*dim+gap*(dim-1);
  for(let i=0;i<n;i+=dim*dim){
   const canvas=document.createElement('canvas');
   canvas.width=canvas.height=span;
   const ctx=canvas.getContext('2d');
   for(let j=0;j<dim*dim;j++){
    const {a,x,y,side}=crops[i+j];
    const image=new Image();
    image.src=a.url;
    await image.decode();
    ctx.drawImage(image,x,y,side,side,(j%dim)*(tile+gap),Math.floor(j/dim)*(tile+gap),tile,tile);
   }
   const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
   check(blob,'Cannot render square photo');
   blocks.push({type:'image',asset:await importImage(blob),filter:'color',
    x:(i%across)*w,y:start+Math.floor(i/across)*h,w,h,py:below?1:.5});
  }
  spec.pages[0]={grid:[cols,rows],blocks};
  return {tiles:n,across,imageBlocks:blocks.length-1,tilePx:tile,spanPx:span};
 }
 async function run([spec,uploads,opt]){
  outputs.clear();skippedGrids.length=0;
  const aliases=new Map();
  const embedded=Object.values(spec.project?.assets||{});
  check(embedded.every(a=>typeof a.src==='string'),'Invalid asset');
  for(const [k,v] of Object.entries(uploads))check(k&&typeof v==='string','Invalid upload');
  for(const [name,base64] of Object.entries(uploads)){
   const data=Uint8Array.from(atob(base64),ch=>ch.charCodeAt(0));
   aliases.set(name,await importImage(new Blob([data])));
  }
  const sourceProject=spec.project;
  delete spec.project;
  spec=JSON.parse(JSON.stringify(spec,(key,v)=>['asset','qrimg'].includes(key)&&aliases.has(v)?aliases.get(v):v));
  if(sourceProject)spec.project=sourceProject;
  check([spec.project,spec.sample,spec.edition,spec.poster,spec.pages].filter(Boolean).length===1,'Choose one source');
  check(!spec.edition||spec.edition==='guide','Unknown edition');
  const keys='squareCover squareTitlePosition project sample edition title palette format shape count booklet stock gutter lang paper paperPrint colors hf fonts pages back poster actions guides marks sides joinCovers spreadBg spreadGrid'.split(' ');
  for(const k of Object.keys(spec))check(keys.includes(k),'Unknown job option '+k);
  if(Object.hasOwn(spec,'squareTitlePosition'))check(Object.hasOwn(spec,'squareCover')&&
   ['above','below'].includes(spec.squareTitlePosition),'Use above or below with squareCover');
  const squares=Object.hasOwn(spec,'squareCover')?await squareCover(spec):null;
  await createDoc(spec);
  if(squares){
   const {info}=pageDL(S.doc,0,0,{print:true});
   for(const b of S.doc.sides[0].pages[0].blocks.filter(b=>b.type==='image')){
    const {w,h}=info[b.id].img;
    b.zoom=containZoom(b.asset,0,w,h);
    squares.tileMM=Math.min(w,h)*squares.tilePx/squares.spanPx;
   }
   commit();
  }
  let chosen;
  if(Object.hasOwn(spec,'palette')){
   const p=spec.palette;
   check(p&&typeof p==='object'&&Object.keys(p).every(k=>['id','name','seed'].includes(k))&&
    Object.hasOwn(p,'id')!==Object.hasOwn(p,'name'),'Choose one palette id or name');
   check(!(spec.actions||[]).some(a=>a.op==='palette'||a.name==='randPalette'),'Conflicting palette actions');
   chosen=listPalettes(p.seed).find(c=>c.id===p.id||c.name===p.name);
   check(chosen,'Unknown palette');
   const {ink,accent,meta,paper}=chosen;
   Object.assign(S.doc.colors,{ink,accent,meta},spec.colors);
   S.doc.paper=spec.paper??paper;
   commit();
  }
  await waitImages(usedAssets(S.doc));
  for(const a of spec.actions||[])edit(a);
  printSettings(S.doc);
  const id=reserve();
  S.doc.agentsCreditId=id;
  check(S.doc.sides[0].type!=='none','Empty front');
  for(const side of S.doc.sides)check(['none','poster','booklet','zine'].includes(side.type),'Unknown side type');
  const needed=usedAssets(S.doc);
  for(const key of Object.values(S.doc.fonts))check(hasFont(key),'Unavailable font '+key);
  for(const key of needed)check(Object.hasOwn(assets,key),'Missing asset '+key);
  await waitImages(needed);
  for(const key of needed){
   const a=assets[key];
   await store.set('asset:'+key,{src:a.src,w:a.w,h:a.h});
  }
  await Promise.all(Object.values(S.doc.fonts).map(ensureFont));
  await document.fonts.ready;
  renderAll();commit();
  const result=validate(id);
  if(squares)result.squareCover=squares;
  if(chosen)result.basePalette=chosen;
  if(skippedGrids.length)result.skippedGrids=skippedGrids.slice();
  result.touch=touchMode();
  result.images=needed.map(k=>[assets[k].w,assets[k].h,assets[k].src.split(';')[0]]);
  const sides=spec.sides??[true,true];
  check(Array.isArray(sides)&&sides.length===2&&sides.every(v=>typeof v==='boolean')&&sides[0],'First side carries the required credit');
  const project=await capture(saveZine);
  if(opt.project)outputs.set('project.zine',project);
  async function pdf(name,options){
   const bytes=await buildPDF(S.doc,{sides,mode:'home',creditId:id,...options});
   const parsed=await PDFLib.PDFDocument.load(bytes);
   const links=parsed.getPages().flatMap(p=>p.node.Annots()?.asArray().map(a=>parsed.context.lookup(a))||[]);
   check(links.length===1&&links[0].lookup(PDFLib.PDFName.of('A')).lookup(PDFLib.PDFName.of('URI')).decodeText()==='https://10minutezine.com/',name+' credit link');
   result[name]=parsed.getPageCount();outputs.set(name,new Blob([bytes]));
  }
  await pdf('print.pdf',{guides:spec.guides!==false});
  if(opt.reverse){
   check(S.doc.sides[1].type!=='none','No reverse side');
   const reverse=await buildPDF(S.doc,{mode:'home',sides:[false,true],guides:spec.guides!==false});
   const parsed=await PDFLib.PDFDocument.load(reverse);
   check(parsed.getPageCount()===1,'Unexpected number of reverse sheets');
   outputs.set('reverse.pdf',new Blob([reverse]));
   result.reverse=parsed.getPages()[0].getSize();
  }
  if(opt.read)await pdf('read.pdf',{reader:true});
  if(opt.press)await pdf('press.pdf',{mode:'press',marks:spec.marks!==false});
  if(opt.png)outputs.set('pages.zip',await pagesZip(S.doc,needed,{width:opt.png,sides}));
  if(opt.proof){
   result.proof=await proof(project,id);
   await openProject(JSON.parse(await project.text()));
  }
  if(opt.proof)await new Promise(done=>setTimeout(done,750));
  if(opt.preview)await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
  return {...result,files:[...outputs.keys()]};
 }
 async function proof(project,id){
  const original=JSON.parse(await project.text());
  await new Promise(resolve=>setTimeout(resolve,700));
  const saved=await store.get('doc');
  check(saved&&M.findBlock(saved,id)?.block.text===credit,'Autosave failed');
  await openProject(original);
  const lookup=k=>M.findBlock(S.doc,k)?.block;
  const body=S.doc.sides[0].pages.flatMap(p=>p.blocks).find(b=>b.type==='text'&&b.id!==id);
  check(body,'Proof needs a body text block');
  function change(key,text){
   const found=M.findBlock(S.doc,key);
   S.page=S.doc.sides[0].pages.findIndex(p=>p.blocks.includes(found.block));
   S.side=0;S.sel=key;S.view='pages';renderAll();
   const field=insp.querySelector('textarea[data-prop="text"]');
   check(field,'Missing inspector text field');
   field.value=text;field.dispatchEvent(new Event('input',{bubbles:true}));commit();
   check(lookup(key).text===text,'Inspector change failed');
  }
  const bodyId=body.id,originalText=body.text;
  change(bodyId,'Proof copy');
  $('#undo').click();check(lookup(bodyId).text===originalText,'Undo failed');
  $('#redo').click();check(lookup(bodyId).text==='Proof copy','Redo failed');
  const copy=await capture(saveZine);
  await openProject(JSON.parse(await copy.text()));
  check(lookup(bodyId).text==='Proof copy'&&lookup(id).text===credit,'Body round trip failed');
  validate(id);
  outputs.set('editor.zine',copy);
  openExport();
  const pdf=await capture(()=>$('#modal [data-go]').click());
  outputs.set('editor.pdf',pdf);
  const normal=await PDFLib.PDFDocument.load(await pdf.arrayBuffer());
  const links=normal.getPages().flatMap(p=>p.node.Annots()?.asArray().map(a=>normal.context.lookup(a))||[]);
  const key=PDFLib.PDFName.of;
  check(links.length===1&&links[0].lookup(key('A')).lookup(key('URI')).decodeText()==='https://10minutezine.com/',
   'Editor lost the Skill credit link');
  change(id,'Edited credit');
  await openProject(JSON.parse(await (await capture(saveZine)).text()));
  check(lookup(id).text==='Edited credit','Changed credit lost');
  async function unlinked(){
   const bytes=await buildPDF(S.doc,{sides:[true,true],mode:'home'});
   const parsed=await PDFLib.PDFDocument.load(bytes);
   check(parsed.getPages().every(page=>!page.node.Annots()?.size()),'Unexpected link');
  }
  await unlinked();
  const unmarked=structuredClone(original);
  delete unmarked.doc.agentsCreditId;
  await openProject(unmarked);
  await unlinked();
  await openProject({format:'list-zine',v:1,doc:M.blankDoc(),assets:{}});
  const blank=JSON.parse(await (await capture(saveZine)).text());
  check(!JSON.stringify(blank.doc).includes(credit),'Ordinary project acquired credit');
  return {autosave:true,body:true,credit:true,undoRedo:true,unrelated:true,pages:normal.getPageCount(),
   annotations:normal.getPages().reduce((n,p)=>n+(p.node.Annots()?.size()||0),0)};
 }
 async function file(name){
  const data=new Uint8Array(await outputs.get(name).arrayBuffer());
  let s='';
  for(let i=0;i<data.length;i+=16384)s+=String.fromCharCode(...data.subarray(i,i+16384));
  return btoa(s);
 }
 return {palettes:listPalettes,ready:()=>!!S.doc,run,file,summary:()=>({
  title:S.doc.title,blocks:S.doc.sides.map((side,i)=>Array.from({length:M.pageCount(S.doc,i)},(_,p)=>M.getPage(S.doc,i,p).blocks.map(b=>b.id))),
  images:usedAssets(S.doc).filter(key=>assets[key]),edition:store.galleryCopy?.id||null
 })};
})();
