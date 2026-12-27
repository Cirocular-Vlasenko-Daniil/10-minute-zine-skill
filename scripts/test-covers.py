"""Verify both font roles in real editor output, then export four cover studies."""
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
from browser import Browser, ROOT, EDITOR, font_pairs, run

def check():
    manifest={f['id']:f for f in json.loads((EDITOR/'fonts/fonts.json').read_text())}
    pairs={p['id']:p for p in font_pairs()}
    assert len(pairs)==4
    alphabets={'EN':'ABCDEFGHIJKLMNOPQRSTUVWXYZ','RU':'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'}
    with TemporaryDirectory() as folder:
        root=Path(folder)
        browser=Browser(root/'profile')
        try:
            browser.start()
            for key,p in pairs.items():
                assert p['fallback'] in pairs and p['fallback']!=key
                fonts={r:p[r] for r in ('heading','body')}
                bold='b' if 'b' in manifest[p['heading']]['files'] else 'r'
                expected={p['heading']+':'+bold,p['body']+':r'}
                for lang,upper in alphabets.items():
                    sample=upper+upper.lower()+'0123456789«»—.,!?'
                    pages=[]
                    for i in range(0,len(sample),14):
                        chunk=sample[i:i+14]
                        pages.append(dict(blocks=[dict(type='heading',size='M',h=3,text=chunk),
                                                  dict(type='text',y=3,h=2,text=chunk)]))
                    pages.extend({} for _ in range(8-len(pages)))
                    spec=dict(title=lang,lang=lang.lower(),fonts=fonts,pages=pages)
                    report=browser.js('agents.run('+json.dumps([spec,{},dict(read=True)])+')')
                    assert report['print.pdf']==1 and report['read.pdf']==8
                    assert expected<=set(report['fontKeys']),report
                    assert p[lang]=='PASS'
                    print(key,lang,'PASS',report['fontKeys'],flush=True)
            assert not browser.errors,browser.errors
        finally:browser.close()
        for key,p in pairs.items():
            out=root/key
            report=run(ROOT/'examples'/('cover-'+key+'.json'),out,dict(read=True,project=True,png=540))
            assert report['print.pdf']==1 and report['read.pdf']==8
            with ZipFile(out/'pages.zip') as archive:
                assert archive.testzip() is None and len(archive.namelist())==8
            doc=json.loads((out/'project.zine').read_text())['doc']
            assert all(doc['fonts'][r]==p[r] for r in ('heading','body'))
            side=doc['sides'][0]
            blocks=side['pages'][0]['blocks']
            title=next(b for b in blocks if b['type']=='heading')
            assert title['size']=='XL' and title['align']=='left' and title['x']==0
            if key=='photo':assert side['pages'][0]['bg']['asset'] and title['knock']=='fill'
            if key=='feature':assert [b['type'] for b in blocks]==['text','heading','text']
            if key=='wrap':assert side['joinCovers'] and side['spreadBg']['7']['asset']
            print(key,'cover PASS',flush=True)

if __name__=='__main__':check()
