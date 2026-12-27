"""Read page 6 in both PDFs at physical scale and verify every editable cell."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from browser import Browser,ROOT,run

inspect=r"""(async()=>{
 const file=async name=>Uint8Array.from(atob(await agents.file(name)),c=>c.charCodeAt(0));
 const {pageDL}=await import('./js/layout.js?v=407f23c4');
 const {fontBytes}=await import('./js/fonts.js?v=407f23c4');
 const faces=['ibm-plex-sans:r','oswald:b'].map(id=>fontkit.create(new Uint8Array(fontBytes(id))));
 const {doc}=JSON.parse(new TextDecoder().decode(await file('project.zine')));
 const {info}=pageDL(doc,0,5,{print:true}),blocks=doc.sides[0].pages[5].blocks;
 const zones=blocks.flatMap(b=>{
   const {box,overflow,editAreas}=info[b.id];
   if(overflow)throw Error('overflow');
   if(b.type!=='table')return [{...box,expected:b.text,seen:''}];
   return editAreas.map(a=>{
    const [i,j]=a.key.split(':');
    return {...a,x:box.x+a.x,y:box.y+a.y,expected:b.cells[i][j],seen:''};
   });
 });
 const key=PDFLib.PDFName.of;
 const decode=s=>new TextDecoder().decode(PDFLib.decodePDFRawStream(s).decode());
 async function check(name,index,slot){
  const pdf=await PDFLib.PDFDocument.load(await file(name));
  const p=pdf.getPage(index),fonts=p.node.Resources().lookup(key('Font'));
  const boxes=zones.map(z=>({...z}));
  let panel=0,map,at,size,face,ratio,contrast=Infinity,edge=Infinity,gap=Infinity;
  for(const line of decode(p.node.Contents().lookup(0)).split('\n')){
   const a=line.split(' '),op=a.pop();
   if(op==='cm'&&Math.abs(+a[0])>2){
    panel++;
    if(panel===slot&&(+a[4]!==0||+a[5]!==0||Math.abs(+a[0]-72/25.4)>.0001||
        Math.abs(+a[3]-72/25.4)>.0001))throw Error('Wrong scale or slot');
   }
   if(panel!==slot)continue;
   if(op==='rg'){
    const lum=a.map(Number).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
    ratio=1.05/(.05+.2126*lum[0]+.7152*lum[1]+.0722*lum[2]);
   }
   if(op==='Tm')at=a.slice(-2).map(Number);
   if(op==='Tf'){
    const font=fonts.lookup(key(a[0].slice(1)));
    face=faces[+/oswald/i.test(font.lookup(key('BaseFont')).toString())];
    size=+a[1];
    map=new Map([...decode(font.lookup(key('ToUnicode'))).matchAll(/<([\da-f]{4})> <([\da-f]+)>/gi)]
     .map(([,g,s])=>[g.toUpperCase(),String.fromCharCode(...s.match(/.{4}/g).map(h=>parseInt(h,16)))]));
   }
   if(op!=='Tj')continue;
   const text=a[0].slice(1,-1).match(/.{4}/g).map(g=>map.get(g.toUpperCase())).join('');
   const [x,y]=[at[0],105-at[1]];
   const zone=boxes.find(z=>x>=z.x-.001&&x<z.x+z.w&&y>=z.y&&y<=z.y+z.h);
   if(!zone)throw Error('Outside block: '+text);
   zone.seen+=text;
   if(zone!==boxes[0]&&Math.abs(size*72/25.4-6.5)>.001)throw Error('Expected small');
   contrast=Math.min(contrast,ratio);
   const k=size/face.unitsPerEm,{glyphs,positions}=face.layout(text);
   let dx=0;
   for(const [i,g] of glyphs.entries()){
    const pos=positions[i],bb=g.bbox;
    if(bb.maxY>bb.minY){
     const l=x+k*(dx+pos.xOffset+bb.minX),r=x+k*(dx+pos.xOffset+bb.maxX);
     const t=y-k*(pos.yOffset+bb.maxY),b=y-k*(pos.yOffset+bb.minY);
     edge=Math.min(edge,l,74.25-r,t,105-b);
     if(zone.key)gap=Math.min(gap,l-zone.x,zone.x+zone.w-r,t-zone.y,zone.y+zone.h-b);
    }
    dx+=pos.xAdvance;
   }
  }
  const compact=s=>s.normalize('NFKC').replace(/\s/g,'');
  for(const z of boxes)if(compact(z.expected)!==compact(z.seen))throw Error('Incomplete: '+z.expected+' got '+z.seen);
  return {cells:boxes.filter(z=>z.key).length,edge,gap,contrast};
 }
 return [await check('read.pdf',5,1),await check('print.pdf',0,5)];
})()"""

def test(root):
    src=ROOT/'examples/night-visitors.json'
    out=root/'issue'
    run(src,out,dict(read=True,project=True))
    saved=json.loads((out/'project.zine').read_text())
    blocks=lambda doc:doc['doc']['sides'][0]['pages'][5]['blocks']
    source=json.loads(src.read_text())['pages'][5]['blocks']
    assert blocks(saved)[2]['type']=='table'
    for i in (1,2,3):
        k='cells' if i==2 else 'text'
        assert blocks(saved)[i][k]==source[i][k] and blocks(saved)[i]['size']=='small'
    b=Browser(root/'proof')
    try:
        b.start()
        def reopen(project,actions=None):
            b.js('agents.run('+json.dumps([dict(project=project,actions=actions or []),{},dict(project=True,read=True)])+')')
            return b.js("agents.file('project.zine').then(v=>JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(v),c=>c.charCodeAt(0)))))")
        again=reopen(saved)
        assert blocks(again)==blocks(saved)
        for result in b.js(inspect):
            print(result)
            assert result['cells']==21 and result['gap']>.05 and result['edge']>4.5 and result['contrast']>=4.5
        def edit(index,key,value):
            return dict(op='inline',page=6,index=index,key=key,value=value)
        note=source[3]['text'].replace('one question','two questions')
        changed=reopen(again,[edit(2,'4:1','Lost twin'),edit(3,'text',note)])
        final=reopen(changed)
        assert blocks(final)[2]['cells'][4][1]=='Lost twin' and blocks(final)[3]['text']==note
        b.js(inspect)
        try:reopen(saved,[edit(2,'6:2','A long story '*100)])
        except RuntimeError as e:assert 'overflow' in str(e),str(e)
        else:raise AssertionError('Accepted an overflowing cell')
        print('PASS dense text, table cells, inline edits and overflow')
    finally:b.close()

with TemporaryDirectory() as tmp:test(Path(tmp))
