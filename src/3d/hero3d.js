// 元ソース。編集したら次で src/assets/hero3d.js を作り直す：
//   npm i --no-save three@0.170.0 esbuild && npx esbuild src/3d/hero3d.js --bundle --minify --format=esm --legal-comments=none --outfile=src/assets/hero3d.js
// トップのHERO：人形の3Dモデルを回転表示（ドラッグで好きな角度から見られる）
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const box = document.querySelector('.hero-photo[data-model]');
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function start() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const canvas = renderer.domElement;
  canvas.className = 'hero-3d';
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', 'TOM TED TODの3Dモデル。ドラッグで回転できます。');

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.01, 50);
  camera.position.set(0, 0.55, 2.85);

  // 黒い身体に蛍光グリーンとピンクの縁取りが乗るライティング
  scene.add(new THREE.HemisphereLight(0x9fffa0, 0x0a0010, 0.6));
  const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(1.5, 2, 2.5); scene.add(key);
  const rimG = new THREE.DirectionalLight(0x39ff14, 5); rimG.position.set(-2.5, 1.2, -1.5); scene.add(rimG);
  const rimP = new THREE.DirectionalLight(0xff2d78, 3.5); rimP.position.set(2.5, 0.4, -2); scene.add(rimP);

  const controls = new OrbitControls(camera, canvas);
  controls.target.set(0, 0.5, 0);
  controls.enableZoom = false;
  controls.enablePan = false;
  controls.enableDamping = true;
  controls.autoRotate = !reduce;
  controls.autoRotateSpeed = 2.2;
  controls.minPolarAngle = Math.PI * 0.12;
  controls.maxPolarAngle = Math.PI * 0.82;
  canvas.style.touchAction = 'pan-y'; // スマホでは縦スクロールを邪魔しない（横スワイプで回転）

  let resumeTimer;
  controls.addEventListener('start', () => { controls.autoRotate = false; clearTimeout(resumeTimer); box.classList.add('is-touched'); });
  controls.addEventListener('end', () => { if (!reduce) resumeTimer = setTimeout(() => (controls.autoRotate = true), 2500); });

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  loader.load(box.dataset.model, (gltf) => {
    const material = new THREE.MeshPhysicalMaterial({ color: 0x0d0f0d, roughness: 0.38, metalness: 0.1, clearcoat: 0.6, clearcoatRoughness: 0.3 });
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return;
      if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals();
      o.material = material;
    });
    scene.add(gltf.scene);
    box.insertBefore(canvas, box.firstChild);
    resize();
    box.classList.add('has-3d');
    renderer.setAnimationLoop(tick);
  }, undefined, () => { document.documentElement.classList.remove('wait-3d'); /* 読み込めなければ写真に戻す */ });

  function resize() {
    const w = box.clientWidth, h = box.clientHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    // 縦長の画面でも全身が入るように距離を調整
    camera.position.setLength(camera.aspect < 0.75 ? 3.4 / Math.max(camera.aspect, 0.5) * 0.75 : 2.85);
    camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', resize);

  // 画面外では描画を止める
  let visible = true;
  new IntersectionObserver(([e]) => (visible = e.isIntersecting)).observe(box);
  const clock = new THREE.Clock();
  function tick() {
    if (!visible) return;
    const t = clock.getElapsedTime();
    if (!reduce) scene.children.at(-1).position.y = Math.sin(t * 1.1) * 0.015; // ふわっと浮遊
    controls.update();
    renderer.render(scene, camera);
  }
}

if (box && window.WebGLRenderingContext) {
  try { start(); } catch (e) { document.documentElement.classList.remove('wait-3d'); }
}
