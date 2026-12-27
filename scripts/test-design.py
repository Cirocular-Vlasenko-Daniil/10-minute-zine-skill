"""Check the palette catalog and inspect the editable spread and exported sides."""
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from browser import Browser,ROOT,run

def test():
    with TemporaryDirectory() as folder:
        tmp=Path(folder)
        b=Browser(tmp/'profile')
        try:
            b.start()
            choices=b.js('agents.palettes(13)')
            assert len(choices)==6 and choices==b.js('agents.palettes(13)')
            assert choices!=b.js('agents.palettes(0)')
            for p in choices:
                assert min(p['ratios'][k] for k in ('ink','meta'))>=4.5 and p['ratios']['accent']>=3
            def job(selection):
                data=dict(pages=[{} for _ in range(8)],palette=selection)
                return b.js('agents.run('+json.dumps([data,{},{}])+')')
            for bad in [{'id':0},{'name':'unknown'},{'id':1,'seed':-1},{'id':1,'name':'x'}]:
                try:job(bad)
                except RuntimeError as e:assert 'palette' in str(e)
                else:raise AssertionError(bad)
            try:b.js('agents.run('+json.dumps([dict(pages=[{} for _ in range(8)],spreadGrid={'2':True}),{},{}])+')')
            except RuntimeError as e:assert 'left page index' in str(e)
            else:raise AssertionError('Invalid spread accepted')
            chosen=choices[4]
            assert job(dict(name=chosen['name'],seed=13))['basePalette']==chosen
            assert not b.errors,b.errors
        finally:b.close()
        out=tmp/'result'
        report=run(ROOT/'examples/tide.json',out,dict(read=True,project=True,press=True,png=540))
        assert report['basePalette']==chosen
        assert report['read.pdf']==9 and report['print.pdf']==2
        doc=json.loads((out/'project.zine').read_text())['doc']
        assert doc['paper']==chosen['paper']
        for k in ('ink','accent'):assert doc['colors'][k]==chosen[k]
        assert doc['colors']['meta']=='#49362f'
        a,b=doc['sides']
        assert a['joinCovers'] and a['spreadBg']['7']['asset']==a['pages'][5]['bg']['asset']
        assert a['spreadGrid']['3'] and a['pages'][3]['blocks'][1]['w']==6
        assert a['pages'][2]['blocks'][0]['rot']==90
        assert b['poster']['orient']=='portrait'
        probe=Browser(tmp/'contrast')
        try:
            probe.start()
            project=json.loads((out/'project.zine').read_text())
            probe.js('agents.run('+json.dumps([dict(project=project),{},dict(project=True)])+')')
            checks=probe.js("""(async()=>{
              const {pageCanvas}=await import('./js/raster.js?v=407f23c4');
              const {doc}=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(await agents.file('project.zine')),c=>c.charCodeAt(0))));
              const light=rgb=>[.2126,.7152,.0722].reduce((v,k,i)=>{
                const x=rgb[i]/255;
                return v+k*(x<=.04045?x/12.92:((x+.055)/1.055)**2.4);
              },.05);
              const ink=light(doc.colors.meta.slice(1).match(/../g).map(h=>parseInt(h,16)));
              return [740,1480].map(width=>{
                function pixels(color){
                  const d=structuredClone(doc);
                  if(color)d.colors.meta=color;
                  else d.hf.footer.on=false;
                  const c=pageCanvas(d,0,5,width);
                  return c.getContext('2d').getImageData(0,0,c.width,c.height).data;
                }
                const black=pixels('#000000'),white=pixels('#ffffff'),bg=pixels(null);
                let count=0,min=Infinity;
                for(let j=0;j<bg.length;j+=4){
                  if(white[j]-black[j]<=128||j/4%width<=.75*width||j/4/width<=1.30*width)continue;
                  min=Math.min(min,light(bg.subarray(j,j+3))/ink);
                  count++;
                }
                return [width,count,min];
              });
            })()""")
            for width,count,ratio in checks:
                assert count>100 and ratio>=4.5,(width,count,ratio)
            print('Tide footer contrast',checks)
        finally:probe.close()
        print('Design checks passed')

if __name__=='__main__':test()
