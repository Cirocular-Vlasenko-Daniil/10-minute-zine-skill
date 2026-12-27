"""Run the pinned editor in a fresh Chromium profile via a private CDP pipe."""
import argparse, base64, json, os, re, select, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
EDITOR = ROOT / 'editor'
ORIGIN = 'http://zine.invalid'
VENDOR = {'pdf-lib.min.js':'pdf.cjs','fontkit.umd.min.js':'fontkit.cjs','qrcode.js':'qr.cjs'}
MIME = {'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json',
        '.zine':'application/json','.ttf':'font/ttf'}
def resource(path):
    if not re.fullmatch(r'(editor\.html|(?:css|js|vendor|fonts|samples)/[\w.-]+)',path):
        raise ValueError('Blocked resource '+path)
    p = EDITOR / path
    if path.startswith('vendor/') and not p.is_file():
        p = ROOT/'vendor'/VENDOR[p.name]
    if path.startswith('fonts/') and not p.is_file():
        p = ROOT/'fonts'/p.name
    data = p.read_bytes()
    if path=='editor.html':
        data = re.sub(rb'<link rel="(icon|apple-touch-icon|manifest|canonical)"[^>]*>',b'',data)
    if path=='js/layout.js':
        # Adapt only the heading branch of the pinned renderer.
        code=data.decode()
        start=code.index("case 'heading': {")
        end=code.index("case 'text': {",start)
        part=code[start:end]
        for old,new in [
            ('const caps = ',r"""const numeric = b.headingGroup && /[0-9]/.test(b.text) && /^[0-9 /.:–—-]+$/.test(b.text);
      const room = (h - capHeight(hk()) * st.size) / 2;
      const padY = numeric && b.knock ? Math.min(pad, Math.max(g * .25, room)) : pad;
      const caps = numeric || """),
            ('h - 2 * pad','h - 2 * padY'),
            ('r.height, w, h, pad)', 'r.height, w, h, padY)'),
            ('shift(it, pad, 0)', 'shift(b.headingGroup ? {...it, headingId:b.id} : it, pad, 0)')]:
            if old not in part:
                raise RuntimeError('Unexpected heading layout')
            part=part.replace(old,new)
        code=code[:start]+part+code[end:]
        hook="by.items.forEach((it) => items.push(shift(it, tx, dy)));"
        if code.count(hook)!=1:
            raise RuntimeError('Unexpected quote attribution layout')
        data=code.replace(hook, "if (by.overflow) r.overflow = true;\n        "+hook).encode()
    if path=='js/palette.js':
        if b'const SCHEMES' not in data or b'Math.random()' not in data:
            raise RuntimeError('Unexpected editor palette module')
        data=data.replace(b'Math.random()',b'agentsRandom()')+b'\n'+(ROOT/'scripts/palettes.js').read_bytes()
    if path=='js/main.js':
        code = re.sub(r"import .*? from './analytics.js[^']*';",'const initAnalytics=()=>{},track=()=>{};',data.decode())
        code = code.replace('await loadSample();\n  }\n  //', 'await loadDoc(M.blankDoc()); commit();\n  }\n  //')
        code=code.replace('import { randomPalette }','import { randomPalette, listPalettes }')
        hook='function applyGrid(pi, cols, rows) {'
        if code.count(hook)!=1:raise RuntimeError('Unexpected grid handler revision')
        code=code.replace(hook,hook+'\n  if (!agentsGridFits(pi,cols,rows)) return false;')
        data = code.encode()+b'\n'+(ROOT/'scripts/bridge.js').read_bytes()
    if path=='js/pdf.js':
        code = data.decode().replace("pdf.setCreator('10 minute zine')","pdf.setCreator('10 Minute Zine for Agents')")
        code = code.replace('const { items } = pageDL','const { items, info } = pageDL')
        code = code.replace('for (const sheet of sheets)', '''if (o.reader) sheets = Array.from({length:pageCount(doc,si)},(_,pi)=>({
          size:[sf.w,sf.h], slots:[{pi,x:0,y:0,rot:0}]}));
        for (const sheet of sheets)''')
        code = code.replace('await draw(items);', '''const marked=doc.agentsCreditId;
        const creditId=o.creditId||marked;
        const leaf=side.type==='poster'?side.poster:side.pages[s.pi];
        const credit=creditId&&si===0&&s.pi===pageCount(doc,si)-1&&
          leaf.blocks.find(b=>b.id===creditId&&b.type==='text'&&b.text==='made in 10minutezine.com');
        if(credit){
          const box=info[creditId]?.box;
          if(!box)throw Error('Missing credit box');
          const x=x0+(s.rot?sf.w-box.x-box.w:box.x);
          const y=y0+(s.rot?box.y:H-box.y-box.h);
          page.node.addAnnot(pdf.context.register(pdf.context.obj({
            Type:'Annot', Subtype:'Link', Border:[0,0,0],
            Rect:[x*K,y*K,(x+box.w)*K,(y+box.h)*K],
            A:{S:'URI',URI:PDFLib.PDFString.of('https://10minutezine.com/')}
          })));
        }
        await draw(items);''')
        if 'const box=info[creditId]' not in code or 'if (o.reader)' not in code:
            raise RuntimeError('Unexpected PDF module revision')
        data = code.encode()
    return data

