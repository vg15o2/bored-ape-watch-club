// All measurements are in the miniature's local coordinates, with the porch facing +Z.
export function buildClub(THREE) {
  const group = new THREE.Group();
  group.name = 'Watch Club';
  const geometries = new Set();
  const materials = new Set();
  const textures = new Set();
  const batches = [];
  function ownGeometry(geometry) {
    geometries.add(geometry);
    return geometry;
  }
  function finish(color, options = {}) {
    const material = new THREE.MeshStandardMaterial({color, roughness: 0.81, ...options});
    materials.add(material);
    return material;
  }
  const p = {
    plinth: finish('#303b33'), footing: finish('#575d50'), plaster: finish('#cabd98'),
    olive: finish('#506853'), pine: finish('#354d41'), mint: finish('#91a68c'),
    wood: finish('#996f4c'), grain: finish('#b1855e'), walnut: finish('#654b38'),
    honey: finish('#c6a071'), ivory: finish('#ece1c1'), brass: finish('#c5a35d', {metalness: .32}),
    black: finish('#28312b'), red: finish('#a55e44'), straw: finish('#e4b75c'),
    chrome: finish('#59645a', {metalness: .45}), glass: finish('#98b7a6', {roughness: .36}),
    fern: finish('#546e4b', {side: THREE.DoubleSide}), frond: finish('#789362', {side: THREE.DoubleSide}),
    fur: finish('#64412e'), darkFur: finish('#4b3429'), skin: finish('#b17b51'),
    lip: finish('#cb9567'), crease: finish('#644333'), pupil: finish('#251e18'),
    shirt: finish('#303a37'), knit: finish('#b86643'), cuff: finish('#c7794e'),
    glow: finish('#ffe2a4', {emissive: '#ffc66e', emissiveIntensity: .62}),
    screen: finish('#29473b', {emissive: '#36513d', emissiveIntensity: .24}),
    signal: finish('#b2c49a', {emissive: '#95b477', emissiveIntensity: .48}),
  };
  const cube = ownGeometry(new THREE.BoxGeometry());
  const ball = ownGeometry(new THREE.SphereGeometry(1, 20, 14));
  const barrel = ownGeometry(new THREE.CylinderGeometry(1, 1, 1, 18));
  const potForm = ownGeometry(new THREE.CylinderGeometry(1, .78, 1, 20));
  const hemisphere = ownGeometry(new THREE.SphereGeometry(1, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2));
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  function node(parent, name, x = 0, y = 0, z = 0) {
    const child = new THREE.Group();
    child.name = name;
    child.position.set(x, y, z);
    parent.add(child);
    return child;
  }
  function mesh(parent, geometry, mat, x, y, z, sx = 1, sy = 1, sz = 1) {
    const object = new THREE.Mesh(geometry, mat);
    object.position.set(x, y, z);
    object.scale.set(sx, sy, sz);
    object.castShadow = object.receiveShadow = true;
    parent.add(object);
    return object;
  }
  const box = (parent, mat, x,y,z,w,h,d) => mesh(parent, cube, mat, x,y,z,w,h,d);
  const oval = (parent, mat, x,y,z,w,h,d) => mesh(parent, ball, mat, x,y,z,w,h,d);
  const cyl = (parent, mat, x,y,z,r,h) => mesh(parent, barrel, mat, x,y,z,r,h,r);
  function beam(parent, mat, from, to, width, depth, round = false) {
    const a = V(...from), b = V(...to), direction = b.clone().sub(a);
    const mid = a.add(b).multiplyScalar(.5);
    const object = mesh(parent, round ? barrel : cube, mat, mid.x,mid.y,mid.z, width,direction.length(),depth);
    object.quaternion.setFromUnitVectors(V(0,1,0), direction.normalize());
    return object;
  }
  // Continuous elliptical cross sections give the creature a shaped silhouette in profile.
  function sculpt(parent, mat, rings, segments = 28) {
    const positions = [], indices = [];
    for (const [y, rx, rz, offset] of rings) {
      for (let j = 0; j < segments; j++) {
        const a = j / segments * Math.PI * 2;
        positions.push(Math.sin(a)*rx, y, offset + Math.cos(a)*rz);
      }
    }
    for (let i = 0; i < rings.length - 1; i++) {
      for (let j = 0; j < segments; j++) {
        const a = i*segments+j, b = i*segments+(j+1)%segments;
        indices.push(a,b,a+segments,b,b+segments,a+segments);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    return mesh(parent, ownGeometry(geo), mat, 0,0,0);
  }
  function tube(parent, mat, points, r) {
    const curve = new THREE.CatmullRomCurve3(points.map(v => V(...v)));
    return mesh(parent, ownGeometry(new THREE.TubeGeometry(curve, 12, r, 6)), mat, 0,0,0);
  }
  function tablet(parent, x,y,z, w,h, text, dark = true) {
    const backing = box(parent, dark ? p.pine : p.ivory, x,y,z,w,h,.075);
    if (typeof document === 'undefined') return backing;
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = Math.max(64, Math.round(canvas.width*h/w));
    const ctx = canvas.getContext('2d');
    if (!ctx) return backing;
    const {width, height} = canvas;
    ctx.fillStyle = dark ? '#334a3e' : '#e6dbba';
    ctx.fillRect(0, 0, width, height);
    ctx.fillStyle = dark ? '#f0e6c9' : '#344639';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = 'bold ' + Math.floor(height * .73) + 'px Georgia, serif';
    ctx.fillText(text, width/2, height*.51, width*.87);
    const map = new THREE.CanvasTexture(canvas);
    map.colorSpace = THREE.SRGBColorSpace;
    textures.add(map);
    const face = mesh(parent, ownGeometry(new THREE.PlaneGeometry(w,h)), finish('#ffffff', {map}), x,y,z+.039);
    face.castShadow = false;
    return backing;
  }
  function room(id, label, center, camera) {
    return {id,label,center: V(...center),camera: V(...camera),object: node(group, id), hitObjects: []};
  }
  const rooms = [
    room('themis','Themis',[-3.2,1.85,-.25], [.8,5.0,8.0]),
    room('project-two','Next project',[4.3,1.22,-2.45], [9,5.3,3.9]),
    room('project-three','More to come',[4.25,.85,1.9], [9.2,5.1,8.4]),
  ];
  const base = node(group, 'Timber plinth');
  box(base,p.plinth,0,-.49,.05,16.3,.63,10.45);
  box(base,p.footing,0,-.8,.05,15.95,.13,10.1);
  box(base,p.walnut,0,-.17,.05,16.32,.2,10.48);
  box(base,p.brass,0,-.47,5.284,15.98,.026,.018);
  // The main room and the two construction bays have individually pickable floorboards.
  function boards(parent, x,z,w,d,count, woods) {
    const step = d/count;
    for(let i=0;i<count;i++) box(parent,woods[(i*7)%woods.length],x,-.04,z-d/2+(i+.5)*step,w,.16,step-.018);
  }
  const office = rooms[0].object, rear = rooms[1].object, front = rooms[2].object;
  boards(office,-3.57,-.32,8.99,8.94,20,[p.wood,p.grain,p.wood]);
  boards(rear,4.52,-2.62,7.14,4.4,10,[p.honey,p.grain,p.honey]);
  boards(front,4.52,1.79,7.14,4.31,10,[p.wood,p.grain,p.grain]);
  boards(base,0,4.61,16.14,1.05,4,[p.walnut,p.wood]);
  box(base,p.walnut,0,.03,5.19,16.29,.15,.13);
  for (const x of [-7.91,.92,8.03]) box(base,p.walnut,x,.041,-.35,.11,.18,8.98);
  // The office wraps around a deep louvered window. The upper roof and near walls are cut away.
  box(office,p.plaster,-3.55,2.23,-4.69,8.98,4.5,.24);
  box(office,p.olive,-3.55,.57,-4.53,8.97,1.06,.11);
  box(office,p.honey,-3.55,1.13,-4.47,8.98,.09,.14);
  box(office,p.walnut,-3.56,4.5,-4.63,9.05,.2,.36);
  box(office,p.ivory,-7.96,1.97,-1.93,.18,3.94,5.62);
  box(office,p.olive,-7.85,.62,-1.91,.1,1.2,5.68);
  box(office,p.walnut,-7.95,3.97,-1.93,.29,.15,5.68);
  // The cut-down shared wall gives the inhabited room a door opening off the porch.
  box(office,p.olive,.80,.55,-1.60,.19,1.04,5.88);
  box(office,p.grain,.80,1.10,-1.60,.27,.13,5.98);
  box(office,p.walnut,.80,.62,1.37,.24,1.17,.19);
  const clubPlaque = node(office,'Club wall plaque',-7.80,2.57,-1.44);
  clubPlaque.rotation.y = Math.PI/2;
  box(clubPlaque,p.walnut,0,0,0,1.37,1.72,.11);
  box(clubPlaque,p.honey,0,0,.063,1.27,1.62,.028);
  box(clubPlaque,p.pine,0,0,.09,1.14,1.49,.032);
  oval(clubPlaque,p.straw,.28,.37,.123,.13,.13,.021);
  tube(clubPlaque,p.grain,[[.14,-.53,.122],[.066,-.12,.122],[-.09,.24,.122]],.033);
  for(const side of [-1,1]) {
    for(let j=0;j<3;j++) {
      const x = side*(.40-j*.063);
      tube(clubPlaque,p.mint,[[-.09,.235,.124],[x*.64,.30+j*.072,.124],[x,.07+j*.17,.124]],.024);
    }
  }
  for (const x of [-7.88,.79]) box(office,p.walnut,x,2.18,-4.49,.23,4.34,.24);
  box(office,p.walnut,-7.88,1.98,.86,.24,3.98,.25);
  box(office,p.pine,-5.2,2.84,-4.45,4.56,2.37,.13);
  box(office,p.glass,-5.2,2.84,-4.35,4.36,2.16,.07);
  for(const x of [-7.36,-5.2,-3.04]) box(office,p.walnut,x,2.85,-4.21,.11,2.28,.2);
  for(let i=0;i<8;i++) {
    const slat = box(office,i%3 === 0 ? p.grain : p.honey,-5.2,1.87+i*.273,-4.16,4.47,.094,.3);
    slat.rotation.x = -.32;
  }
  box(office,p.walnut,-5.2,1.65,-4.13,4.75,.14,.51);
  tablet(office,-1.31,3.15,-4.41,2.57,.82,'Themis');
  // Reading bench and two tailored cushions under the window.
  box(office,p.pine,-5.5,.36,-3.68,3.65,.65,.99);
  box(office,p.mint,-5.5,.74,-3.68,3.77,.2,1.09);
  for(const x of [-6.5,-4.55]) {
    const cushion = box(office,p.olive,x,1.02,-3.98,.69,.57,.23);
    cushion.rotation.x = -.19;
  }
  // Inlaid rug under the occupied desk.
  box(office,p.pine,-3.29,.055,.18,6.84,.04,5.16);
  box(office,p.honey,-3.29,.079,.18,6.58,.012,4.9);
  box(office,p.olive,-3.29,.088,.18,6.49,.012,4.81);
  for(const x of [-6.44,-.14]) box(office,p.mint,x,.101,.18,.028,.013,4.62);
  const station = node(office, 'Watch desk', -3.18,.1,-.46);
  station.rotation.y = .23;
  // Campaign desk: tapered trestles, a pencil drawer and a darker solid edge.
  box(station,p.walnut,0,1.39,1.6,4.66,.14,1.58);
  box(station,p.grain,0,1.487,1.6,4.73,.085,1.64);
  for(const side of [-1,1]) {
    const x = side*1.88;
    for (const z of [1.05,2.15]) beam(station,p.walnut,[x*1.06,.02,z],[x,1.35,z],.14,.14);
    box(station,p.wood,x,.39,1.6,.11,.12,1.26);
  }
  box(station,p.walnut,-1.35,1.18,1.83,.92,.31,.84);
  box(station,p.brass,-1.35,1.19,2.27,.32,.048,.06);
  cyl(station,p.chrome,0,.58,-.32,.13,.83);
  for(let i=0;i<5;i++) {
    const angle = i*2*Math.PI/5;
    const x = .55*Math.cos(angle), z = -.32+.55*Math.sin(angle);
    beam(station,p.black,[0,.32,-.32],[x,.18,z],.095,.1);
    oval(station,p.black,x,.11,z,.114,.112,.105);
  }
  oval(station,p.pine,0,1.01,-.28,.86,.22,.67);
  box(station,p.walnut,0,1.49,-.84,.13,1.3,.09);
  oval(station,p.pine,0,1.76,-.84,.78,.67,.17);

  const monitor = node(station, 'Monitor', -1.53,1.54,1.52);
  monitor.rotation.y = 1.07;
  box(monitor,p.black,0,.035,0,.62,.065,.48);
  box(monitor,p.chrome,0,.32,-.04,.115,.58,.11);
  box(monitor,p.black,0,.81,0,1.42,.89,.13);
  const display = box(monitor,p.screen,0,.81,.071,1.31,.77,.02);
  display.name = 'Themis monitor';
  box(monitor,p.signal,-.38,1.05,.09,.43,.038,.015);
  for(let i=0;i<3;i++) {
    box(monitor,p.mint,-.34,.91-i*.11,.092,[.49,.66,.38][i],.023,.012);
  }
  box(station,p.black,.02,1.56,1.18,1.12,.056,.38);
  for(let i=0;i<3;i++) box(station,p.chrome,.02,1.594,1.06+i*.092,.96,.009,.022);
  const signal = oval(monitor,p.signal,.58,.43,.08,.028,.019,.019);
  signal.name = 'Themis status light';
  const lamp = node(station,'Desk light',1.82,1.54,1.64);
  cyl(lamp,p.pine,0,.04,0,.25,.08);
  beam(lamp,p.brass,[0,.07,0],[.08,.74,0],.039,.039,true);
  beam(lamp,p.brass,[.08,.74,0],[-.31,1.04,0],.037,.037,true);
  mesh(lamp,hemisphere,p.pine,-.34,.92,0,.29,.22,.29);
  oval(lamp,p.glow,-.34,.912,0,.265,.016,.265);
  const journal = node(station,'Desk journal',1.17,1.56,1.78);
  journal.rotation.y = -.19;
  box(journal,p.red,0,0,0,.45,.071,.61);
  box(journal,p.ivory,0,.041,.015,.418,.028,.56);
  box(journal,p.red,0,.064,0,.45,.016,.61);
  cyl(station,p.ivory,-.87,1.68,1.77,.119,.25);
  cyl(station,p.walnut,-.87,1.811,1.77,.103,.008);
  tube(station,p.ivory,[[-.76,1.76,1.77],[-.65,1.76,1.77],[-.65,1.63,1.77],[-.76,1.62,1.77]],.024);

  const ape = node(station,'Themis ape',.08,0,-.34);
  sculpt(ape,p.shirt,[[.94,.22,.22,0],[1.04,.55,.41,-.04],[1.35,.63,.48,-.03],
    [1.85,.84,.49,.005],[2.13,.9,.42,.03],[2.27,.71,.37,.02],[2.37,.38,.29,.04],[2.39,.12,.12,.04]]);
  oval(ape,p.darkFur,0,2.42,.02,.4,.36,.35);
  oval(ape,p.pine,0,1.13,.05,.66,.36,.49);
  for(const side of [-1,1]) {
    const x = side*.46;
    const thigh = oval(ape,p.pine,x,1.01,.4,.31,.28,.58);
    thigh.rotation.y = side*.22;
    const shin = oval(ape,p.olive,side*.58,.59,.72,.205,.46,.21);
    shin.rotation.x = -.17;
    oval(ape,p.walnut,side*.58,.16,.84,.23,.15,.37);
    oval(ape,p.black,side*.58,.074,.88,.24,.055,.38);
  }
  const head = node(ape,'Character head',0,2.88,.12);
  head.userData.articulated = true;
  head.rotation.y = .13;
  sculpt(head,p.fur,[[-.63,.15,.19,.09],[-.56,.47,.38,.035],[-.3,.59,.51,-.015],
    [.05,.67,.59,-.04],[.37,.71,.58,-.08],[.57,.62,.51,-.09],[.74,.46,.38,-.09],[.81,.1,.12,-.09]]);
  const eyes = [];
  for(const side of [-1,1]) {
    const ear = node(head,'Folded ear',side*.696,.1,-.025);
    ear.rotation.z = -side*.16;
    oval(ear,p.fur,0,0,0,.25,.328,.163);
    oval(ear,p.skin,side*.035,-.005,.092,.166,.235,.087);
    oval(ear,p.crease,side*.049,.008,.143,.097,.15,.043);
    tube(ear,p.skin,[[side*.092,-.076,.184],[side*.014,-.11,.193],[-side*.023,-.027,.193],[side*.021,.055,.186]],.027);
    const cheek = oval(head,p.darkFur,side*.495,-.118,.159,.214,.39,.255);
    cheek.rotation.z = -side*.20;
    const socket = oval(head,p.skin,side*.275,.146,.406,.334,.30,.194);
    socket.rotation.z = side*.09;
    oval(head,p.crease,side*.275,.155,.552,.236,.126,.076);
    const eye = node(head,'Character eyelid',side*.274,.15,.606);
    eye.userData.articulated = true;
    eye.rotation.z = side*.052;
    oval(eye,p.ivory,0,0,0,.197,.089,.053);
    oval(eye,p.pupil,.021,-.001,.047,.064,.073,.026);
    oval(eye,p.ivory,.035,.021,.071,.014,.013,.007);
    eyes.push(eye);
    const brow = oval(head,p.darkFur,side*.276,.295,.515,.316,.132,.143);
    brow.rotation.z = side*.128;
    const lid = oval(head,p.skin,side*.274,.216,.613,.204,.066,.061);
    lid.rotation.z = side*.055;
  }
  // The maxilla projects well beyond the eyes; the nose nests into its upper ridge.
  const muzzle = node(head,'Projecting muzzle',0,-.09,.47);
  sculpt(muzzle,p.skin,[[-.485,.16,.15,.13],[-.44,.37,.265,.15],[-.34,.483,.316,.15],
    [-.15,.515,.354,.14],[-.005,.463,.34,.11],[.11,.298,.256,.06],[.18,.1,.13,.02]]);
  oval(head,p.darkFur,0,.022,.682,.233,.147,.144);
  for(const side of [-1,1]) {
    const nose = oval(head,p.pupil,side*.096,.013,.801,.047,.036,.019);
    nose.rotation.z = -side*.46;
  }
  tube(muzzle,p.crease,[[-.40,-.255,.34],[-.27,-.229,.439],[-.05,-.24,.496],[.17,-.245,.478],[.33,-.226,.419],[.414,-.186,.327]],.018);
  oval(muzzle,p.lip,-.005,-.294,.458,.232,.033,.035);
  // A rolled dock cap follows the cranium and leaves the forehead and ears exposed.
  const cap = node(head,'Rust watch cap',-.025,.525,-.076);
  cap.rotation.z = .095;
  sculpt(cap,p.knit,[[-.08,.63,.49,0],[.025,.68,.53,0],[.19,.61,.51,-.018],[.32,.48,.42,-.04],[.425,.25,.24,-.07],[.45,.018,.02,-.08]]);
  sculpt(cap,p.cuff,[[-.084,.625,.49,0],[-.063,.678,.535,0],[.067,.67,.535,-.006],[.092,.64,.508,-.01]]);
  box(cap,p.ivory,.271,-.003,.475,.117,.095,.025).rotation.z = -.03;
  // Long upper arms, pendulous elbows, knuckles and separated fingertips form each typing chain.
  const arms = [];
  for(const side of [-1,1]) {
    const arm = node(ape,'Typing arm',side*.75,2.07,.06);
    arm.userData.articulated = true;
    const sleeve = oval(arm,p.shirt,side*.105,-.113,.028,.32,.33,.32);
    sleeve.rotation.z = side*.41;
    tube(arm,p.fur,[[side*.14,-.18,.055],[side*.25,-.37,.13],[side*.31,-.58,.36],[side*.295,-.62,.48]],.184);
    oval(arm,p.fur,side*.28,-.615,.49,.205,.191,.21);
    tube(arm,p.fur,[[side*.28,-.62,.49],[side*.195,-.63,.74],[-side*.026,-.54,1.07],[-side*.22,-.49,1.26]],.147);
    const wrist = node(arm,'Hand',-side*.27,-.474,1.29);
    wrist.rotation.y = -side*.35;
    oval(wrist,p.skin,0,0,0,.18,.119,.208);
    for(let f=0;f<4;f++) {
      oval(wrist,p.skin,(f-1.5)*.073,-.041,.131+(1-Math.abs(f-1.5))*.037,.051,.069,.141);
    }
    oval(wrist,p.skin,-side*.148,-.025,.064,.082,.072,.123).rotation.y = -side*.4;
    arms.push(arm);
  }
  // Broad, folded tropical leaves with a midrib and a drooping tip.
  const leafPositions = [], leafIndices = [];
  for(let i=0;i<=14;i++) {
    const t = i/14;
    const y = .84*Math.sin(t*Math.PI*.83)+.15*t, z = 1.25*t;
    const breadth = .24*Math.pow(Math.sin(Math.PI*t),.74);
    const slit = (i===6 || i===10) ? .67 : 1;
    leafPositions.push(-breadth*slit,y-breadth*.35,z, 0,y+.014,z, breadth,y-breadth*.42,z-.012);
    if(i<14) {
      const n = i*3;
      leafIndices.push(n,n+1,n+3,n+1,n+4,n+3,n+1,n+2,n+4,n+2,n+5,n+4);
    }
  }
  const leaf = ownGeometry(new THREE.BufferGeometry());
  leaf.setAttribute('position', new THREE.Float32BufferAttribute(leafPositions,3));
  leaf.setIndex(leafIndices);
  leaf.computeVertexNormals();
  function foliage(parent,x,z,size) {
    const plant = node(parent,'Tropical planter',x,.045,z);
    plant.scale.setScalar(size);
    mesh(plant,potForm,p.red,0,.37,0,.43,.73,.43);
    cyl(plant,p.red,0,.72,0,.448,.11);
    cyl(plant,p.walnut,0,.783,0,.4,.02);
    for(let i=0;i<9;i++) {
      const a = i*2.40;
      const length = .82+((i*7)%10)*.055;
      const frond = node(plant,'Leaf stem',0,.77,0);
      frond.rotation.y = a;
      const rise = .34+(i%4)*.14;
      beam(frond,p.fern,[0,0,0],[0,rise,.15],.018,.018,true);
      const blade = mesh(frond,leaf,i%3===0 ? p.frond : p.fern,0,rise,.15,length,.74*length,length);
      blade.rotation.x = -.12-(i%3)*.12;
    }
  }
  foliage(office,-6.60,1.14,1.04);
  foliage(office,-.06,-3.46,.81);
  const fanMount = node(office,'Office wall fan',-1.34,1.91,-4.31);
  box(fanMount,p.walnut,0,0,0,.3,.36,.18);
  const fan = node(fanMount,'Fan rotor',0,.07,.16);
  fan.userData.articulated = true;
  for(let i=0;i<3;i++) {
    const blade = node(fan,'Fan blade');
    blade.rotation.z = i*2*Math.PI/3;
    oval(blade,p.pine,.072,.21,.02,.111,.23,.028).rotation.z = -.35;
  }
  oval(fanMount,p.brass,0,.07,.226,.093,.093,.052);
  const hoop = ownGeometry(new THREE.TorusGeometry(1,.035,6,32));
  mesh(fanMount,hoop,p.walnut,0,.07,.187,.44,.44,.44);

  // First build-out: a scaffold with a scaffold board, cross bracing and a partially clad wall.
  for(const x of [1.07,2.66,4.31,5.97,7.91]) box(rear,p.grain,x,1.81,-4.64,.16,3.58,.19);
  box(rear,p.walnut,4.48,3.65,-4.63,7.04,.2,.24);
  box(rear,p.walnut,4.48,.17,-4.64,7.04,.22,.22);
  for(let row=0;row<5;row++) box(rear,row%3 ? p.mint : p.olive,2.71,.38+.48*row,-4.71,3.43,.47,.12);
  beam(rear,p.grain,[4.45,.29,-4.62],[7.75,3.46,-4.62],.15,.12);
  tablet(rear,6.04,2.29,-4.46,3.04,.59,'Next project',false);
  const scaffold = node(rear,'Scaffold',2.96,.045,-2.66);
  for(const x of [-1.41,1.41]) {
    for(const z of [-.48,.48]) {
      cyl(scaffold,p.chrome,x,1.26,z,.049,2.52);
      cyl(scaffold,p.black,x,.079,z,.118,.1);
    }
    for(const y of [.47,1.13,1.72,2.37]) beam(scaffold,p.chrome,[x,y,-.46],[x,y,.46],.032,.032,true);
  }
  for(const z of [-.48,.48]) {
    beam(scaffold,p.chrome,[-1.4,.21,z],[1.4,1.71,z],.034,.034,true);
    beam(scaffold,p.chrome,[1.4,.21,z],[-1.4,1.71,z],.034,.034,true);
    beam(scaffold,p.chrome,[-1.4,2.4,z],[1.4,2.4,z],.035,.035,true);
  }
  for(const z of [-.3,0,.3]) box(scaffold,p.honey,0,1.77,z,3.05,.105,.285);
  function crate(parent,x,z,size) {
    const crate = node(parent,'Packing crate',x,.055,z);
    crate.scale.setScalar(size);
    box(crate,p.grain,0,.41,0,1.19,.82,.9);
    for(const side of [-1,1]) {
      box(crate,p.honey,side*.50,.416,.46,.115,.84,.05);
      box(crate,p.honey,side*.50,.85,0,.115,.06,.93);
    }
    beam(crate,p.honey,[-.42,.1,.467],[.42,.73,.467],.085,.056);
    for(const y of [.12,.70]) box(crate,p.honey,.606,y,0,.052,.11,.93);
  }
  crate(rear,6.59,-3.39,1.12);
  crate(rear,6.83,-2.30,.78);
  // Second build-out: open floor framing, a barricade and a work lamp.
  box(front,p.walnut,4.53,.23,-.26,7.03,.32,.21);
  for(const x of [1.12,3.03,5.20,7.88]) box(front,p.grain,x,.63,-.26,.145,1.15,.17);
  for(const x of [1.12,2.1,3.03]) box(front,p.grain,x,.17,1.84,.17,.23,3.93);
  for(const z of [.44,2.07,3.46]) box(front,p.wood,2.09,.17,z,1.91,.22,.15);
  const timbers = node(front,'Timber stack',5.56,.069,.74);
  timbers.rotation.y = -.07;
  for(let row=0;row<3;row++) {
    for(let i=0;i<3;i++) box(timbers,row%2===0 ? p.honey : p.grain,i*.03,row*.158+.08,(i-1)*.253,2.5-i*.07,.14,.235);
  }
  const barrier = node(front,'Site barricade',4.96,.05,2.66);
  barrier.rotation.y = -.07;
  for(const x of [-1.29,1.29]) {
    for(const z of [-.35,.35]) beam(barrier,p.walnut,[x,.025,z],[x,1.13,0],.105,.1);
  }
  box(barrier,p.straw,0,.90,.021,3.18,.33,.12);
  for(let i=0;i<7;i++) box(barrier,p.black,-1.30+i*.43,.90,.087,.132,.32,.016).rotation.z = -.44;
  tablet(barrier,0,1.30,.025,2.52,.43,'More to come');
  const workLight = node(front,'Tripod work light',7.06,.052,1.39);
  for(let i=0;i<3;i++) {
    const a = i*Math.PI*2/3;
    beam(workLight,p.chrome,[.48*Math.cos(a),.038,.48*Math.sin(a)],[0,.53,0],.034,.034,true);
  }
  cyl(workLight,p.straw,0,.92,0,.045,1.36);
  box(workLight,p.black,0,1.59,0,.62,.41,.17);
  box(workLight,p.glow,0,1.59,.091,.50,.29,.028);
  tablet(base,-3.60,-.28,5.267,3.87,.37,'WATCH CLUB');

  // Batch static repeats per room and per animated joint. A room's batch remains pickable as one object.
  function batch(root) {
    root.updateWorldMatrix(true,true);
    const inverse = root.matrixWorld.clone().invert();
    const repeats = new Map();
    function collect(parent) {
      for(const child of [...parent.children]) {
        if(child.userData.articulated) {
          batch(child);
        } else if (child.isMesh && !child.name) {
          const key = child.geometry.uuid + child.material.uuid + child.castShadow;
          if(!repeats.has(key)) repeats.set(key,[]);
          repeats.get(key).push(child);
        } else {
          collect(child);
        }
      }
    }
    collect(root);
    const local = new THREE.Matrix4();
    for(const instances of repeats.values()) {
      if(instances.length<2) continue;
      const first = instances[0];
      const packed = new THREE.InstancedMesh(first.geometry,first.material,instances.length);
      packed.castShadow = first.castShadow;
      packed.receiveShadow = true;
      instances.forEach((part,i) => {
        packed.setMatrixAt(i,local.multiplyMatrices(inverse,part.matrixWorld));
        part.removeFromParent();
      });
      packed.computeBoundingSphere();
      root.add(packed);
      batches.push(packed);
    }
  }
  batch(base);
  for(const room of rooms) {
    batch(room.object);
    room.object.traverse(object => {
      if(object.isMesh) room.hitObjects.push(object);
    });
    delete room.object;
  }
  const signals = {
    watching: ['#a7c195','#284939'],
    attention: ['#ffb761','#644126'],
    stale: ['#c4aa82','#49483c'],
    unavailable: ['#e79178','#563b32'],
    setup: ['#a0b5c2','#354952'],
  };
  function setStatus(state) {
    const [lampColor,screenColor] = signals[Object.hasOwn(signals,state) ? state : 'unavailable'];
    p.signal.color.set(lampColor);
    p.signal.emissive.set(lampColor);
    p.screen.color.set(screenColor);
    p.screen.emissive.set(screenColor);
  }
  setStatus('setup');
  function tick(timeSeconds, {motion = true} = {}) {
    if(!motion) return;
    head.rotation.y = .13+.095*Math.sin(timeSeconds*.64);
    head.rotation.x = .027+.035*Math.sin(timeSeconds*.88);
    head.rotation.z = .025*Math.cos(timeSeconds*.71);
    const phase = timeSeconds%4.8;
    const openness = 1-.95*Math.max(0,1-Math.abs(phase-2.91)/.12);
    eyes.forEach(eye => { eye.scale.y = openness; });
    arms.forEach((arm,i) => {
      arm.rotation.x = -.025+.035*Math.sin(timeSeconds*4.7+i*2.1);
      arm.rotation.z = .014*Math.sin(timeSeconds*3.2+i*1.4);
    });
    fan.rotation.z = -timeSeconds*1.7;
  }
  let disposed = false;
  function dispose() {
    if(disposed) return;
    disposed = true;
    for(const batch of batches) batch.dispose();
    for(const texture of textures) texture.dispose();
    for(const mat of materials) mat.dispose();
    for(const geometry of geometries) geometry.dispose();
    group.clear();
  }
  return {group,rooms,tick,setStatus,dispose};
}
