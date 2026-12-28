"""Reopen Near / Far, inspect both PDF exports and verify independent edits."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import fitz

root = Path(__file__).resolve().parents[1]
tmp = tempfile.TemporaryDirectory()
a, b, edited = [Path(tmp.name)/name for name in ('first','second','edited')]

def export(source, target):
    subprocess.run([sys.executable, '-B', str(root/'scripts/browser.py'),
                    str(source), str(target), '--project', '--read'], check=True)

export(root/'examples/unit.json', a)
export(a/'project.zine', b)
def panels(folder):
 return json.loads((folder/'project.zine').read_text())['doc']['sides'][0]['pages'][3:5]
assert panels(a)==panels(b)
for i,(page,key,hexcode) in enumerate(zip(panels(b),['ink','accent'],['142F43','982C22'])):
 blocks=page['blocks']
 assert [x['type'] for x in blocks]==['heading','text','image','table']
 assert [x.get('ex') for x in blocks]==[{'b':True},None,{'t':True,'b':True},None]
 assert all(x['color']==key for x in blocks)
 rgb=bytes.fromhex(hexcode)
 contrast=1.05/(.05+sum(w*((v/255+.055)/1.055)**2.4 for v,w in zip(rgb,[.2126,.7152,.0722])))
 assert contrast>=4.5
 for f in ['read','print']:
  doc=fitz.open(b/(f+'.pdf'))
  p=doc[3+i if f=='read' else 0]
  rects=[d['rect'] for d in p.get_drawings() if d['fill'] and bytes(round(v*255) for v in d['fill'])==rgb]
  head,body,l,r=rects
  assert abs(l.y0-r.y0)<.001 and abs(min(l.x1,r.x1)-max(l.x0,r.x0))<.001
  im,=[x for x in p.get_image_info(xrefs=True) if abs(x['bbox'][0]-head.x0)<.001]
  pix=fitz.Pixmap(doc,im['xref'])
  assert set(pix.color_count(colors=True))=={rgb,bytes(3)}

  header=fitz.Rect(min(l.x0,r.x0),l.y0,max(l.x1,r.x1),l.y1)
  stack=sorted([head,body,fitz.Rect(im['bbox']),header],key=lambda x:x.y0)
  for x in stack:
   assert abs(x.x0-head.x0)<.001 and abs(x.x1-head.x1)<.001
  delta=[(x.y1-y.y0)*25.4/72 for x,y in zip(stack,stack[1:])]
  assert max(map(abs,delta))<.0001
  txt=' '.join(p.get_text().split())
  for s in [blocks[0]['text'],blocks[1]['text']]+sum(blocks[3]['cells'],[]):
   assert ' '.join(s.split()) in txt,s
  print(key,f,round(contrast,2),'joint deltas mm',delta)


project = json.loads((b/'project.zine').read_text())
front, reverse = project['doc']['sides']
assert not front.get('spreadBg') and not any(p.get('bg') for p in front['pages'])
assert not reverse['poster'].get('bg')
poster = reverse['poster']['blocks']
assert [x['type'] for x in poster] == ['heading','imagecap','imagecap','text','table']
for name in ('print','read'):
    with fitz.open(b/(name+'.pdf')) as pdf:
        assert len(pdf) == (2 if name=='print' else 9)
        page = pdf[-1]
        assert len(page.get_image_info()) == 2
        for label in [poster[i]['caption'] for i in (1,2)] + sum(poster[4]['cells'],[]):
            assert label in page.get_text(), label
        for x,y,right,bottom,*_ in page.get_text('words'):
            for crease in (74.25,148.5,222.75):
                assert right*25.4/72 < crease-2 or x*25.4/72 > crease+2
poster[1]['caption']='Stalls'
poster[4]['cells'][2][2]='Beat'
for page in project['doc']['sides'][0]['pages'][3:5]:
    heading, note, photo, table = page['blocks']
    heading['text'] = 'New heading'
    note['text'] = 'New note'
    photo['zoom'] = 1.2
    table['cells'][1][1] = 'New frame'
source = b/'edit.zine'
source.write_text(json.dumps(project))
export(source, edited)
with fitz.open(edited/'read.pdf') as proof:
    for index, page in enumerate(panels(edited), 3):
        assert page['blocks'][2]['zoom'] == 1.2
        assert all(s in proof[index].get_text() for s in ('New heading','New note','New frame'))
for name in ('read','print'):
    with fitz.open(edited/(name+'.pdf')) as pdf:
        assert all(t in pdf[-1].get_text() for t in ('Stalls','Beat'))
tmp.cleanup()
print('Near / Far passed')
