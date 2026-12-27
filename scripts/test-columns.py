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
            let face,map,position,panel=0;
            for(const line of ops.split('\n')){
              const args=line.split(' '),op=args.pop();
              if(op==='Tf'){
                const font=fonts.lookup(key(args[0].slice(1)));
                face=font.lookup(key('BaseFont')).toString();
                const cmap=unpack(font.lookup(key('ToUnicode')));
                map=new Map([...cmap.matchAll(/<([\da-f]{4})> <([\da-f]{4})>/gi)]
                  .map(([,a,b])=>[a,String.fromCharCode(parseInt(b,16))]));
              }
              if(op==='cm'&&Math.abs(Math.abs(+args[0])-72/25.4)<.0001)panel++;
              if(op==='Tm')position=[...args.slice(-2).map(Number),panel];
              if(op==='Tj')runs.push([face,args[0].slice(1,-1).match(/.{4}/g).map(g=>map.get(g)).join(''),position]);
            }
            return {runs,images:ops.match(/ Do\n/g)?.length||0,
              turns:ops.split('\n').filter(l=>/^0 -?1 -?1 0 .* cm$/.test(l)).map(l=>+l.split(' ')[1]),
              fills:ops.split('\n').filter(x=>x==='f').length};
          }
          return {pages:saved.doc.sides[0].pages.map(p=>p.blocks.filter(b=>b.id!==saved.doc.agentsCreditId)),
            read:await Promise.all(Array.from({length:8},(_,i)=>inspect('read.pdf',i))),print:await inspect('print.pdf',0)};
        })()""")
        for page,blocks in zip(source['pages'],data['pages']):
            assert len(page['blocks'])==len(blocks)
            for src,dst in zip(page['blocks'],blocks):
                for key,v in src.items():
                    if key=='asset':assert dst[key] in saved['assets']
                    else:assert dst.get(key)==v,(key,v,dst)
                if src['type']=='quote':assert not dst.get('knock')
        photo=saved['doc']['sides'][0]['pages'][1]['blocks'][0]
        assert photo['type']=='imagecap' and photo['caption']=='Market / 01A'
        assert photo['asset'] in saved['assets']
        reader,sheet=data['read'],data['print']
        for output in (reader[1],sheet):
            runs=output['runs']
            assert ''.join(t for _,t,_ in runs).replace(' ','').count('Market/01A')==1
            # Coordinates are local to the A7 panel in both PDF streams.
            # The fourth imposed panel holds page 2. Other panels reuse its coordinates.
            target=4 if output is sheet else 1
            label=''.join(t for _,t,(x,y,panel) in runs if panel==target and 4.99<=x<25 and 5<y<8)
            assert label.replace(' ','')=='Market/01A',label
        assert reader[3]['turns']==[1] and reader[4]['turns']==[-1],reader[3:5]
        assert sorted(sheet['turns'])==[-1,1]
        assert [p['images'] for p in reader]==[1,1,1,1,1,0,1,0] and sheet['images']==6
        for page,words in [(1,'Leave room for motion.'),(2,'Keep the ridge in view.'),
                           (3,'Market / 01'),(4,'Ridge / 02'),(5,'The rest is silence.'),
                           (5,'William Shakespeare, Hamlet'),(6,'Check the edges.'),(7,'Take one frame home.')]:
            for output in (reader[page],sheet):
                assert words.replace(' ','') in ''.join(t for f,t,_ in output['runs']).replace(' ',''),words
        for page,face,word in [(1,'bold','room'),(2,'italic','ridge')]:
            for output in (reader[page],sheet):
                assert any(face in f.lower() and word in t for f,t,_ in output['runs']),output
        for page,index,props,error in [(6,2,dict(by='long attribution '*24),'overflow'),
           (4,0,dict(orientation='sideways'),'orientation'),(3,1,dict(w=1),'width'),
           (2,0,dict(caption='too long '*40),'overflow'),(2,0,dict(px=2),'px')]:
            job=dict(project=saved,actions=[dict(op='set',page=page,index=index,props=props)])
            try:b.js('agents.run('+json.dumps([job,{},{}])+')')
            except RuntimeError as exc:assert error in str(exc),str(exc)
            else:raise AssertionError(props)
    finally:b.close()

with TemporaryDirectory() as td:
    root=Path(td)
    source=ROOT/'examples/layout-columns.json'
    report=run(source,root/'out',dict(read=True,project=True))
    assert len(report['dpi'])==6 and min(report['dpi'])>=170
    check_markup(root,json.loads(source.read_text()),json.loads((root/'out/project.zine').read_text()))
    print('PASS captions, columns, quotes, rotations, reopening, reader and print PDFs')
