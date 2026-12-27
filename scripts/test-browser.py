"""Exercise editor workflows in an isolated Chrome profile."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from browser import Browser,ROOT,run
from zipfile import ZipFile

def media(tmp):
    import zlib,struct
    def pack(n):return struct.pack('>I',n)
    def chunk(name,body):return pack(len(body))+name+body+pack(zlib.crc32(name+body))
    raw=(b'\0'+b'\x99\x99\x30\xff'*2000+b'\xfe\x30\x68\x00'*2000)*2000
    image=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack(4000)+pack(2000)+bytes([8,6,0,0,0]))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
    (tmp/'large.png').write_bytes(image)
    (tmp/'signal.png').write_bytes((ROOT/'examples/signal.png').read_bytes())
    job=json.loads((ROOT/'examples/studio.json').read_text())
    job['images']['large']='large.png'
    job['pages'][1]['bg']=dict(asset='card',filter='gray',zoom=1.2,px=.1,py=.7,blur=2,fade=.65,blend='multiply',invert=True,rot=90)
    job['spreadBg']={'3':dict(asset='card',filter='color',zoom=1,px=.5,py=.5,fade=.8,blur=1)}
    job['pages'][6]['blocks'][1].update(qrsize=.2,qrver=7,qrmode='full',qrx='center',qry='top',qrzoom=1.2)
    job['actions']=[
        dict(op='native',page=1,index=1,name='rmImg'),
        dict(op='replace',page=1,index=1,asset='large'),
        dict(op='native',page=1,index=1,name='fitImg'),
        dict(op='native',page=3,index=1,name='rotImg'),
        dict(op='native',page=2,name='fitBg'),
        dict(op='native',page=2,name='rotBg'),
        dict(op='set',page=6,index=0,props=dict(zoom=1.5,px=1,grain=.2,invert=True)),
        dict(op='inline',page=3,index=0,key='by',value='A gardener'),
        dict(op='control',page=1,index=1,selector='button[data-ex="t"]'),
    ]
    path=tmp/'media.json'
    path.write_text(json.dumps(job))
    report=run(path,tmp/'media',dict(project=True,read=True,preview=True))
    assert [3000,1500,'data:image/png'] in report['images']
    assert [720,360,'data:image/jpeg'] in report['images']
    assert len(report['dpi'])>=6
    saved=json.loads((tmp/'media/project.zine').read_text())
    pages=saved['doc']['sides'][0]['pages']
    assert pages[2]['blocks'][0]['by']=='A gardener'
    assert pages[2]['blocks'][1]['rot']==180
    assert pages[0]['blocks'][1]['zoom']<1
    assert pages[0]['blocks'][1]['ex']['t']
    job['pages'][6]['blocks'][1]['qrmode']='center'
    job['actions']=[dict(op='view',page=6,index=0)]
    job['sides']=[True,False]
    path.write_text(json.dumps(job))
    mobile=run(path,tmp/'phone',dict(touch=True,preview=True,read=True,reverse=True))
    assert round(mobile['reverse']['width'])==842 and round(mobile['reverse']['height'])==595
    assert mobile['touch'] and mobile['read.pdf']==8

def matrix(tmp):
    b=Browser(tmp/'matrix-profile')
    try:
        b.start()
        def test(name,spec,expect,options=None):
            print(name,flush=True)
            try:
                result=b.js('agents.run('+json.dumps([spec,{},options or dict(read=True)])+')')
            except RuntimeError as exc:
                if isinstance(expect,str) and expect in str(exc):return
                raise
            assert not isinstance(expect,str),name
            assert (result['print.pdf'],result['read.pdf'])==expect,(name,result)
            assert not b.errors,b.errors
            return result
        def pages(n=8):
            return [{'blocks':[{'type':'text','w':2,'h':1,'text':str(i+1)}]} for i in range(n)]
        for size,imposed in zip(['A4','A5','A6','A7','HL','QL'],[4,4,2,2,4,2]):
            test(size,dict(booklet=size,count=8,stock=100,pages=pages()),(imposed,8))
        test('64 pages',dict(booklet='A5',count=64,pages=pages(64)),(32,64))
        test('square poster',dict(shape='square',pages=pages(),back={'type':'poster'}),(2,9))
        test('second zine',dict(format='Letter',pages=pages(),back={'type':'zine','pages':pages()}),(2,16))
        test('A3',dict(format='A3',pages=pages(),actions=[
            dict(op='join',page=2),dict(op='split',page=2),
            dict(op='set',page=4,props={'text':'Hello мир'}),
            dict(op='flow',page=5,markdown='## New section\n\nFrom **Markdown**.')]),(1,8))
        test('sample English',dict(sample=True,lang='en'),(2,9))
        test('sample Russian',dict(sample=True,lang='ru'),(2,9))
        test('palette',dict(pages=pages(),actions=[dict(op='palette'),dict(op='undo')]),(1,8))
        test('bad page option',dict(pages=[{'text':'hidden'}]+pages(7)),'Unknown page field')
        legacy={'format':'list-zine','v':1,'assets':{},'doc':{'format':'A4','sides':[{'type':'zine','pages':[
            {'blocks':[dict(id='legacy',type='vtext',rows=4,text='Old',size='body')]}]+[{'blocks':[]} for _ in range(7)]}]}}
        test('legacy migration',dict(project=legacy),(1,8),dict(read=True,project=True))
        import base64
        restored=json.loads(base64.b64decode(b.js('agents.file("project.zine")')))
        old=restored['doc']['sides'][0]['pages'][0]['blocks'][0]
        assert old['orientation']=='vertical' and old['type']=='text' and old['text']=='Old'
        # QA1. Work on independent inputs so one failed import cannot mask another.
        import copy
        bad=copy.deepcopy(legacy)
        bad['doc']['sides'][0]['pages'][0]['blocks'][0]['type']='future-block'
        test('import-unknown',dict(project=bad),'unknown block type future-block')
        ninth=copy.deepcopy(legacy)
        ninth['doc']['sides'][0]['pages'].append({'blocks':[dict(type='text',text='Ninth')]})
        test('ninth',dict(project=ninth),'unexpected page 9')
        for stock in [80,100,120,150]:
            test('stock-'+str(stock),dict(booklet='A5',pages=pages(),stock=stock,gutter=None),(4,8))
        for stock in [999,'80',False,None]:
            test('stock-invalid',dict(booklet='A5',pages=pages(),stock=stock),'Invalid stock')
        for mm in [0,0.5,20]:
            test('gutter-'+str(mm),dict(booklet='A5',pages=pages(),gutter=mm),(4,8))
        for mm in [-5,0.25,20.5,'5',True]:
            test('gutter-invalid',dict(booklet='A5',pages=pages(),gutter=mm),'Invalid gutter')
        test('gutter-action',dict(pages=pages(),actions=[dict(op='document',props=dict(gutter=-1))]),'Invalid gutter')
        test('stock-import',dict(project={**legacy,'doc':{**legacy['doc'],'stock':999}}),'Invalid stock')
        six=pages()
        six[0]['blocks']=[dict(type='divider',w=1,h=1,x=i%3,y=i//3) for i in range(6)]
        dup=[dict(op='native',name='dup',index=0)]
        test('dup-limit',dict(pages=six,actions=dup),'duplicate failed')
        test('dup-success',dict(pages=pages(),actions=dup),(1,8),dict(read=True,project=True))
        def project():
            return json.loads(base64.b64decode(b.js('agents.file("project.zine")')))
        pair=project()['doc']['sides'][0]['pages'][0]['blocks']
        assert len(pair)==2 and pair[0]['id']!=pair[1]['id']
        test('credit-white',dict(pages=pages(),paper='#000000',paperPrint=False,colors={'ink':'#ffffff'}),'low credit contrast against #ffffff')
        test('dark-filled',dict(pages=pages(),paper='#000000',paperPrint=True,colors={'ink':'#ffffff'}),(1,8))
        test('missing-image',dict(pages=pages(),actions=[dict(op='add',page=2,type='image',props=dict(asset='absent',y=1))]),'Missing asset absent')
        empty=pages()
        empty[1]['blocks'].append(dict(type='imagecap',asset=None,y=1,h=3,caption='Keep me'))
        test('blank-frame',dict(pages=empty),(1,8),dict(read=True,project=True))
        source=project()
        frame=source['doc']['sides'][0]['pages'][1]['blocks'][1]
        frame['asset']='fixture'
        test('missing-import',dict(project=source),'Missing asset fixture')
        source['assets']['fixture']=dict(w=720,h=360,src='data:image/png;base64,'+base64.b64encode((ROOT/'examples/signal.png').read_bytes()).decode())
        test('remove-valid',dict(project=source,actions=[dict(op='native',name='rmImg',page=2,index=1)]),(1,8),dict(read=True,project=True,press=True))
        cleared=project()
        saved=cleared['doc']['sides'][0]['pages'][1]['blocks'][1]
        assert saved['asset'] is None and saved['caption']=='Keep me' and not cleared['assets']
        test('reopen-frame',dict(project=cleared),(1,8))
        # QA3. Invalid geometry must never be serialized, even via a patch.
        for kind,props,reason in [
            ('quote',dict(w=1,h=3,text='Q'),'quote width'),
            ('divider',dict(h=2),'divider height'),
            ('imagecap',dict(h=1,caption='C'),'imagecap height'),
            ('qr',dict(h=5,url='https://example.org'),'qr height')]:
            spec=pages()
            spec[0]['blocks']=[dict(type=kind,**props)]
            test('bad-'+kind,dict(pages=spec),reason)
        for prop,value in [('rot',45),('rot',360),('zoom',5),('zoom',0),('px',2),('py',-1),
                           ('grain',2),('grain',.14),('grain',.26),('px','1')]:
            bad_image=dict(type='image',filter='dither',**{prop:value})
            test('bad-'+prop,dict(pages=[{'blocks':[bad_image]}]+pages(7)),prop+' must')
        test('patch-divider',dict(pages=pages(),actions=[
            dict(op='add',page=1,type='divider',props=dict(y=1)),
            dict(op='set',page=1,index=1,props=dict(h=2))]),'divider height')
        test('blank-accepted',dict(pages=[{'blocks':[dict(type='imagecap',h=2,caption='C',px=1,py=0,rot=270,zoom=3,grain=1.2)]}]+pages(7)),(1,8))
        bad_import=copy.deepcopy(legacy)
        bad_import['doc']['sides'][0]['pages'][0]['blocks'][0].update(type='divider',rows=2)
        test('bad-import-divider',dict(project=bad_import),'divider height')
        budget=pages()
        budget[1]=six[0]
        options=dict(read=True,project=True)
        change=[dict(op='grid',grid=[2,3]),dict(op='native',name='gridAll')]
        result=test('gridAll-limit',dict(pages=budget,actions=change),(1,8),options)
        assert result['skippedGrids']==[dict(side=0,page=2,kept=[3,6])]
        saved=project()['doc']['sides'][0]['pages']
        assert saved[1].get('grid',[3,6])==[3,6] and len(saved[1]['blocks'])==6
        assert all(page['grid']==[2,3] for i,page in enumerate(saved) if i!=1)
        test('grid-one-limit',dict(pages=budget,actions=[dict(op='grid',page=2,grid=[2,3])]),'Cannot remap grid')
        test('front poster',dict(lang='ru',poster={'orient':'portrait','grid':[6,8],'blocks':[]}), (1,1))
        test('booklet resize',dict(booklet='A5',count=8,gutter=5,pages=pages(),
             actions=[dict(op='length',count=12),dict(op='grid',grid=[6,12],page=2)]),(6,12))
        test('workbench',dict(pages=pages(),joinCovers=True,actions=[
            dict(op='grid',grid=[3,4]),dict(op='native',name='gridAll'),
            dict(op='grid',grid=[4,6],page=2),
            dict(op='add',type='quote',page=2,props={'y':2,'w':2,'h':2,'text':'Note'}),
            dict(op='native',name='clearPage',page=2),dict(op='undo'),
            dict(op='control',page=2,index=0,selector='textarea[data-prop="text"]',value='Inspector'),
            dict(op='move',index=1,page=2,to={'page':3,'x':0,'y':2}),
            dict(op='set',index=1,page=3,props={'w':3}),
            dict(op='native',name='dup',page=4,index=0),
            dict(op='remove',index=1,page=4),dict(op='undo'),dict(op='redo'),
            dict(op='view',view='sheet'),dict(op='view',page=4,zoom=1.25,tx=-10),
        ]),(1,8))
        styled=pages()
        styled[0]={'blocks':[dict(type='heading',text='Print',knock='fill',align='center',valign='middle',h=3,color='accent')]}
        styled[1]={'blocks':[dict(type='text',h=6,cols=2,text='**Bold** and *italic*',text2='- Leaf\n- Root',align='justify')]}
        styled[2]={'blocks':[dict(type='heading',h=6,orientation='vertical',text='Garden')]}
        styled[3]={'blocks':[dict(type='table',weights=[1,3],cells=[['ID','Label'],['1','A']],headerstyle='reverse',headeralign='center',rules='rows',rulepattern='dashed',outline='closed',lineweight='L')]}
        test('styles',dict(pages=styled,paper='#fff8dd',paperPrint=False,colors={'accent':'#006067'},
            hf=dict(footer={'right':'{nn} / {N}'},mirror=True,rule=True,skipCovers=True)),(1,8))
        test('poster grid',dict(pages=pages(),back={'type':'poster','grid':[6,8]}),(2,9))
        test('square grid',dict(shape='square',pages=pages(),actions=[dict(op='grid',grid=[5,5])]),(1,8))
        test('budget',dict(pages=[{'blocks':[dict(type='text',text='A',x=i%3,y=i//3,w=1,h=1) for i in range(7)]}]+pages(7)),'block limit')
        test('collision',dict(pages=pages(),actions=[dict(op='add',type='text',page=8,props={'y':5})]),'free last row')
        test('overflow',dict(pages=pages(),actions=[dict(op='set',page=2,props={'text':'More '*900})]),'overflow')
        test('duplicate',dict(pages=pages(),actions=[dict(op='set',page=2,props={'w':3,'h':3,'text':'made in **10minutezine.com**'})]),'duplicate credit')
        test('bad count',dict(booklet='A5',count=10,pages=pages(10)),'Invalid booklet')

        b.start(edition='guide')
        test('local guide edition',dict(edition='guide'),(2,9))
        assert b.js('agents.summary().edition')=='guide'
    finally:b.close()
    print('Browser matrix passed')

if __name__=='__main__':
    with TemporaryDirectory(dir=ROOT) as scratch:
        tmp=Path(scratch)
        matrix(tmp)
        media(tmp)
        report=run(ROOT/'examples/studio.json',tmp/'demo',dict(project=True,proof=True,read=True,press=True,png=540))
        assert report['print.pdf']==2 and report['read.pdf']==9 and report['press.pdf']==2
        assert report['proof']['annotations']==1
        assert len(report['types'])==9
        with ZipFile(tmp/'demo/pages.zip') as images:
            assert len(images.namelist())==9 and images.testzip() is None
        run(tmp/'demo/project.zine',tmp/'again',dict(read=True))