class Browser:
    def __init__(self, profile):
        chrome = os.getenv('CHROME') or shutil.which('chromium') or shutil.which('google-chrome') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        if not Path(chrome).is_file():
            raise RuntimeError('Set CHROME to your Chrome or Chromium executable')
        reader,self.writer = os.pipe()
        self.reader,writer = os.pipe()
        # Move inherited descriptors in the child before exec. No debugging port.
        setup = 'import os,sys; a,b=map(int,sys.argv[1:3]); os.dup2(a,3,inheritable=True); os.dup2(b,4,inheritable=True); os.execv(sys.argv[3],sys.argv[3:])'
        self.proc = subprocess.Popen([sys.executable,'-c',setup,str(reader),str(writer),chrome,
            '--headless=new','--remote-debugging-pipe','--user-data-dir='+str(profile),
            '--disable-background-networking','--disable-sync','--disable-component-update',
            '--disable-default-apps','--no-first-run','--no-default-browser-check','--disable-extensions',
            '--disable-breakpad','--metrics-recording-only','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND',
            '--window-size=1440,1024','about:blank'],pass_fds=(reader,writer),stderr=subprocess.DEVNULL)
        os.close(reader);os.close(writer)
        self.pending=bytearray()
        self.seq=0
        self.session=None
        self.errors=[]

    def send(self,method,params):
        self.seq+=1
        m=dict(id=self.seq,method=method,params=params)
        if self.session:m['sessionId']=self.session
        payload=memoryview(json.dumps(m).encode()+b'\0')
        while payload:payload=payload[os.write(self.writer,payload):]
        return self.seq
    def handle(self,event):
        p=event.get('params',{})
        if event.get('method')=='Runtime.exceptionThrown':
            self.errors.append(str(p['exceptionDetails'].get('exception',{}).get('description','Script error'))[:600])
        if event.get('method')!='Fetch.requestPaused':return
        url=p['request']['url']
        path=urlsplit(url).path.lstrip('/')
        try:
            if not url.startswith(ORIGIN+'/') or p['request']['method']!='GET':raise ValueError('Blocked request')
            body=resource(path) if path!='favicon.ico' else b''
            headers=[dict(name='Content-Type',value=MIME.get(Path(path).suffix,'application/octet-stream')),
                     dict(name='Content-Security-Policy',value="default-src 'self'; script-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; font-src 'self' blob: data:; connect-src 'self' blob: data:; object-src 'none'; form-action 'none'; base-uri 'none'")]
            self.send('Fetch.fulfillRequest',dict(requestId=p['requestId'],responseCode=200,responseHeaders=headers,body=base64.b64encode(body).decode()))
        except Exception as exc:
            self.errors.append(str(exc)+' '+url[:100])
            self.send('Fetch.failRequest',dict(requestId=p['requestId'],errorReason='BlockedByClient'))
    def call(self,method,**params):
        seq=self.send(method,params)
        deadline=time.monotonic()+100
        while True:
            while b'\0' not in self.pending:
                if not select.select([self.reader],[],[],max(0,deadline-time.monotonic()))[0]:
                    raise TimeoutError(method+str(self.errors[:2]))
                chunk=os.read(self.reader,262144)
                if not chunk:raise RuntimeError('Chrome closed the pipe')
                self.pending.extend(chunk)
            msg,self.pending=self.pending.split(b'\0',1)
            event=json.loads(msg)
            if event.get('id')==seq:
                if 'error' in event:raise RuntimeError(event['error'])
                return event['result']
            self.handle(event)
    def js(self,expression):
        reply=self.call('Runtime.evaluate',expression=expression,awaitPromise=True,returnByValue=True)
        if 'exceptionDetails' in reply:
            detail=reply['exceptionDetails']
            raise RuntimeError(detail.get('exception',{}).get('description',detail['text']))
        return reply['result'].get('value')
    def start(self,touch=False,edition=None):
        self.session=None
        self.call('Browser.setDownloadBehavior',behavior='deny')
        target=self.call('Target.createTarget',url='about:blank')['targetId']
        self.session=self.call('Target.attachToTarget',targetId=target,flatten=True)['sessionId']
        self.call('Fetch.enable',patterns=[{'urlPattern':'http://*'},{'urlPattern':'https://*'}])
        if touch:
            self.call('Emulation.setDeviceMetricsOverride',width=390,height=844,deviceScaleFactor=1,mobile=True)
            self.call('Emulation.setTouchEmulationEnabled',enabled=True)
        self.call('Runtime.enable')
        self.call('Page.navigate',url=ORIGIN+'/editor.html?nostart'+('&edition=guide' if edition=='guide' else ''))
        for _ in range(200):
            if self.js('Boolean(window.agents?.ready())'):return
            if self.errors:break
            time.sleep(.05)
        raise RuntimeError('Editor failed to start '+str(self.errors[:4])+str(self.js('document.body?.innerText.slice(-250)')))
    def close(self):
        os.close(self.writer);os.close(self.reader)
        try:self.proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            self.proc.terminate();self.proc.wait(timeout=5)

