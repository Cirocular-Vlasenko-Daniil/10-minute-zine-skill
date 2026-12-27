"""Compare the editor inspector and the two PDF exports after reopening."""
import base64,json
from zipfile import ZipFile
from pathlib import Path
from tempfile import TemporaryDirectory
from browser import Browser,ROOT,run

# The first title in read.pdf and the last panel in print.pdf have the
# same local coordinate system. Use the embedded title face as a selector.
inspect=r"""(async()=>{
 const values=k=>[...document.querySelectorAll('[data-set-'+k+']')].map(e=>e.getAttribute('data-set-'+k));
 const selected=k=>document.querySelector('[data-set-'+k+'].on')?.getAttribute('data-set-'+k);
 const positions=[];
 for(const name of ['read.pdf','print.pdf']){
  const pdf=await PDFLib.PDFDocument.load(await agents.file(name));
  const ops=new TextDecoder().decode(PDFLib.decodePDFRawStream(pdf.getPage(0).node.Contents().lookup(0)).decode());
  const lines=ops.split('\n');
  let size=0,at;
  for(const line of lines){
   const a=line.split(' ');
   if(line.endsWith(' Tf'))size=Number(a[1]);
   if(line.endsWith(' Tm'))at=a.slice(-3,-1).map(Number);
   if(line.endsWith(' Tj')&&size>10)positions.push([at[0],105-at[1],size*72/25.4]);
  }
 }
 return {options:values('valign'),v:selected('valign'),h:selected('align'),positions};
})()"""

# Read the exported page pixels rather than treating the baseline as a glyph edge.
ink=r"""(async()=>{
 const im=await createImageBitmap(new Blob([Uint8Array.from(atob(window.png),c=>c.charCodeAt(0))],{type:'image/png'}));
 const c=document.createElement('canvas'),ctx=c.getContext('2d');
 const w=c.width=im.width,h=c.height=im.height;
 ctx.drawImage(im,0,0);
 const px=ctx.getImageData(0,0,w,h).data;
 let x0=w,y0=h,x1=0,y1=0;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const k=4*(w*y+x);
   if(px[k]+px[k+1]+px[k+2]<270){
     x0=Math.min(x,x0);y0=Math.min(y,y0);x1=Math.max(x,x1);y1=Math.max(y,y1);
   }
 }
 return [74.25*x0/w,105*y0/h,74.25*(w-x1-1)/w,105*(h-y1-1)/h];
})()"""

def test():
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        b=Browser(root/'inspect')
        try:
            b.start()
            for name in ('top','middle','bottom','photo'):
                path=ROOT/'examples'/('align-'+name+'.json')
                out=root/name
                result=run(path,out,dict(project=True,read=True,preview=True,png=540))
                assert result['print.pdf']==1 and result['read.pdf']==8
                assert (out/'preview.png').read_bytes().startswith(b'\x89PNG')
                with ZipFile(out/'pages.zip') as archive:
                    b.js('window.png='+json.dumps(base64.b64encode(archive.read('01.png')).decode())+';true')
                left,top,right,bottom=b.js(ink)
                print(name,'ink margins mm',left,top,right,bottom,flush=True)
                assert min(left,top,right,bottom)>4.5
                assert left+right<70 and top+bottom<104
                if name=='middle':
                    # The midpoint of visible ink can differ from the advance centre.
                    assert abs(top-bottom)/2<.5 and abs(left-right)/2<1
                elif name=='bottom':assert bottom<6
                else:assert top<6
                saved=json.loads((out/'project.zine').read_text(encoding='utf-8'))
                side=saved['doc']['sides'][0]
                assert side['pages'][1]['blocks'][-1]['valign']=='top'
                assert side['pages'][6]['blocks'][-1]['valign']=='bottom'
                if name=='photo':assert side['joinCovers'] and side['spreadBg']['7']['asset'] in saved['assets']
                # Only the cover should use XL in these fixtures.
                job=dict(project=saved,actions=[dict(op='view',page=1,index=0)])
                b.js('agents.run('+json.dumps([job,{},dict(read=True,preview=True)])+')')
                data=b.js(inspect)
                print(name,data,flush=True)
                assert data['options']==['top','middle','bottom']
                assert data['v']==('top' if name=='photo' else name)
                assert data['h']=={'photo':'right','middle':'center'}.get(name,'left')
                reader,sheet=data['positions']
                assert all(abs(a-b)<.01 for a,b in zip(reader,sheet))
                x,y,pt=reader
                assert abs(pt-32)<.01
                if name=='middle':
                    # DAWN, Unbounded Bold 32 pt, 47.58267 mm advance on A4.
                    assert abs(x+47.58267/2-74.25/2)<.01
                elif name=='photo':assert x>20
                else:assert abs(x-5)<.01
                lo,hi={'top':(10,16),'middle':(53,60),'bottom':(97,101)}[data['v']]
                assert lo<y<hi
            assert not b.errors,b.errors
        finally:b.close()

if __name__=='__main__':test()
