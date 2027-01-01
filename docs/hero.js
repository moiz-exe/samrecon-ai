// A calm network of glowing nodes in the background. Purely decorative —
// it does not represent a real scan. Degrades silently if three.js fails to load.
(function () {
  if (typeof THREE === "undefined") return;
  const canvas = document.getElementById("hero-canvas");
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.1, 100);
  camera.position.z = 14;

  function resize() {
    renderer.setSize(innerWidth, innerHeight);
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
  }
  resize();
  addEventListener("resize", resize);

  const COUNT = 90;
  const positions = new Float32Array(COUNT * 3);
  for (let i = 0; i < COUNT; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 22;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 14;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 10;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  const points = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0x3fd0e0, size: 0.09 }));
  scene.add(points);

  const lineGeo = new THREE.BufferGeometry();
  const linePositions = [];
  for (let i = 0; i < COUNT; i++) {
    for (let j = i + 1; j < COUNT; j++) {
      const dx = positions[i * 3] - positions[j * 3];
      const dy = positions[i * 3 + 1] - positions[j * 3 + 1];
      const dz = positions[i * 3 + 2] - positions[j * 3 + 2];
      if (dx * dx + dy * dy + dz * dz < 9) {
        linePositions.push(positions[i * 3], positions[i * 3 + 1], positions[i * 3 + 2],
                           positions[j * 3], positions[j * 3 + 1], positions[j * 3 + 2]);
      }
    }
  }
  lineGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(linePositions), 3));
  const lines = new THREE.LineSegments(lineGeo, new THREE.LineBasicMaterial({ color: 0x3fd0e0, transparent: true, opacity: 0.12 }));
  scene.add(lines);

  let mouseX = 0, mouseY = 0;
  addEventListener("mousemove", e => {
    mouseX = (e.clientX / innerWidth - 0.5) * 2;
    mouseY = (e.clientY / innerHeight - 0.5) * 2;
  });

  (function animate() {
    requestAnimationFrame(animate);
    const t = Date.now() * 0.0001;
    points.rotation.y = t + mouseX * 0.3;
    points.rotation.x = mouseY * 0.15;
    lines.rotation.copy(points.rotation);
    renderer.render(scene, camera);
  })();
})();
