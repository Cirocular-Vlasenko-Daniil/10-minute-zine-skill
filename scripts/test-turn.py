"""Verify rotated text, visible margins and imposed panels after project import."""
from browser import Browser, ROOT, run
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import base64, json

inspect=r"""(async()=>{
 const file=async n=>Uint8Array.from(atob(await agents.file(n)),c=>c.charCodeAt(0));
 const key=PDFLib.PDFName.of;
 const decode=s=>new TextDecoder().decode(PDFLib.decodePDFRawStream(s).decode());
 async function panels(name){
  const pdf=await PDFLib.PDFDocument.load(await file(name)),out=[];
  for(const p of pdf.getPages()){
   const fonts=p.node.Resources().lookup(key('Font'));
   let panel,map,at,turn=0;
   const stack=[];
   for(const line of decode(p.node.Contents().lookup(0)).split('\n')){
    const a=line.split(' '),op=a.pop();
    if(op==='q')stack.push(turn);
    if(op==='Q')turn=stack.pop();
    if(op==='cm'){
     const [x,b,c,y,e,f]=a.map(Number),k=72/25.4;
     if(Math.abs(Math.abs(x)-k)<.0001){
      panel={matrix:[x/k,y/k,e/k,f/k].map(v=>Math.round(v*100)/100),runs:[],images:0};
      out.push(panel);
     }
     if(!x&&!y&&b===-c&&Math.abs(b)===1)turn=[b,e,f];
    }
    if(op==='Do'){
     panel.images++;
     const obj=p.node.Resources().lookup(key('XObject')).lookup(key(a[0].slice(1)));
     const bytes=obj.getContents();
     const im=await createImageBitmap(new Blob([bytes],{type:'image/jpeg'}));
     const c=document.createElement('canvas'),ctx=c.getContext('2d');
     c.width=im.width;c.height=im.height;ctx.drawImage(im,0,0);
     // The first and last dots of the first row before the reader turns the sheet.
     const pixel=y=>Array.from(ctx.getImageData(c.width/8,c.height*y/16,1,1).data);
     panel.dots=[pixel(15),pixel(1)];
    }
    if(op==='Tm')at=a.slice(-2).map(Number);
    if(op==='Tf'){
     const font=fonts.lookup(key(a[0].slice(1)));
     map=new Map([...decode(font.lookup(key('ToUnicode'))).matchAll(/<([\da-f]{4})> <([\da-f]{4})>/gi)]
       .map(([,g,s])=>[g.toUpperCase(),String.fromCharCode(parseInt(s,16))]));
    }
    if(op==='Tj')panel.runs.push([turn,at,a[0].slice(1,-1).match(/.{4}/g).map(g=>map.get(g.toUpperCase())).join('')]);
   }
  }
  return {size:pdf.getPages().map(p=>[p.getWidth(),p.getHeight()].map(v=>Math.round(v*25.4/72*100)/100)),out};
 }
 return [JSON.parse(new TextDecoder().decode(await file('project.zine'))),await panels('read.pdf'),await panels('print.pdf')];
})()"""

ink=r"""(async()=>{
 const img=await createImageBitmap(new Blob([Uint8Array.from(atob(window.png),c=>c.charCodeAt(0))]));
 const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d');
 const w=canvas.width=img.width,h=canvas.height=img.height;
 ctx.drawImage(img,0,0);
 const data=ctx.getImageData(0,0,w,h).data;
 let l=w,r=0,t=h,b=0;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const k=4*(y*w+x);
  if(data[k]>data[k+1]+65){
   l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y);
  }
 }
 return [l*74.25/w,(w-1-r)*74.25/w,t*105/h,(h-1-b)*105/h];
})()"""

def test(name,root):
    src=ROOT/'examples'/(name+'.json')
    job=json.loads(src.read_text())
    result=run(src,root/name,dict(project=True,read=True))
    saved=json.loads((root/name/'project.zine').read_text())
    b=Browser(root/(name+'-profile'))
    try:
        b.start()
        b.js('agents.run('+json.dumps([{'project':saved},{},dict(project=True,read=True,png=540)])+')')
        reopened,reader,sheet=b.js(inspect)
        for doc in [saved,reopened]:
            side=doc['doc']['sides'][0]
            for p,q in zip(job['pages'],side['pages']):
                blocks=[z for z in q['blocks'] if z['id']!=doc['doc']['agentsCreditId']]
                assert p['grid']==q['grid'] and len(p['blocks'])==len(blocks)
                for a,z in zip(p['blocks'],blocks):
                    for k,v in a.items():
                        if k=='asset':assert z[k] in doc['assets']
                        else:assert z[k]==v,(k,v,z)
            if name=='turn-spread':assert side['spreadGrid']['3']
        assert reader['size']==[[74.25,105]]*8 and sheet['size']==[[297,210]]
        pages=reader['out']
        assert len(pages)==len(sheet['out'])==8
        for j,i in enumerate([4,3,2,1,5,6,7,0]):
            panel=sheet['out'][j]
            sign=-1 if j<4 else 1
            assert panel['matrix']==[sign,sign,(j%4+(j<4))*74.25,210 if j<4 else 0],panel['matrix']
            assert panel['runs']==pages[i]['runs'] and panel['images']==pages[i]['images']
        if name=='side-headings':
            path=root/'sides.zip'
            path.write_bytes(base64.b64decode(b.js("agents.file('pages.zip')")))
            with ZipFile(path) as z:
                for i,word in enumerate(['NEAR','FAR','RHYTHM','QUIET'],1):
                    p=pages[i]
                    turns=[(m,t) for m,_,t in p['runs'] if m]
                    assert ''.join(t for _,t in turns)==word and turns[0][0][0]==(1 if i%2 else -1)
                    b.js('window.png='+json.dumps(base64.b64encode(z.read(f'{i+1:02}.png')).decode())+';true')
                    margins=b.js(ink)
                    print(word,[round(v,2) for v in margins])
                    assert min(margins)>4.5 and margins[2 if i<3 else 3]<6.5
                    assert margins[0 if i%2 else 1]<13
        else:
            for panel in (pages[3],sheet['out'][1]):
                first,last=panel['dots']
                assert first[2]>first[0]+25 and last[0]>last[2]+70,(first,last)
            assert [p['images'] for p in pages]==[0,0,0,1,0,0,0,0]
            for i,title in [(3,'01/FINDTHEBEAT'),(4,'02/PLAYAROW')]:
                runs=pages[i]['runs']
                assert all(m and m[0]==1 for m,_,_ in runs)
                assert ''.join(t for _,_,t in runs).replace(' ','').startswith(title)
        print(name,'PASS')
    finally:b.close()

with TemporaryDirectory() as tmp:
    for name in ['side-headings','turn-spread']:test(name,Path(tmp))
