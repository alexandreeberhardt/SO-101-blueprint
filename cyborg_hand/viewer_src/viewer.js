import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color("#e9edf2");
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.45;
const sun = new THREE.DirectionalLight("#ffffff", 1.5);
sun.position.set(-1, 0.9, -0.3);
scene.add(sun);

const camera = new THREE.PerspectiveCamera(32, 1, 0.01, 10);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.minDistance = 0.15;
controls.maxDistance = 3;

function resize() {
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
}

const bytes = Uint8Array.from(atob(window.GLB_BASE64), (c) => c.charCodeAt(0));
new GLTFLoader().parse(bytes.buffer, "", (gltf) => {
  scene.add(gltf.scene);
  const sphere = new THREE.Box3().setFromObject(gltf.scene).getBoundingSphere(new THREE.Sphere());
  const views = { ensemble: [-0.72, 0.5, -0.62], dessus: [0, 1, 0.001], pouce: [-1, 0, 0], dessous: [-0.4, -0.8, -0.4] };
  function show(name) {
    const fit = Math.min(1, camera.aspect);
    const distance = (sphere.radius / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2)) / fit) * (name === "ensemble" && camera.aspect > 1.2 ? 0.8 : 1);
    controls.target.copy(sphere.center);
    camera.position.copy(sphere.center).addScaledVector(new THREE.Vector3(...views[name]).normalize(), distance);
    controls.update();
  }
  document.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => show(b.dataset.view)));
  show(views[location.hash.slice(1)] ? location.hash.slice(1) : "ensemble");
  document.title = "Cyborg Hand 3D";
});

addEventListener("resize", resize);
resize();
renderer.setAnimationLoop(() => {
  controls.update();
  renderer.render(scene, camera);
});
