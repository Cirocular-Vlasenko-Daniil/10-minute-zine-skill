"""Compare local PDF exports with the pinned site's original PDF module."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import browser

# The isolated browser still uses its offline bootstrap and analytics stub.
# Only the exporter changes. No site URL is opened.
def compare():
    with TemporaryDirectory(dir=browser.ROOT) as folder:
        scratch=Path(folder)
        project=scratch/'job'
        browser.run(browser.ROOT/'examples/studio.json',project,dict(project=True,read=True))
        source=json.loads((project/'project.zine').read_text())
        original=browser.resource
        def site(path):
            if path=='js/pdf.js':
                return (browser.EDITOR/path).read_bytes()
            return original(path)
        for mode,resource,expected in [('site-snapshot',site,0),('bundled',original,1)]:
            browser.resource=resource
            b=browser.Browser(scratch/mode)
            try:
                b.start()
                b.js('window.fixture='+json.dumps(source)+';true')
                result=b.js("""(async()=>{
                    const sleep=()=>new Promise(resolve=>setTimeout(resolve,30));
                    const query=s=>document.querySelector(s);
                    const wait=async fn=>{
                      for(let i=0;i<500;i++){if(fn())return;await sleep()}
                      throw Error('Timed out while exporting');
                    };
                    const input=query('#fileZine'),transfer=new DataTransfer();
                    transfer.items.add(new File([JSON.stringify(fixture)],'proof.zine'));
                    input.files=transfer.files;
                    input.dispatchEvent(new Event('change',{bubbles:true}));
                    await wait(()=>agents.summary().title===fixture.doc.title);
                    const captured=[];
                    HTMLAnchorElement.prototype.click=function(){
                      captured.push(fetch(this.href).then(r=>r.arrayBuffer()));
                    };
                    query('[data-act="save"]').click();
                    await wait(()=>captured.length===1);
                    const saved=JSON.parse(new TextDecoder().decode(await captured[0]));
                    const key=PDFLib.PDFName.of;
                    const counts=[];
                    for(const mode of ['home','press']){
                      query('#exportBtn').click();
                      query('#modal [name="mode"][value="'+mode+'"]').click();
                      query('#modal [data-go]').click();
                      await wait(()=>captured.length===2+counts.length);
                      const pdf=await PDFLib.PDFDocument.load(await captured.at(-1));
                      const links=pdf.getPages().flatMap(p=>p.node.Annots()?.asArray().map(a=>pdf.context.lookup(a))||[]);
                      counts.push(links.map(a=>a.lookup(key('A')).lookup(key('URI')).decodeText()));
                      await wait(()=>query('#modal').hidden);
                    }
                    return {id:saved.doc.agentsCreditId,links:counts};
                })()""")
                print(mode,result,flush=True)
                assert result['id']==source['doc']['agentsCreditId']
                assert result['links']==[['https://10minutezine.com/']*expected]*2
                assert not b.errors,b.errors
            finally:
                browser.resource=original
                b.close()
if __name__=='__main__':compare()
