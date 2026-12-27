"""Exercise both knockout modes at three positions, edits and reopening."""
import base64,json
from pathlib import Path
from tempfile import TemporaryDirectory
from browser import Browser

def test():
    with TemporaryDirectory() as folder:
        b=Browser(Path(folder)/'profile')
        try:
            b.start()
            def export(job):
                report=b.js('agents.run('+json.dumps([job,{},dict(read=True,project=True)])+')')
                assert report['print.pdf']==1 and report['read.pdf']==8
                return json.loads(base64.b64decode(b.js("agents.file('project.zine')")))
            def block(kind='text',**opts):
                return dict(type=kind,text='DAWN',h=2,w=3,**opts)
            for mode in ('fill','fit'):
                pages=[dict(blocks=[block('heading',y=y,knock=mode,align=a)]) for y,a in
                       [(0,'left'),(2,'center'),(4,'right')]]
                pages+=[dict(blocks=[block('quote',knock=mode)]),
                        dict(blocks=[block(valign='top',knock=mode),block(y=2,valign='bottom',knock=mode)]),
                        dict(blocks=[block(valign='top')]),dict(blocks=[block(align='center',valign='top')]),{}]
                actions=[dict(op='set',page=6,props=dict(knock=mode)),
                         dict(op='add',page=6,type='text',props=dict(knock=mode,y=2,h=2)),
                         dict(op='control',page=7,index=0,selector='[data-set-knock="'+mode+'"]')]
                saved=export(dict(pages=pages,actions=actions))
                p=saved['doc']['sides'][0]['pages']
                for i,a in enumerate(['left','center','right']):
                    x=p[i]['blocks'][0]
                    assert (x['y'],x['align'],x['valign'])==(i*2,a,'middle')
                for i in (3,5,6):
                    assert all(x['knock']==mode and x['valign']=='middle' for x in p[i]['blocks'])
                assert [x['valign'] for x in p[4]['blocks']]==['top','bottom']
                del p[0]['blocks'][0]['valign']
                reopened=export(dict(project=saved))['doc']['sides'][0]['pages']
                assert reopened[0]['blocks'][0].get('valign','top')=='top'
                assert reopened[2]['blocks'][0]['valign']=='middle'
                print(mode,'PASS')
            assert not b.errors,b.errors
        finally:b.close()

if __name__=='__main__':test()
