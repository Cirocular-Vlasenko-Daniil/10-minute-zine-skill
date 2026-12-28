"""Check actual A4 imposition and reading order with PyMuPDF."""
import json, sys, tempfile
from pathlib import Path
import fitz

root = Path(__file__).resolve().parents[1]
tmp = tempfile.TemporaryDirectory()
out = Path(sys.argv[1]) if len(sys.argv)>1 else Path(tmp.name)/'proof'
out.mkdir()
mm = 72/25.4

def heading(label):
    return dict(type='heading', x=0, y=0, w=3, h=1, size='M', text=label)

def panels(side):
    return [dict(blocks=[heading(side+str(i))]) for i in range(1,9)]

def mark(page,label,sign=1):
    line, = [line for b in page.get_text('dict')['blocks'] for line in b.get('lines',[])
             if ''.join(s['text'] for s in line['spans']).strip()==label]
    assert line['dir']==(sign,0), (label,line)
    box = fitz.Rect(line['bbox'])
    assert page.rect.contains(box)
    return box


def check(shape,mode):
    path = out/(shape+'-'+mode)
    print(path.name,flush=True)
    spec = dict(title='Two walks',format='A4',shape=shape,pages=panels('A'))
    if mode=='zine':
        spec['back']=dict(type='zine',pages=panels('B'))
    elif mode!='blank':
        spec['back']=dict(type='poster',orient=mode,grid=[3,6],blocks=[
            heading('ROUTE'),dict(heading('FINISH'),y=5)])
    job = path.with_suffix('.json')
    job.write_text(json.dumps(spec,indent=2))
    run(job,path,{'read':True,'project':True})
    doc=json.loads((path/'project.zine').read_text())['doc']
    assert doc['shape']==shape
    with fitz.open(path/'print.pdf') as sheet, fitz.open(path/'read.pdf') as read:
        assert len(sheet)==(1 if mode=='blank' else 2)
        assert len(read)==dict(blank=8,zine=16).get(mode,9)
        h=74.25 if shape=='square' else 105

        for si,page in enumerate(sheet):
            poster=si==1 and mode!='zine'
            w,H=(210,297) if poster and mode=='portrait' else (297,210)
            assert abs(page.rect.width/mm-w)<.01 and abs(page.rect.height/mm-H)<.01
            assert page.rotation==0
            if poster:
                assert doc['sides'][1]['type']=='poster'
                area=2*h if shape=='square' else H
                assert abs(read[8].rect.height/mm-area)<.01
                for p in (page,read[8]):
                    assert mark(p,'ROUTE').y1/mm<area/3
                    end=mark(p,'FINISH')
                    assert 2*area/3<end.y0/mm<end.y1/mm<area
                continue
            assert doc['sides'][si]['type']=='zine'
            for j,n in enumerate([5,4,3,2,6,7,8,1]):
                label='AB'[si]+str(n)
                r=read[8*si+n-1]
                assert abs(r.rect.height/mm-h)<.01 and abs(r.rect.width/mm-74.25)<.01
                src=mark(r,label)
                actual=mark(page,label,-1 if j<4 else 1)
                if j<4:
                    src=fitz.Rect(r.rect.width-src.x1,r.rect.height-src.y1,
                                  r.rect.width-src.x0,r.rect.height-src.y0)
                x,y=(j%4)*74.25*mm,(j//4)*h*mm
                expected=src+(x,y,x,y)
                assert max(abs(a-b) for a,b in zip(actual,expected))<.03,(label,actual,expected)
        print('PASS',len(sheet),len(read),flush=True)

from browser import run
for shape in ('classic','square'):
    for mode in ('landscape','zine','blank'):
        check(shape,mode)
check('classic','portrait')
