import argparse, asyncio, base64, json, urllib.request
from pathlib import Path
import websockets

parser=argparse.ArgumentParser(description='Chrome/CDP desktop, mobile, lifecycle and provider-text checks')
parser.add_argument('--cdp-port',type=int,default=9227)
parser.add_argument('--url',default='http://127.0.0.1:4173/bored-ape-watch-club/')
args=parser.parse_args()
OUT = Path('.impeccable/review')
OUT.mkdir(parents=True,exist_ok=True)
async def main():
    tabs=json.load(urllib.request.urlopen(f'http://127.0.0.1:{args.cdp_port}/json'))
    tab=next(t for t in tabs if t.get('type')=='page')
    async with websockets.connect(tab['webSocketDebuggerUrl'],max_size=20_000_000) as ws:
        counter=0
        async def rpc(method,params=None):
            nonlocal counter
            counter+=1; rid=counter
            await ws.send(json.dumps({'id':rid,'method':method,'params':params or {}}))
            while True:
                event=json.loads(await ws.recv())
                if event.get('id')==rid:
                    if 'error' in event: raise RuntimeError(event['error'])
                    return event.get('result',{})
        async def js(expression):
            result=await rpc('Runtime.evaluate',{'expression':expression,'returnByValue':True,'awaitPromise':True})
            if result.get('exceptionDetails'): raise RuntimeError(result['exceptionDetails'])
            return result.get('result',{}).get('value')
        async def screenshot(name):
            metrics=await rpc('Page.getLayoutMetrics')
            size=metrics['cssContentSize']
            result=await rpc('Page.captureScreenshot',{'format':'png','captureBeyondViewport':True,'clip':{'x':0,'y':0,'width':size['width'],'height':size['height'],'scale':1}})
            (OUT/name).write_bytes(base64.b64decode(result['data']))
        await rpc('Page.enable');await rpc('Runtime.enable')
        results=[]
        for label,width,height,mobile in [('desktop',1440,1000,False),('mobile',390,844,True)]:
            await rpc('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':mobile})
            await rpc('Page.navigate',{'url':args.url})
            for _ in range(100):
                ready=await js("document.readyState === 'complete' && document.fonts.status === 'loaded' && !!document.getElementById('health-state') && document.getElementById('health-state').textContent !== 'Loading'")
                if ready: break
                await asyncio.sleep(.1)
            assert ready, 'Page did not load reports'
            status=await js("({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,progress:document.getElementById('progress-state').textContent,engineering:document.getElementById('engineering-state').textContent,health:document.getElementById('health-state').textContent,fonts:document.fonts.check('800 italic 40px ClubDisplay'),ape:document.querySelector('.ape img').complete && document.querySelector('.ape img').naturalWidth>0})")
            assert status['scrollWidth']<=width, status
            assert status['ape'] and status['fonts'], status
            await screenshot(label+'.png')
            await js("document.getElementById('open-watch').click()")
            assert await js("document.getElementById('watch-details').hidden === false && document.getElementById('open-watch').getAttribute('aria-expanded') === 'true'")
            await js("document.querySelector('[data-filter=health]').click()")
            assert await js("document.querySelector('[data-filter=health]').getAttribute('aria-pressed') === 'true'")
            if label=='desktop': await screenshot('details.png')
            await js("document.getElementById('close-watch').click()")
            assert await js("document.getElementById('watch-details').hidden && document.activeElement.id === 'open-watch'")
            results.append({'viewport':label,**status,'details_and_filters':'passed','close_focus':'passed'})
        await rpc('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
        assert await js("getComputedStyle(document.documentElement).scrollBehavior === 'auto'")
        payload='<img src=x onerror="window.__watchXSS=1">'
        fixture={'schema_version':1,'project':{'id':'themis','name':'Themis'},'generated_at':'2026-12-03T10:00:00Z','watches':{},'sources':[{'id':'html-fixture','label':payload,'state':'watching','scope':'fixture','observed_at':'2026-12-03T10:00:00Z','facts':{'value':payload},'url':'javascript:alert(1)'}],'findings':[{'id':'html-fixture','category':'progress','title':payload,'detail':payload,'evidence':['html-fixture'],'next_action':'','status':'open','last_seen_at':'2026-12-03T10:00:00Z'}],'activity':[{'id':'html-fixture','message':payload,'at':'2026-12-03T10:00:00Z'}]}
        setup="""window.__watchXSS=0;window.__watchRequests=0;window.__watchTimers=new Set();
const originalSet=window.setInterval.bind(window),originalClear=window.clearInterval.bind(window);
window.setInterval=(...args)=>{const id=originalSet(...args);window.__watchTimers.add(id);return id;};
window.clearInterval=(id)=>{window.__watchTimers.delete(id);return originalClear(id);};
window.fetch=async()=>{window.__watchRequests++;return new Response(JSON.stringify(FIXTURE),{status:200,headers:{'Content-Type':'application/json'}});};""".replace('FIXTURE',json.dumps(fixture))
        await rpc('Page.addScriptToEvaluateOnNewDocument',{'source':setup})
        await rpc('Page.navigate',{'url':args.url+'?browser-fixture=1'})
        for _ in range(100):
            if await js("!!document.querySelector('#activity-list p') && document.querySelector('#activity-list p').textContent.startsWith('<img')"):break
            await asyncio.sleep(.1)
        await js("document.getElementById('open-watch').click()")
        literal=await js("({title:document.querySelector('.finding h3').textContent,activity:document.querySelector('#activity-list p').textContent,images:document.images.length,xss:window.__watchXSS,unsafeLinks:[...document.querySelectorAll('a')].some(a=>a.href.startsWith('javascript:'))})")
        assert literal['title']==payload and literal['activity']==payload and literal['images']==1 and literal['xss']==0 and not literal['unsafeLinks'],literal
        before=await js("({timers:window.__watchTimers.size,requests:window.__watchRequests})")
        assert before['timers']==2,before
        await js("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
        assert await js("window.__watchTimers.size===0")
        await js("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
        for _ in range(30):
            if await js("window.__watchRequests>="+str(before['requests']+2)):break
            await asyncio.sleep(.1)
        assert await js("window.__watchTimers.size===2 && window.__watchRequests>="+str(before['requests']+2))
        results.append({'provider_html':'literal text only','unsafe_source_link':'rejected','history_restore':'polling resumed; two timers active'})
        (OUT/'browser-results.json').write_text(json.dumps(results,indent=2))
        print(json.dumps({'checks':results,'reduced_motion':'passed'},indent=2))
asyncio.run(main())
