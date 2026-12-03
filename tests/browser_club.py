import argparse,asyncio,base64,json,urllib.request
from math import dist
from pathlib import Path
import websockets
parser=argparse.ArgumentParser(description='Real Chrome WebGL clubhouse and evidence checks')
parser.add_argument('--cdp-port',type=int,default=9233)
parser.add_argument('--url',default='http://127.0.0.1:4183/')
parser.add_argument('--no-capture',action='store_true')
parser.add_argument('--gestures-only',action='store_true',help='Verify mobile canvas gestures and capture only the mobile overview')
args=parser.parse_args()
OUT=Path('.impeccable/review');OUT.mkdir(parents=True,exist_ok=True)
async def main():
 tab=next(x for x in json.load(urllib.request.urlopen(f'http://127.0.0.1:{args.cdp_port}/json')) if x.get('type')=='page')
 async with websockets.connect(tab['webSocketDebuggerUrl'],max_size=30_000_000) as ws:
  seq=0; errors=[]
  async def rpc(method,params=None):
   nonlocal seq
   seq+=1;rid=seq
   await ws.send(json.dumps({'id':rid,'method':method,'params':params or {}}))
   while True:
    msg=json.loads(await ws.recv())
    if msg.get('method')=='Runtime.exceptionThrown':errors.append(msg['params']['exceptionDetails'])
    if msg.get('id')==rid:
     if 'error' in msg:raise RuntimeError(msg['error'])
     return msg.get('result',{})
  async def js(expr):
   r=await rpc('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True})
   if r.get('exceptionDetails'):raise RuntimeError(r['exceptionDetails'])
   return r.get('result',{}).get('value')
  async def wait(expr,seconds=40):
   for _ in range(seconds*5):
    if await js(expr):return
    await asyncio.sleep(.2)
   raise AssertionError('Timed out: '+expr)
  async def snap():return await js("import('./club-scene.js').then(m=>m.sceneSnapshot())")
  async def capture(name):
   if args.no_capture:return
   r=await rpc('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})
   (OUT/name).write_bytes(base64.b64decode(r['data']))
  async def canvas_office_point():
   return await js("""(async () => {
    const [THREE, { buildClub }] = await Promise.all([
     import('./assets/vendor/three/three.module.js'), import('./club-world.js')
    ]);
    const { sceneSnapshot } = await import('./club-scene.js');
    const { camera: position, target } = sceneSnapshot();
    const canvas = document.querySelector('#club-canvas canvas');
    const bounds = canvas.getBoundingClientRect();
    const camera = new THREE.PerspectiveCamera(35, bounds.width / bounds.height, .1, 150);
    camera.position.fromArray(position);
    camera.lookAt(new THREE.Vector3().fromArray(target));
    camera.updateMatrixWorld();
    const world = buildClub(THREE);
    try {
     world.group.updateMatrixWorld(true);
     const room = world.rooms.find(room => room.id === 'themis');
     const center = room.center.clone().project(camera);
     const x = Math.round(bounds.left + (center.x + 1) * bounds.width / 2);
     const y = Math.round(bounds.top + (1 - center.y) * bounds.height / 2);
     const ray = new THREE.Raycaster();
     ray.setFromCamera(new THREE.Vector2(
      (x - bounds.left) / bounds.width * 2 - 1, 1 - (y - bounds.top) / bounds.height * 2
     ), camera);
     const [hit] = ray.intersectObjects(world.rooms.flatMap(room => room.hitObjects));
     if (!room.hitObjects.includes(hit?.object) || document.elementFromPoint(x, y) !== canvas) {
      throw new Error(`Projected Themis center (${x}, ${y}) is not a selectable canvas point`);
     }
     return {x, y};
    } finally {
     world.dispose();
    }
   })()""")
  async def touch(typ, *points):
   await rpc('Input.dispatchTouchEvent', {'type':typ, 'touchPoints':list(points)})
  async def check_touch_gestures():
   point=await canvas_office_point()
   await js("""(() => {
    window.clubTouchEvents = [];
    for (const type of ['pointerdown', 'pointermove', 'pointerup', 'pointercancel']) {
     document.querySelector('#club-canvas canvas').addEventListener(type, event => {
      if (event.isTrusted && event.pointerType === 'touch') {
       window.clubTouchEvents.push({type, id:event.pointerId, x:event.clientX, y:event.clientY});
      }
     });
    }
   })()""")
   primary={'id':2,**point}
   await touch('touchStart', primary)
   await touch('touchEnd')
   tapped=await snap()
   tap_events=await js('window.clubTouchEvents.splice(0)')
   assert tapped['room']=='themis' and [event['type'] for event in tap_events]==['pointerdown','pointerup'], (tapped,tap_events)

   await js("document.getElementById('scene-home').click()")
   await asyncio.sleep(1)
   before=await snap()
   pinch_start_distance=dist(before['camera'],before['target'])
   primary={'id':2,'x':point['x']+45,'y':point['y']}
   secondary={'id':1,**point}
   await touch('touchStart', primary)
   await touch('touchStart', primary, secondary)
   await touch('touchMove', {**primary,'x':primary['x']+28}, secondary)
   await touch('touchEnd')
   pinched=await snap()
   pinch_events=await js('window.clubTouchEvents.splice(0)')
   downs=[event for event in pinch_events if event['type']=='pointerdown']
   ups=[event for event in pinch_events if event['type']=='pointerup']
   assert len(downs)==len(ups)==2 and downs[1]['id']==ups[0]['id'],pinch_events
   assert {axis:ups[0][axis] for axis in ('x','y')}==point,pinch_events
   pinch_end_distance=dist(pinched['camera'],pinched['target'])
   assert pinch_end_distance < pinch_start_distance,pinched

   await js("document.getElementById('scene-home').click()")
   await asyncio.sleep(1)
   before=await snap()
   primary={'id':2,**point}
   await touch('touchStart', primary)
   await touch('touchMove', {**primary,'x':primary['x']+42})
   await wait("window.clubTouchEvents.some(event => event.type==='pointermove')")
   rotated=await snap()
   await touch('touchMove', primary)
   await touch('touchEnd')
   dragged=await snap()
   drag_events=await js('window.clubTouchEvents.splice(0)')
   assert rotated['camera']!=before['camera'],rotated
   assert drag_events[-1]['type']=='pointerup' and {axis:drag_events[-1][axis] for axis in ('x','y')}==point,drag_events
   hint=await js("document.getElementById('scene-hint').textContent")
   assert (pinched['room'],dragged['room'],'Pinch to zoom' in hint)==('overview','overview',True), (pinched['room'],dragged['room'],hint)
   return {'trustedCanvasTap':tapped['room'],'tapPoint':point,'pinchRoom':pinched['room'],
           'pinchDistance':[pinch_start_distance,pinch_end_distance],
           'outAndBackRoom':dragged['room'],'rotation':rotated['camera']}
  await rpc('Page.enable');await rpc('Runtime.enable')
  await rpc('Network.setCacheDisabled', {'cacheDisabled':True})
  results=[]
  for label,width,height,mobile in [('desktop',1440,1000,False),('mobile',390,844,True)]:
   if args.gestures_only and not mobile:continue
   await rpc('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':mobile})
   await rpc('Emulation.setTouchEmulationEnabled',{'enabled':mobile,'maxTouchPoints':2})
   await rpc('Page.navigate',{'url':args.url})
   await wait("document.querySelector('#club-canvas')?.dataset.scene==='ready'")
   await wait("document.querySelector('#health-state')?.textContent!=='Loading'")
   await asyncio.sleep(1)
   before=await snap();assert before['ready'] and before['motionTime']>=0,before
   await capture('club-'+label+'.png')
   if mobile:
    gestures=await check_touch_gestures()
    results.append(gestures)
    if args.gestures_only:
     assert not errors,errors
     print(json.dumps(gestures,indent=2))
     return
    await js("document.getElementById('scene-home').click()")
    await asyncio.sleep(1)
   assert await js('document.documentElement.scrollWidth<=innerWidth')
   await js("document.getElementById('scene-motion').click()")
   a=await snap();await asyncio.sleep(.35);b=await snap()
   assert a['motionTime']==b['motionTime'],(a,b)
   await js("document.getElementById('scene-motion').click()")
   await js("document.querySelector('.room-links [data-room=themis]').click()")
   await asyncio.sleep(1.1)
   inside=await snap();assert inside['room']=='themis' and inside['camera']!=before['camera']
   assert await js("document.getElementById('watch-details').hidden===false")
   await js('window.scrollTo(0,0)');await capture('club-'+label+'-themis.png')
   await js("document.querySelector('.room-links [data-room=project-two]').click()")
   await asyncio.sleep(1)
   assert (await snap())['room']=='project-two'
   assert await js("document.getElementById('room-message').textContent.includes('No agent')")
   await js("document.getElementById('scene-home').click()")
   await asyncio.sleep(1)
   prior=await snap()
   await js("document.getElementById('scene-zoom-in').click()")
   after=await snap();assert prior['camera']!=after['camera']
   await js("document.getElementById('scene-home').click()")
   await asyncio.sleep(1)
   if label=='desktop':
    prior=await snap()
    for typ,x,y,buttons in [('mousePressed',700,450,1),('mouseMoved',880,460,1),('mouseReleased',880,460,0)]:
     await rpc('Input.dispatchMouseEvent',{'type':typ,'x':x,'y':y,'button':'left' if typ!='mouseMoved' else 'none','buttons':buttons,'clickCount':1})
    await asyncio.sleep(.4)
    orbit=await snap();assert orbit['camera']!=prior['camera'] and orbit['room']=='overview',orbit
   await rpc('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
   await asyncio.sleep(.2)
   assert not (await snap())['motion']
   await js("document.querySelector('.room-links [data-room=themis]').click()")
   assert (await snap())['room']=='themis'
   await js("document.getElementById('open-watch').click()")
   assert await js("document.getElementById('open-watch').getAttribute('aria-expanded')==='true'")
   await js("document.querySelector('[data-filter=health]').click()")
   assert await js("document.querySelector('[data-filter=health]').getAttribute('aria-pressed')==='true'")
   await js("document.getElementById('close-watch').click()")
   assert await js("document.getElementById('watch-details').hidden && document.activeElement.id==='open-watch'")
   await rpc('Emulation.setEmulatedMedia',{'features':[]})
   results.append({'viewport':label,'scene':before,'pause':'passed','rooms':'passed','zoom':'passed','reducedMotion':'passed','reports':'passed'})
  await js('window.scrollTo(0,0)')
  await js("document.getElementById('scene-home').click()")
  await asyncio.sleep(1)
  await js("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
  a=await snap();await asyncio.sleep(.3);b=await snap();assert a['frames']==b['frames']
  await js("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
  await asyncio.sleep(.3);assert (await snap())['frames']>b['frames']
  await js("window.dispatchEvent(new CustomEvent('watchclub:report',{detail:{state:'unavailable'}}))")
  assert (await snap())['status']=='unavailable'
  assert await js("document.getElementById('room-tags').dataset.state==='unavailable'")
  await js("document.querySelector('#club-canvas canvas').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()")
  await wait("!document.getElementById('scene-fallback').hidden")
  await js("document.querySelector('.room-links [data-room=project-two]').click()")
  assert await js("document.getElementById('room-message').textContent.includes('No agent')")
  await js("document.querySelector('.room-links [data-room=themis]').click()")
  assert await js("!document.getElementById('watch-details').hidden")
  await js("document.getElementById('retry-scene').click()")
  await wait("document.getElementById('club-canvas').dataset.scene==='ready'")
  assert (await snap())['ready']
  results.append({'lifecycle':'pause and resume passed','reportState':'passed','contextLoss':'HTML navigation and reports usable; retry succeeded'})
  assert not errors,errors
  (OUT/'club-browser-results.json').write_text(json.dumps(results,indent=2))
  print(json.dumps(results,indent=2))
asyncio.run(main())
