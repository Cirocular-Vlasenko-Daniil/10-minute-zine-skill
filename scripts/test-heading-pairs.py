"""Check the actual heading runs in both PDFs after reopening the saved project."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from browser import Browser, ROOT

inspect=r"""(async()=>{
 const file=async name=>Uint8Array.from(atob(await agents.file(name)),c=>c.charCodeAt(0));
 const key=PDFLib.PDFName.of;
 const unpack=s=>new TextDecoder().decode(PDFLib.decodePDFRawStream(s).decode());
 async function headings(name){
  const pdf=await PDFLib.PDFDocument.load(await file(name));
  return pdf.getPages().map(page=>{
   const fonts=page.node.Resources().lookup(key('Font')),result=[];
   let map,y;
   for(const line of unpack(page.node.Contents().lookup(0)).split('\n')){
    const args=line.split(' '),op=args.pop();
    if(op==='Tf'){
     const font=fonts.lookup(key(args[0].slice(1)));
     map=/oswald/i.test(font.lookup(key('BaseFont')).toString())?
      new Map([...unpack(font.lookup(key('ToUnicode'))).matchAll(/<([\da-f]{4})> <([\da-f]{4})>/gi)]
       .map(([,a,b])=>[a.toUpperCase(),String.fromCharCode(parseInt(b,16))])):null;
    }
    if(op==='Tm')y=Number(args.pop());
    if(op==='Tj'&&map)result.push([args[0].slice(1,-1).match(/.{4}/g).map(g=>map.get(g.toUpperCase())).join(''),y]);
   }
   return result;
  });
 }
 return [await headings('read.pdf'),await headings('print.pdf')];
})()"""

def test():
    spec=json.loads((ROOT/'examples/heading-pairs.json').read_text())
    with TemporaryDirectory() as td:
        b=Browser(Path(td))
        def export(job):
            return b.js('agents.run('+json.dumps([job,{},dict(read=True,project=True)])+')')
        try:
            b.start()
            report=export(spec)
            saved=b.js("agents.file('project.zine').then(v=>JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(v),c=>c.charCodeAt(0)))))")
            pages=saved['doc']['sides'][0]['pages']
            assert [x['valign'] for x in pages[1]['blocks']]==['middle','top','middle']
            assert pages[0]['blocks'][1]['align']=='center'
            assert all(p['blocks'][0]['align']=='left' for p in pages)
            assert export(dict(project=saved))['headingGroups']==report['headingGroups']
            for group,rows in report['headingGroups'].items():
                assert len(rows)==2 and min(r['clearance'] for r in rows)>2
                print(group,[(r['text'],round(r['baseline'],3)) for r in rows])
            reader,sheets=b.js(inspect)
            assert len(reader)==9 and len(sheets)==2
            for i,p in enumerate(spec['pages']+[spec['back']]):
                words=''.join(x['text'] for x in p['blocks'] if x['type']=='heading')
                baseline=[13.230]+[12.857]*7+[18.694]
                for runs in (reader[i],sheets[int(i==8)]):
                    actual=''.join(t for t,y in runs if abs((148.5 if i==8 else 74.25)-y-baseline[i])<.002)
                    assert words.replace(' ','') in actual.replace(' ',''),(i,words,runs)
            assert sorted(sum(reader[:8],[]))==sorted(sheets[0]) and reader[8]==sheets[1]
            # Without a group, preserve the editor's original digit metrics.
            unlinked=json.loads(json.dumps(saved))
            doc=unlinked['doc']
            for page in [doc['sides'][0]['pages'][7],doc['sides'][1]['poster']]:
                for block in page['blocks']:block.pop('headingGroup',None)
            export(dict(project=unlinked))
            original,_=b.js(inspect)
            for index,height,expected in [(7,74.25,12.047),(8,148.5,17.780)]:
                assert any(abs(height-y-expected)<.002 for t,y in original[index] if '0' in t)
            for props,error in [(dict(text=''), 'missing or incomplete'),(dict(y=1),'baseline mismatch'),
                                (dict(text='00 / 07 '*20),'overflow')]:
                job=dict(project=saved,actions=[dict(op='set',side=1,page=1,index=1,props=props)])
                try:export(job)
                except RuntimeError as exc:
                    assert error in str(exc),str(exc)
                else:raise AssertionError(props)
            print('PASS paired headings, PDF runs, missing, shifted and overflowing rows')
        finally:b.close()

if __name__=='__main__':test()