def run(job,out,options):
    if out.exists():raise FileExistsError(out)
    spec=json.loads(job.read_text(encoding='utf-8'))
    if not isinstance(spec,dict):raise ValueError('Expected a JSON object')
    if spec.get('format')=='list-zine':
        spec={'project':spec}
    if isinstance(spec.get('project'),str):
        project=(job.parent/spec['project']).resolve()
        if not project.is_relative_to(job.parent.resolve()):
            raise ValueError('Referenced project must stay under the job folder')
        spec['project']=json.loads(project.read_text(encoding='utf-8'))
    uploads={}
    for alias,name in spec.pop('images',{}).items():
        if name in ('sample:market','sample:hills'):
            key='ayc4j9n8x' if name=='sample:market' else 'a1sq2s6gz'
            sample=json.loads((EDITOR/'samples/en.zine').read_text(encoding='utf-8'))
            uploads[alias]=sample['assets'][key]['src'].split(',',1)[1]
            continue
        src=(job.parent/name).resolve()
        if not src.is_relative_to(job.parent.resolve()) or src.suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):
            raise ValueError('Images must be local PNG, JPEG or WebP files under the job folder')
        uploads[alias]=base64.b64encode(src.read_bytes()).decode()
    with tempfile.TemporaryDirectory(prefix='zine-browser-') as profile:
        browser=Browser(profile)
        try:
            browser.start(options.get('touch',False),spec.get('edition'))
            report=browser.js('agents.run('+json.dumps([spec,uploads,options])+')')
            if browser.errors:raise RuntimeError(browser.errors[:3])
            data={}
            for name in report['files']:
                if name not in ('print.pdf','reverse.pdf','read.pdf','press.pdf','project.zine','pages.zip','editor.pdf','editor.zine'):
                    raise ValueError(name)
                data[name]=base64.b64decode(browser.js('agents.file('+json.dumps(name)+')'))
            if options.get('preview'):
                data['preview.png']=base64.b64decode(browser.call('Page.captureScreenshot',format='png')['data'])
            if options.get('proof'):
                before=browser.js('agents.summary()')
                browser.start(options.get('touch',False),spec.get('edition'))
                if browser.js('agents.summary()')!=before:raise RuntimeError('Autosave resume mismatch')
                report['proof']['resume']=True
            if browser.errors:raise RuntimeError(browser.errors[:3])
        finally:browser.close()
    out.mkdir()
    for name,body in data.items():
        with (out/name).open('xb') as f:f.write(body)
    print(json.dumps(report,ensure_ascii=False))
    return report

def font_pairs():
    import csv
    manifest=json.loads((EDITOR/'fonts/fonts.json').read_text(encoding='utf-8'))
    names={f['id']:f['name'] for f in manifest}
    with (ROOT/'docs/font-pairs.csv').open(encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        row['families']=[names[row[k]] for k in ('heading','body')]
    return rows

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--font-pairs',action='store_true',help='List tested heading and body pairs')
    parser.add_argument('--palettes',action='store_true',help='List editor palettes, IDs and contrast ratios')
    parser.add_argument('--seed',type=int,help='Unsigned 32-bit palette seed, default 1')
    parser.add_argument('job',type=Path,nargs='?')
    parser.add_argument('out',type=Path,nargs='?')
    for key in ['read','project','press','proof','preview','touch','reverse']:
        parser.add_argument('--'+key,action='store_true')
    parser.add_argument('--png',type=int,choices=[540,1080,1600,2160])
    arguments=vars(parser.parse_args())
    if arguments.pop('font_pairs'):
        if any(arguments.values()) or arguments['seed'] is not None:parser.error('Use --font-pairs alone')
        print(json.dumps(font_pairs(),ensure_ascii=False,indent=2))
        sys.exit(0)
    listing=arguments.pop('palettes')
    seed=arguments.pop('seed')
    if listing:
        if any(arguments.values()):parser.error('Use --palettes alone or with --seed')
        with tempfile.TemporaryDirectory() as profile:
            browser=Browser(profile)
            try:
                browser.start()
                print(json.dumps(browser.js('agents.palettes('+str(1 if seed is None else seed)+')'),ensure_ascii=False,indent=2))
            finally:browser.close()
        sys.exit(0)
    if seed is not None or not arguments['job'] or not arguments['out']:
        parser.error('Provide job and out, or use --palettes [--seed N]')
    try:run(arguments.pop('job'),arguments.pop('out'),arguments)
    except Exception as error:sys.exit(str(error))
