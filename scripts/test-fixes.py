"""Reject incompatible sheet choices and exercise compact divider patterns."""
import json,base64
from pathlib import Path
from tempfile import TemporaryDirectory
from browser import Browser,ROOT

def test(b):
    def export(spec):
        return b.js('agents.run('+json.dumps([spec,{},dict(project=True,read=True)])+')')
    def reject(spec,reason):
        try:export(spec)
        except RuntimeError as e:assert reason in str(e),str(e)
        else:raise AssertionError('Unexpected export')
    pages=[{} for _ in range(8)]
    for args in [dict(shape='square'),dict(format='Letter'),dict(shape='square',format='Letter')]:
        reject(dict(pages=pages,booklet='A5',**args),'Booklet A5 requires A4')
    reject(dict(pages=pages,count=12),'requires a booklet')
    for size,paper in [('A5','A4'),('HL','Letter'),('A4','A3')]:
        export(dict(pages=pages,booklet=size,format=paper))
    export(dict(pages=pages,shape='square',format='Letter'))
    spec=json.loads((ROOT/'examples/dividers.json').read_text())
    export(spec)
    saved=json.loads(base64.b64decode(b.js("agents.file('project.zine')")))
    export(dict(project=saved))
    again=json.loads(base64.b64decode(b.js("agents.file('project.zine')")))
    pattern=again['doc']['sides'][0]['pages'][0]['blocks'][1:]
    assert len(pattern)==5 and all((x['w'],x['h'],x['style'])==(1,1,'three') for x in pattern)
    counts=b.js(r"""(async()=>{
      const out=[];
      for(const n of ['read.pdf','print.pdf']){
       const pdf=await PDFLib.PDFDocument.load(await agents.file(n));
       const ops=new TextDecoder().decode(PDFLib.decodePDFRawStream(pdf.getPage(0).node.Contents().lookup(0)).decode());
       out.push(ops.split('\n').filter(x=>x==='f').length);
      }
      return out;
    })()""")
    assert counts==[15,15],counts
    spec['pages'][0]['blocks'].append(dict(type='divider',x=0,y=5,w=1,h=1))
    reject(spec,'block limit')
    print('PASS format conflicts, valid paper pairs, pattern reopen, PDF fills',counts)

if __name__=='__main__':
    with TemporaryDirectory() as folder:
        b=Browser(Path(folder))
        try:
            b.start()
            test(b)
        finally:b.close()
