/* Real-time clubhouse. All rendering dependencies are self-hosted. */
let activeScene = null;
let launchVersion = 0;
export function sceneSnapshot() { return activeScene?.snapshot() || { ready: false }; }

async function launch() {
  const version = ++launchVersion;
  activeScene?.dispose(); activeScene = null;
  const host = document.getElementById('club-canvas');
  const loading = document.getElementById('scene-loading');
  const fallback = document.getElementById('scene-fallback');
  loading.hidden = false; fallback.hidden = true;
  try {
    const [THREE, { OrbitControls }, { buildClub }] = await Promise.all([
      import('./assets/vendor/three/three.module.js'),
      import('./assets/vendor/three/OrbitControls.js'),
      import('./club-world.js'),
    ]);
    if (version !== launchVersion) return;
    activeScene = createScene(THREE, OrbitControls, buildClub, host);
    loading.hidden = true;
  } catch (error) {
    host.dataset.scene = 'unavailable';
    loading.hidden = true; fallback.hidden = false;
    document.getElementById('scene-hint').textContent = 'Project reports are available below.';
    console.warn('Clubhouse rendering unavailable:', error.message);
  }
}

function createScene(THREE, OrbitControls, buildClub, host) {
  const events = new AbortController();
  const signal = events.signal;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const touchInput = window.matchMedia('(pointer: coarse)');
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.setClearColor('#171e19');
  const canvas = renderer.domElement;
  canvas.tabIndex = 0;
  canvas.setAttribute('role', 'application');
  canvas.setAttribute('aria-label', '3D clubhouse. Drag to rotate, scroll or pinch to zoom. Arrow keys rotate, plus and minus zoom, Home shows the club, Enter visits Themis.');
  host.replaceChildren(canvas);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, 1, .1, 150);
  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.enableDamping = !reduced.matches;
  controls.dampingFactor = .075;
  controls.rotateSpeed = .55;
  controls.zoomSpeed = .7;
  controls.minDistance = 4;
  controls.maxDistance = 95;
  controls.minPolarAngle = .35;
  controls.maxPolarAngle = 1.35;
  controls.minAzimuthAngle = -Math.PI * .6;
  controls.maxAzimuthAngle = Math.PI * .65;
  scene.add(new THREE.HemisphereLight('#eee7d4', '#596b52', 2.1));
  const sunlight = new THREE.DirectionalLight('#ffe1ac', 3.7);
  sunlight.position.set(-8, 17, 11);
  sunlight.castShadow = true;
  sunlight.shadow.mapSize.set(2048, 2048);
  Object.assign(sunlight.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: .5, far: 55 });
  sunlight.shadow.normalBias = .035;
  sunlight.shadow.bias = -.00015;
  scene.add(sunlight);
  const fill = new THREE.DirectionalLight('#bdd0c2', 1.05);
  fill.position.set(10, 8, -9); scene.add(fill);
  const world = buildClub(THREE);
  scene.add(world.group);
  const raycaster = new THREE.Raycaster();
  const mouse = new THREE.Vector2();
  const tags = document.getElementById('room-tags');
  const stage = document.getElementById('clubhouse');
  const tagItems = world.rooms.map(room => {
    const button = document.createElement('button');
    button.type = 'button'; button.className = `room-tag${room.id === 'themis' ? ' the-mis' : ''}`;
    button.dataset.room = room.id; button.setAttribute('aria-pressed', 'false');
    if (room.id === 'themis') { const dot = document.createElement('span'); dot.className = 'tag-dot'; dot.setAttribute('aria-hidden', 'true'); button.append(dot); }
    const name = document.createElement('span'); name.textContent = room.label; button.append(name);
    const note = document.createElement('span'); note.className = 'tag-note'; note.textContent = room.id === 'themis' ? 'Visit office' : 'Under construction'; button.append(note);
    button.addEventListener('click', () => visit(room.id), { signal });
    return { room, button };
  });
  tags.replaceChildren(...tagItems.map(item => item.button));
  let currentRoom = 'overview';
  let userPaused = false;
  let pageActive = true;
  let frame = 0;
  let raf = null;
  let tween = null;
  let dirty = true;
  let disposed = false;
  let lost = false;
  const activePointers = new Set();
  let pointerStart = null;
  let status = window.__watchclubReport?.state || 'setup';
  let lastRender = -Infinity;
  let motionTime = 0;
  let lastFrame = performance.now();
  const motionButton = document.getElementById('scene-motion');
  const vector = new THREE.Vector3();
  const overviewTarget = new THREE.Vector3(0, 1, 0);

  function overviewPosition() {
    const aspect = Math.max(.35, host.clientWidth / Math.max(1, host.clientHeight));
    return new THREE.Vector3(16, 14, 20).multiplyScalar(Math.max(.92, 1.36 / aspect));
  }
  function updateTags() {
    for (const { room, button } of tagItems) {
      vector.copy(room.center); vector.y += 2.7; vector.project(camera);
      const x = (vector.x * .5 + .5) * host.clientWidth;
      const y = (-vector.y * .5 + .5) * host.clientHeight;
      button.hidden = vector.z > 1 || vector.z < -1 || x < 40 || x > host.clientWidth - 40 || y < 90 || y > host.clientHeight - 45 || (currentRoom !== 'overview' && room.id !== currentRoom);
      button.style.transform = `translate(${Math.round(x)}px, ${Math.round(y)}px) translate(-50%, -100%)`;
      button.setAttribute('aria-pressed', String(room.id === currentRoom));
    }
  }
  function setView(position, target, immediate = false) {
    if (immediate || reduced.matches) {
      camera.position.copy(position); controls.target.copy(target); controls.update(); tween = null;
    } else {
      tween = { start: performance.now(), from: camera.position.clone(), targetFrom: controls.target.clone(), to: position.clone(), targetTo: target.clone() };
    }
    dirty = true;
  }
  function visit(id) {
    if (lost) return;
    const room = world.rooms.find(candidate => candidate.id === id);
    if (!room) return;
    currentRoom = id;
    stage.classList.add('inside-room');
    const target = room.center.clone();
    const position = room.camera.clone();
    if (host.clientWidth < 650) position.sub(target).multiplyScalar(1.35).add(target);
    setView(position, target);
    host.dataset.room = id;
    for (const button of document.querySelectorAll('.room-links [data-room]')) button.setAttribute('aria-pressed', String(button.dataset.room === id));
    document.getElementById('room-message').textContent = id === 'themis' ? 'Themis’s office. Reports are open below.' : 'Office under construction. No agent assigned yet.';
    window.dispatchEvent(new CustomEvent('watchclub:enter-room', { detail: { id } }));
  }
  function home(immediate = false) {
    currentRoom = 'overview'; host.dataset.room = 'overview';
    stage.classList.remove('inside-room');
    setView(overviewPosition(), overviewTarget, immediate);
    for (const button of document.querySelectorAll('.room-links [data-room]')) button.setAttribute('aria-pressed', 'false');
    document.getElementById('room-message').textContent = 'Make yourself at home.';
  }
  function zoom(scale) {
    tween = null;
    const offset = camera.position.clone().sub(controls.target).multiplyScalar(scale);
    offset.setLength(THREE.MathUtils.clamp(offset.length(), controls.minDistance, controls.maxDistance));
    camera.position.copy(controls.target).add(offset); controls.update(); dirty = true;
  }
  function syncMotion() {
    const paused = userPaused || reduced.matches;
    motionButton.setAttribute('aria-pressed', String(paused));
    motionButton.setAttribute('aria-label', reduced.matches ? 'Ambient animation disabled by reduced-motion preference' : paused ? 'Resume ambient animation' : 'Pause ambient animation');
    motionButton.title = reduced.matches ? 'Reduced motion is enabled' : paused ? 'Resume animation' : 'Pause animation';
    controls.enableDamping = !reduced.matches;
    if (reduced.matches && tween) setView(tween.to, tween.targetTo, true);
    dirty = true;
  }
  function syncHint() {
    document.getElementById('scene-hint').innerHTML = `Drag to explore <span>·</span> ${touchInput.matches ? 'Pinch' : 'Scroll'} to zoom <span>·</span> Pick an office`;
  }
  function resize() {
    camera.aspect = host.clientWidth / Math.max(1, host.clientHeight);
    camera.updateProjectionMatrix(); renderer.setSize(host.clientWidth, host.clientHeight);
    if (currentRoom === 'overview') home(true);
    dirty = true;
  }
  const observer = new ResizeObserver(resize); observer.observe(host);
  controls.addEventListener('change', () => { dirty = true; });
  controls.addEventListener('start', () => { tween = null; });
  function movedBeyondTap(event) {
    return Math.hypot(event.clientX - pointerStart.x, event.clientY - pointerStart.y) > 7;
  }
  const pointerOptions = { capture: true, signal };
  document.addEventListener('pointerdown', event => {
    activePointers.add(event.pointerId);
    pointerStart = activePointers.size === 1 && event.target === canvas && event.isPrimary && event.button === 0
      ? { x: event.clientX, y: event.clientY, id: event.pointerId }
      : null;
  }, pointerOptions);
  document.addEventListener('pointermove', event => {
    if (pointerStart?.id === event.pointerId && (movedBeyondTap(event) || event.getCoalescedEvents?.().some(movedBeyondTap))) pointerStart = null;
  }, pointerOptions);
  document.addEventListener('pointerup', event => {
    if (!activePointers.delete(event.pointerId)) return;
    const tapped = pointerStart?.id === event.pointerId && !movedBeyondTap(event);
    pointerStart = null;
    if (!tapped) return;
    const bounds = canvas.getBoundingClientRect();
    mouse.set((event.clientX - bounds.left) / bounds.width * 2 - 1, -(event.clientY - bounds.top) / bounds.height * 2 + 1);
    raycaster.setFromCamera(mouse, camera);
    const hits = raycaster.intersectObjects(world.rooms.flatMap(room => room.hitObjects), true);
    if (hits.length) {
      const hit = hits[0].object;
      const room = world.rooms.find(candidate => candidate.hitObjects.some(object => { let node = hit; while (node) { if (node === object) return true; node = node.parent; } return false; }));
      if (room) visit(room.id);
    }
  }, pointerOptions);
  document.addEventListener('pointercancel', event => {
    if (activePointers.delete(event.pointerId)) pointerStart = null;
  }, pointerOptions);
  canvas.addEventListener('keydown', event => {
    if (event.key === 'Home' || event.key === 'Escape') { event.preventDefault(); home(); return; }
    if (event.key === 'Enter') { event.preventDefault(); visit('themis'); return; }
    if (event.key === '+' || event.key === '=') { event.preventDefault(); zoom(.85); return; }
    if (event.key === '-') { event.preventDefault(); zoom(1.18); return; }
    if (!event.key.startsWith('Arrow')) return;
    event.preventDefault(); tween = null;
    const spherical = new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
    if (event.key === 'ArrowLeft') spherical.theta -= .13;
    if (event.key === 'ArrowRight') spherical.theta += .13;
    if (event.key === 'ArrowUp') spherical.phi -= .1;
    if (event.key === 'ArrowDown') spherical.phi += .1;
    spherical.theta = THREE.MathUtils.clamp(spherical.theta, controls.minAzimuthAngle, controls.maxAzimuthAngle);
    spherical.phi = THREE.MathUtils.clamp(spherical.phi, controls.minPolarAngle, controls.maxPolarAngle);
    camera.position.setFromSpherical(spherical).add(controls.target); controls.update(); dirty = true;
  }, { signal });
  for (const button of document.querySelectorAll('.room-links [data-room]')) button.addEventListener('click', () => visit(button.dataset.room), { signal });
  document.getElementById('scene-home').addEventListener('click', () => home(), { signal });
  document.getElementById('scene-zoom-in').addEventListener('click', () => zoom(.82), { signal });
  document.getElementById('scene-zoom-out').addEventListener('click', () => zoom(1.22), { signal });
  motionButton.addEventListener('click', () => { userPaused = !userPaused; syncMotion(); }, { signal });
  reduced.addEventListener('change', syncMotion, { signal });
  touchInput.addEventListener('change', syncHint, { signal });
  window.addEventListener('watchclub:report', event => { status = event.detail.state; world.setStatus(status); tags.dataset.state = status; dirty = true; }, { signal });

  function stop() { if (raf !== null) cancelAnimationFrame(raf); raf = null; }
  function start() { if (!disposed && !lost && pageActive && !document.hidden && raf === null) { lastFrame = performance.now(); raf = requestAnimationFrame(draw); } }
  function draw(now) {
    raf = null;
    if (disposed || lost || !pageActive || document.hidden) return;
    const dt = Math.max(0, Math.min(.05, (now - lastFrame) / 1000)); lastFrame = now;
    const motion = !userPaused && !reduced.matches;
    if (motion) motionTime += dt;
    if (tween) {
      const t = Math.min(1, (now - tween.start) / 850);
      const eased = 1 - Math.pow(1 - t, 4);
      camera.position.lerpVectors(tween.from, tween.to, eased);
      controls.target.lerpVectors(tween.targetFrom, tween.targetTo, eased);
      if (t === 1) tween = null;
      dirty = true;
    }
    controls.update();
    if ((motion || dirty) && now - lastRender > (tween ? 0 : 1000 / 35)) {
      world.tick(motionTime, { motion });
      renderer.render(scene, camera); updateTags();
      lastRender = now; frame++; dirty = false;
    }
    raf = requestAnimationFrame(draw);
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); else start(); }, { signal });
  window.addEventListener('pagehide', () => { pageActive = false; stop(); }, { signal });
  window.addEventListener('pageshow', () => { pageActive = true; resize(); start(); }, { signal });
  canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault(); lost = true; stop();
    host.dataset.scene = 'unavailable';
    document.getElementById('scene-fallback').hidden = false;
  }, { signal });
  world.setStatus(status); tags.dataset.state = status; syncMotion(); syncHint(); resize();
  world.tick(0, { motion: false }); renderer.render(scene, camera); updateTags();
  host.dataset.scene = 'ready'; start();
  return {
    snapshot: () => ({ ready: !lost, room: currentRoom, camera: camera.position.toArray(), target: controls.target.toArray(), frames: frame, motionTime, motion: !userPaused && !reduced.matches, drawCalls: renderer.info.render.calls, triangles: renderer.info.render.triangles, status }),
    dispose: () => { disposed = true; stop(); events.abort(); observer.disconnect(); controls.dispose(); world.dispose(); sunlight.shadow.dispose(); renderer.dispose(); canvas.remove(); tags.replaceChildren(); },
  };
}
if (typeof document !== 'undefined') {
  document.querySelector('.room-links').addEventListener('click', event => {
    if (activeScene?.snapshot().ready) return;
    const button = event.target.closest('[data-room]');
    if (!button) return;
    for (const item of document.querySelectorAll('.room-links [data-room]')) item.setAttribute('aria-pressed', String(item === button));
    document.getElementById('room-message').textContent = button.dataset.room === 'themis' ? 'Themis reports are open below.' : 'Office under construction. No agent assigned yet.';
    window.dispatchEvent(new CustomEvent('watchclub:enter-room', { detail: { id: button.dataset.room } }));
  });
  document.getElementById('retry-scene').addEventListener('click', launch);
  launch();
}
