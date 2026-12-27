"""Measure visible tiles in the pinned PDF export, including transparent padding."""
import base64,json
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from browser import Browser,ROOT,run

# The editor places each raster with a scale matrix followed by an identity
# transform. Read the alpha mask to exclude letterboxing and collage gutters.
measure=r"""(async()=>{
 const pdf=await PDFLib.PDFDocument.load(window.proof);
 const page=pdf.getPage(0).node,key=PDFLib.PDFName.of;
 const decode=s=>PDFLib.decodePDFRawStream(s).decode();
 const ops=new TextDecoder().decode(decode(page.Contents().lookup(0))).split('\n');
 const bands=a=>Array.from(a.join('').matchAll(/1+/g),m=>m[0].length);
 const results=[];
 for(const [i,line] of ops.entries()){
  if(!line.endsWith(' Do'))continue;
  const name=line.split(' ')[0].slice(1);
  const img=page.Resources().lookup(key('XObject')).lookup(key(name));
  const mask=img.dict.lookup(key('SMask'));
  const w=img.dict.lookup(key('Width')).asNumber(),h=img.dict.lookup(key('Height')).asNumber();
  const data=decode(mask);
  if(data.length!==w*h)throw Error('Unexpected PDF mask');
  const cols=new Uint8Array(w),rows=new Uint8Array(h);
  for(let p=0;p<data.length;p++)if(data[p]>=128)cols[p%w]=rows[Math.floor(p/w)]=1;
  const [sx,,,sy]=ops[i-2].split(' ').map(Number);
  results.push([bands(cols).map(n=>n*sx/w),bands(rows).map(n=>n*sy/h)]);
 }
 const sizes=ops.filter(x=>x.endsWith(' Tf')).map(x=>Number(x.split(' ')[1])*72/25.4);
 return {results,sizes};
})()"""

# Find the visible gap between the final photograph and the caption.
gap=r'''(async()=>{
 const im=await createImageBitmap(new Blob([Uint8Array.from(atob(window.png),c=>c.charCodeAt(0))],{type:'image/png'}));
 const c=document.createElement('canvas'),ctx=c.getContext('2d');
 const w=c.width=im.width,h=c.height=im.height;
 ctx.drawImage(im,0,0);
 const px=ctx.getImageData(0,0,w,h).data;
 const rows=new Uint8Array(h);
 for(let i=0;i<w*h;i++)if(px[4*i]+px[4*i+1]+px[4*i+2]<520)rows[Math.floor(i/w)]=1;
 const groups=[...rows.join('').matchAll(/1+/g)];
 const [last,caption]=groups.slice(-2);
 return [(caption.index-last.index-last[0].length)*105/h,caption[0].length*105/h];
})()'''

def test():
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        b=Browser(root/'check')
        try:
            b.start()
            for n,across,side in [(4,2,29.26),(8,4,13.44),(9,3,16.21),(16,4,15.06)]:
                job=ROOT/'examples'/f'squares-{n}.json'
                out=root/str(n)
                report=run(job,out,dict(project=True,read=True,png=540))
                assert report['print.pdf']==1 and report['read.pdf']==8
                r=report['squareCover']
                assert r['tiles']==n and r['across']==across and abs(r['tileMM']-side)<.01
                project=json.loads((out/'project.zine').read_text(encoding='utf-8'))
                front=project['doc']['sides'][0]['pages'][0]
                title,=[v for v in front['blocks'] if v['type']=='heading']
                images=[v for v in front['blocks'] if v['type']=='image']
                assert title['valign']=='top' and title['y']==max(im['y']+im['h'] for im in images)
                with ZipFile(out/'pages.zip') as archive:
                    b.js('window.png='+json.dumps(base64.b64encode(archive.read('01.png')).decode())+';true')
                distance,height=b.js(gap)
                print(n,'caption gap mm',distance,'height',height,flush=True)
                assert 2<distance<4.5 and 1<height<5
                assert title['type']=='heading' and title['size']=='S' and title['align']=='center'
                assert not title.get('knock') and title['w']==front['grid'][0]
                count=1 if n==16 else n
                assert len(images)==len({im['asset'] for im in images})==count
                for im in images:
                    a=project['assets'][im['asset']]
                    assert a['w']==a['h']==r['spanPx']
                data=base64.b64encode((out/'read.pdf').read_bytes()).decode()
                b.js('window.proof='+json.dumps(data)+';true')
                proof=b.js(measure)
                sizes=proof['sizes']
                assert sizes and all(abs(s-{4:10.24,8:9.9,9:9.9,16:11}[n])<.01 for s in sizes),sizes
                print('Heading pt',sizes)
                masks=proof['results']
                assert len(masks)==count
                dim=4 if n==16 else 1
                for cols,rows in masks:
                    assert len(cols)==len(rows)==dim
                    assert all(abs(v-side)<.18 for v in cols+rows),(side,cols,rows)
                print(n,'PASS, visible mm',masks[0],flush=True)
            old=dict(project=True,read=True)
            src=json.loads(job.read_text(encoding='utf-8'))
            src['squareTitlePosition']='above'
            path=root/'above.json'
            path.write_text(json.dumps(src),encoding='utf-8')
            run(path,root/'above',old)
            blocks=json.loads((root/'above/project.zine').read_text())['doc']['sides'][0]['pages'][0]['blocks']
            assert blocks[0]['type']=='heading' and blocks[0]['y']==0 and blocks[1]['y']==1
            for values in [[],[{}]*5,[{'asset':'missing'}]*4]:
                spec=dict(pages=[{} for _ in range(8)],squareCover=values,title='Test')
                try:b.js('agents.run('+json.dumps([spec,{},{}])+')')
                except RuntimeError as e:assert 'squareCover' in str(e)
                else:raise AssertionError('Invalid square cover accepted')
            assert not b.errors,b.errors
        finally:b.close()

if __name__=='__main__':test()
