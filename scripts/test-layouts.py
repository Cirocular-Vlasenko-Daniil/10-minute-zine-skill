"""Exercise layout examples, source markup round trips and PDF text operators."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from browser import Browser, ROOT, run

def check_markup(root,source,saved):
    b=Browser(root/'profile')
    try:
        b.start()
        result=b.js('agents.run('+json.dumps([{'project':saved},{},dict(project=True,read=True)])+')')
        assert result['print.pdf']==1 and result['read.pdf']==8
        data=b.js(r"""(async()=>{
          const file=async name=>Uint8Array.from(atob(await agents.file(name)),c=>c.charCodeAt(0));
          const saved=JSON.parse(new TextDecoder().decode(await file('project.zine')));
          const key=PDFLib.PDFName.of;
          const unpack=stream=>new TextDecoder().decode(PDFLib.decodePDFRawStream(stream).decode());
          async function inspect(name,index) {
            const pdf=await PDFLib.PDFDocument.load(await file(name));
            const page=pdf.getPage(index).node, fonts=page.Resources().lookup(key('Font'));
            const ops=unpack(page.Contents().lookup(0));
            const runs=[];
            let face,map;
            for(const line of ops.split('\n')){
              const args=line.split(' '),op=args.pop();
              if(op==='Tf'){
                const font=fonts.lookup(key(args[0].slice(1)));
                face=font.lookup(key('BaseFont')).toString();
                const cmap=unpack(font.lookup(key('ToUnicode')));
                map=new Map([...cmap.matchAll(/<([\da-f]{4})> <([\da-f]{4})>/gi)]
                  .map(([,a,b])=>[a,String.fromCharCode(parseInt(b,16))]));
              }
              if(op==='Tj')runs.push([face,args[0].slice(1,-1).match(/.{4}/g).map(g=>map.get(g)).join('')]);
            }
            return {runs,fills:ops.split('\n').filter(x=>x==='f').length};
          }
          return {pages:saved.doc.sides[0].pages.map(p=>p.blocks.filter(b=>b.id!==saved.doc.agentsCreditId).map(b=>b.text)),
            read:await inspect('read.pdf',1),print:await inspect('print.pdf',0)};
        })()""")
        assert data['pages']==[[b['text'] for b in p['blocks']] for p in source['pages']]
        for mode in ('read','print'):
            runs=data[mode]['runs']
            assert any('bold' in f.lower() and 'twice' in t for f,t in runs),runs
            assert any('italic' in f.lower() and 'eight' in t for f,t in runs),runs
            assert not any('*' in t for f,t in runs)
            assert any(t=='2.' for f,t in runs)
            assert data[mode]['fills']>=2
            print(mode,'bold, italic, numbering, vector fills',data[mode]['fills'])
        assert not b.errors,b.errors
    finally:b.close()

def test():
    with TemporaryDirectory() as folder:
        root=Path(folder)
        for name in ['steps','comic','grid4','grid8','grid9','postcard','duo']:
            job=ROOT/'examples'/('layout-'+name+'.json')
            src=json.loads(job.read_text(encoding='utf-8'))
            out=root/name
            report=run(job,out,dict(project=True,read=True))
            assert report['print.pdf']==1 and report['read.pdf']==8
            saved=json.loads((out/'project.zine').read_text(encoding='utf-8'))
            side=saved['doc']['sides'][0]
            pages=side['pages']
            for a,b in zip(src['pages'],pages):
                assert [i['text'] for i in a['blocks'] if 'text' in i]==[i['text'] for i in b['blocks'] if 'text' in i and i['id']!=saved['doc']['agentsCreditId']]
            blocks=pages[0]['blocks']
            if name=='steps':
                assert saved['doc']['paper']=='#ffffff'
                check_markup(root,src,saved)
            else:
                assert side['spreadBg']['3']['asset'] in saved['assets']
            if name.startswith('grid'):
                n=int(name[4:])
                pics=[b for b in blocks if b['type']=='image']
                assert len(pics)==n and len(blocks)==n+1
                assert len({(b['w'],b['h']) for b in pics})==1
                assert len({b['x'] for b in pics})==(3 if n==9 else 2)
                assert any(b['type']=='heading' and b['size']=='XL' for b in blocks)
            if name=='comic':assert any(b['type']=='image' and b['x']+b['w']==3 for b in blocks)
            if name=='postcard':assert saved['doc']['paperPrint'] and saved['doc']['paper']!='#ffffff'
            if name=='duo':
                assert all(b['filter']=='dither' for p in pages for b in p['blocks'] if b['type']=='image')
                assert len(set(saved['doc']['colors'][k] for k in ['ink','accent','meta']))==2
            print(name,'PASS',flush=True)

if __name__=='__main__':test()
