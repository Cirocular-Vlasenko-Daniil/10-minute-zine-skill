"""Inspect the saved square adventure and both PDF streams."""
from browser import Browser, ROOT, run
from pathlib import Path
from tempfile import TemporaryDirectory
import json

inspect=r"""(async()=>{
 const file=async n=>Uint8Array.from(atob(await agents.file(n)),c=>c.charCodeAt(0));
 const key=PDFLib.PDFName.of;
 const decode=s=>new TextDecoder().decode(PDFLib.decodePDFRawStream(s).decode());
 const {fontBytes}=await import('./js/fonts.js?v=407f23c4');
 const fonts=['ibm-plex-sans:r','oswald:b'].map(id=>fontkit.create(new Uint8Array(fontBytes(id))));
 async function panels(name){
  const pdf=await PDFLib.PDFDocument.load(await file(name)),out=[];
  for(const p of pdf.getPages()){
   const fonts=p.node.Resources().lookup(key('Font'));
   let panel,map,at,size,heading,transforms=[];

   for(const line of decode(p.node.Contents().lookup(0)).split('\n')){
    const a=line.split(' '),op=a.pop();


    if(op==='cm'){
     const [x,b,c,y,e,f]=a.map(Number),k=72/25.4;
     if(Math.abs(Math.abs(x)-k)<.0001){
      panel={matrix:[x/k,y/k,e/k,f/k].map(v=>Math.round(v*100)/100),runs:[],images:0};
      out.push(panel);transforms=[];
     }else transforms.push([x,y,e,f]);
    }
    if(op==='Do'){
     panel.images++;
     panel.art=transforms.slice(-4);
    }
    if(op==='Tm')at=a.slice(-2).map(Number);
    if(op==='Tf'){
     const font=fonts.lookup(key(a[0].slice(1)));
     heading=/oswald/i.test(font.lookup(key('BaseFont')).toString()); size=Number(a[1]);
     map=new Map([...decode(font.lookup(key('ToUnicode'))).matchAll(/<([\da-f]{4})> <([\da-f]{4})>/gi)]
       .map(([,g,s])=>[g.toUpperCase(),String.fromCharCode(parseInt(s,16))]));
    }
    if(op==='Tj')panel.runs.push([heading,size,at,a[0].slice(1,-1).match(/.{4}/g).map(g=>map.get(g.toUpperCase())).join('')]);
   }
  }
  for(const [i,panel] of out.entries()){
   const w=i===8?297:74.25,h=i===8?148.5:74.25;
   let margin=Infinity;
   for(const [heading,size,[x,y],text] of panel.runs){
    const f=fonts[+heading],k=size/f.unitsPerEm;
    const {glyphs,positions}=f.layout(text);
    let dx=0;
    for(const [j,g] of glyphs.entries()){
     const {xOffset,yOffset,xAdvance}=positions[j],bb=g.bbox;
     if(bb.maxY>bb.minY){
      const l=x+(dx+xOffset+bb.minX)*k,r=x+(dx+xOffset+bb.maxX)*k;
      const b=y+(yOffset+bb.minY)*k,t=y+(yOffset+bb.maxY)*k;
      margin=Math.min(margin,l,w-r,b,h-t);
      if(i===8)margin=Math.min(margin,...[74.25,148.5,222.75].map(v=>Math.max(l-v,v-r)),Math.max(b-74.25,74.25-t));
     }
     dx+=xAdvance;
    }
   }
   panel.margin=margin;
  }
  return {size:pdf.getPages().map(p=>[p.getWidth(),p.getHeight()].map(v=>Math.round(v*25.4/72*100)/100)),out};
 }
 return [JSON.parse(new TextDecoder().decode(await file('project.zine'))),await panels('read.pdf'),await panels('print.pdf')];
})()"""

def test(root):
    job=ROOT/'examples/last-lift.json'
    out=root/'issue'
    run(job,out,dict(read=True,project=True))
    original=json.loads((out/'project.zine').read_text())
    b=Browser(root/'verify')
    try:
        b.start()
        def export(doc,actions=None):
            spec=dict(project=doc,actions=actions or [])
            b.js('agents.run('+json.dumps([spec,{},dict(project=True,read=True)])+')')
            return b.js(inspect)
        saved,r,p=export(original)
        assert original['doc']==saved['doc']
        side=saved['doc']['sides'][0]
        assert len(side['pages'])==8 and not side['spreadGrid']
        assert side['spreadBg']['3']['asset'] in saved['assets']
        assert side['pages'][0]['bg']['asset'] in saved['assets']
        assert r['size']==[[74.25,74.25]]*8+[[297,148.5]]
        assert p['size']==[[297,210]]*2
        pages=r['out']
        assert len(pages)==len(p['out'])==9
        assert [a['images'] for a in pages]==[1,0,0,1,1,0,0,0,0]
        print('Margins mm', [round(a['margin'],2) for a in pages])
        for j,i in enumerate([4,3,2,1,5,6,7,0,8]):
            panel=p['out'][j]
            sign=-1 if j<4 else 1
            expected=[sign,sign,(j%4+(j<4))*74.25,210 if j<4 else 61.5]
            assert panel['matrix']==expected,(j,panel['matrix'],expected)
            assert panel['runs']==pages[i]['runs'] and panel['images']==pages[i]['images']
            assert pages[i]['margin']>=3.0
        for left,right in [(pages[3],pages[4]),(p['out'][1],p['out'][0])]:
            for panel,offset in [(left,0),(right,-74.25)]:
                assert panel['art'][0]==[1,1,offset,0] and panel['art'][2]==[148.5,74.25,0,0]
        for i in range(8):
            words=''.join(t for h,_,_,t in pages[i]['runs'] if h)
            assert words.replace(' ','')==side['pages'][i]['blocks'][0]['text'].replace(' ','')
        for group,expected in [(pages[:1],28.8),(pages[1:8],13.5),(pages[8:],22.33)]:
            sizes={round(s*72/25.4,2) for a in group for h,s,_,_ in a['runs'] if h}
            print('Heading pt',sizes)
            assert sizes=={expected}
        changed,_,_=export(saved,[dict(op='set',page=4,index=0,props=dict(text='THE PASS')),
            dict(op='set',page=1,side=1,index=3,props=dict(fieldcols=8))])
        final,reader,sheet=export(changed)
        final_side=final['doc']['sides'][0]
        assert final_side['spreadBg']==side['spreadBg']
        assert final_side['pages'][0]['bg']==side['pages'][0]['bg']
        assert final['assets']==saved['assets']
        assert final['doc']['sides'][1]['poster']['blocks'][3]['fieldcols']==8
        assert final['doc']['sides'][0]['pages'][3]['blocks'][0]['text']=='THE PASS'
        assert 'PASS' in ''.join(t for *_,t in reader['out'][3]['runs'])
        assert reader['out'][3]['runs']==sheet['out'][1]['runs']
        print('PASS square spread, editable labels and reverse grid, imposition')
    finally:b.close()

with TemporaryDirectory() as tmp:test(Path(tmp))
