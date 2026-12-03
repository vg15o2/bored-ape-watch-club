import assert from 'node:assert/strict';
import test from 'node:test';
import * as THREE from '../assets/vendor/three/three.module.js';
import {buildClub} from '../club-world.js';

test('three distinct rooms fit the cutaway and each focus view hits its own room', () => {
  const club = buildClub(THREE);
  try {
    assert.deepEqual(club.rooms.map(({id,label}) => [id,label]), [
      ['themis','Themis'], ['project-two','Next project'], ['project-three','More to come'],
    ]);
    const bounds = new THREE.Box3().setFromObject(club.group, true);
    const size = bounds.getSize(new THREE.Vector3());
    assert.ok(size.x >= 15 && size.x <= 18);
    assert.ok(size.z >= 10 && size.z <= 12);
    assert.ok(size.y >= 4 && size.y <= 6);
    const pickables = club.rooms.flatMap(room => room.hitObjects);
    assert.equal(new Set(pickables).size, pickables.length);
    for (const room of club.rooms) {
      assert.ok(room.hitObjects.every(object => object.isMesh));
      assert.ok(bounds.containsPoint(room.center));
      const direction = room.center.clone().sub(room.camera).normalize();
      const [first] = new THREE.Raycaster(room.camera,direction).intersectObjects(pickables,false);
      assert.ok(first && room.hitObjects.includes(first.object), room.id);
    }
  } finally {
    club.dispose();
  }
});

test('head, hands, blink and fan animate and preserve their pose when motion pauses', () => {
  const club = buildClub(THREE);
  try {
    const head = club.group.getObjectByName('Character head');
    const arm = club.group.getObjectByName('Typing arm');
    const eye = club.group.getObjectByName('Character eyelid');
    const fan = club.group.getObjectByName('Fan rotor');
    const pose = () => [head.rotation.y,arm.rotation.x,eye.scale.y,fan.rotation.z];
    club.tick(.5,{motion:true});
    const open = pose();
    club.tick(2.91,{motion:false});
    assert.deepEqual(pose(),open);
    club.tick(2.91,{motion:true});
    assert.ok(pose().every((value,i) => value !== open[i]));
    assert.ok(eye.scale.y < .1);
  } finally {
    club.dispose();
  }
});

test('monitor and lamp reflect every supported report state and use a safe default', () => {
  const club = buildClub(THREE);
  try {
    const lamp = club.group.getObjectByName('Themis status light').material;
    const screen = club.group.getObjectByName('Themis monitor').material;
    function colors(state) {
      club.setStatus(state);
      return [lamp.emissive.getHexString(),screen.color.getHexString()];
    }
    const states = ['watching','attention','stale','unavailable','setup'];
    const pairs = states.map(colors);
    for(const index of [0,1]) assert.equal(new Set(pairs.map(p => p[index])).size,5);
    assert.deepEqual(colors('unknown'),colors('unavailable'));
  } finally {
    club.dispose();
  }
});

test('disposal releases shared geometry, materials and instance buffers once', () => {
  const club = buildClub(THREE);
  const resources = new Set();
  club.group.traverse(object => {
    if(object.isMesh) {
      resources.add(object.geometry);
      resources.add(object.material);
    }
    if(object.isInstancedMesh) resources.add(object);
  });
  const disposed = [];
  for(const resource of resources) resource.addEventListener('dispose', () => disposed.push(resource));
  club.dispose();
  club.dispose();
  assert.deepEqual(new Set(disposed),resources);
  assert.equal(disposed.length,resources.size);
  assert.equal(club.group.children.length,0);
});
