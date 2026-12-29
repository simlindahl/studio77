import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
const $ = (s) => document.querySelector(s), c = $("canvas"), renderer = new T.WebGLRenderer({ canvas: c, antialias: true, alpha: true, preserveDrawingBuffer: true }), scene = new T.Scene(), cam = new T.OrthographicCamera(-4, 4, 4, -4, 0.1, 80);
scene.environment = new T.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.58;
function put(o, p, x2 = 0, y = 0, z = 0) {
  p.add(o);
  o.position.set(x2, y, z);
  return o;
}
const group = (p, ...v) => put(new T.Group(), p, ...v), V = (...v) => new T.Vector3(...v), M = (color, metalness = 0, roughness = 0.55) => new T.MeshStandardMaterial({ color, metalness, roughness }), brass = M(16758603, 0.82, 0.24), orange = M(13387015, 0.36, 0.25), black = M(1314326), glass = M(1248785, 0.32, 0.28), ivory = M(16638641), fur = M(2625810), blue = M(1578294), yellow = M(16225797), red = M(14304554);
let seed = 1977;
function rand() {
  seed = 1664525 * seed + 1013904223 >>> 0;
  return seed / 4294967296;
}
function cloth(mat, amount, weave) {
  const N = 512, pixels = new Uint8Array(N * N * 4);
  for (let j = 0; j < N * N; j++) {
    let v = Math.min(255, 255 * (1 - amount * rand() + weave * Math.sin(j * 1.6) * Math.sin(Math.floor(j / N) * 1.6)));
    pixels.set([v, v, v, 255], j * 4);
  }
  let tex = new T.DataTexture(pixels, N, N);
  tex.needsUpdate = true;
  tex.minFilter = T.LinearMipMapLinearFilter;
  tex.magFilter = T.LinearFilter;
  tex.generateMipmaps = true;
  tex.wrapS = tex.wrapT = T.RepeatWrapping;
  mat.map = tex;
  mat.bumpMap = tex;
  mat.bumpScale = 24e-4;
}
cloth(blue, 0.78, 0.26);
cloth(ivory, 0.32, 0.13);
cloth(yellow, 0.49, 0.18);
cloth(orange, 0.19, 0.01);
blue.color.set(2169922);
blue.roughness = 0.85;
blue.onBeforeCompile = (s) => {
  s.fragmentShader = s.fragmentShader.replace("#include <opaque_fragment>", "outgoingLight += vec3(.105,.074,.12)*pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);\n#include <opaque_fragment>");
};
renderer.toneMapping = T.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.88;
for (let mat of [blue, ivory, yellow, orange]) {
  const old2 = mat.onBeforeCompile;
  mat.onBeforeCompile = (shader) => {
    old2.call(mat, shader);
    shader.vertexShader = "varying vec3 localP;\n" + shader.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nlocalP=position;");
    shader.fragmentShader = "varying vec3 localP;\n" + shader.fragmentShader.replace("#include <color_fragment>", "#include <color_fragment>\nfloat nap=fract(sin(dot(floor(localP*160.),vec3(19.113,31.12,47.73)))*3513.11);diffuseColor.rgb*=1.+(nap-.5)*" + (mat === blue ? ".85" : mat === orange ? ".28" : ".42") + ";");
  };
}
function shell(p, mat, x2, rx, ry, rings, n = 4) {
  let arr = [], uv = [], idx = [], N = 112;
  for (let [j, [k, z]] of rings.entries()) for (let h = 0; h < N; h++) {
    let a = h * 2 * Math.PI / N, X = Math.cos(a), Y = Math.sin(a), s = k / (Math.abs(X) ** n + Math.abs(Y) ** n) ** (1 / n);
    arr.push(rx * s * X, ry * s * Y, z);
    uv.push(0.5 + 0.5 * s * X, 0.5 + 0.5 * s * Y);
    let u2 = j * N + h, v = j * N + (h + 1) % N;
    if (j) idx.push(u2 - N, v - N, v, u2 - N, v, u2);
  }
  let geo = new T.BufferGeometry();
  geo.setAttribute("position", new T.Float32BufferAttribute(arr, 3));
  geo.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return put(new T.Mesh(geo, mat), p, x2);
}
function curl(parent, d) {
  let path = new T.CatmullRomCurve3([[0, 0], [0.22, 0.018], [0.46, -0.064], [0.71, -0.107], [0.904, -0.034], [0.96, 0.122], [0.869, 0.196], [0.798, 0.13]].map(([x2, y]) => V(x2 * d, y, 0)));
  let pts2 = [], col = [], tone = [1445130, 3349267, 2561811, 5321512, 6899510, 1773840].map((x2) => new T.Color(x2)), N = 52;
  let center = [], rad = [], axis = [];
  for (let j = 0; j <= N; j++) {
    let a = j / N;
    center.push(path.getPoint(a));
    let tangent = path.getTangent(a);
    axis.push(V(-tangent.y * d, tangent.x * d, 0));
    rad.push(0.21 * (1 - a) ** 0.87 * Math.min(1, 0.48 + 5 * a) + 7e-3);
  }
  for (let j = 0; j < 390; j++) {
    let a = rand() * 6.28, dist = j < 315 ? Math.sqrt(rand()) : 1 + 0.12 * rand(), color = tone[Math.floor(rand() * tone.length)], start = Math.floor(rand() * 4), end = N - Math.floor(rand() * 6);
    let prev2;
    for (let h = start; h <= end; h++) {
      let angle = a + h * 0.014, r = rad[h] * dist + 9e-3 * (rand() - 0.5), q = center[h].clone().addScaledVector(axis[h], r * Math.cos(angle));
      q.z = 0.84 * r * Math.sin(angle);
      if (prev2) {
        pts2.push(...prev2.toArray(), ...q.toArray());
        let l = 0.64 + 0.54 * rand() + q.y;
        for (let b = 0; b < 2; b++) col.push(color.r * l, color.g * l, color.b * l);
      }
      prev2 = q;
    }
  }
  let geo = new T.BufferGeometry();
  geo.setAttribute("position", new T.Float32BufferAttribute(pts2, 3));
  geo.setAttribute("color", new T.Float32BufferAttribute(col, 3));
  put(new T.LineSegments(geo, new T.LineBasicMaterial({ vertexColors: true, toneMapped: false })), parent);
  ball(parent, fur, d * 0.282, -0.023, 0, 0.323, 0.124, 0.111).rotation.z = -d * 0.19;
}
let ballG = new T.SphereGeometry(1, 28, 18);
function ball(p, m, x2, y, z, w, h = w, d = w) {
  let o = put(new T.Mesh(ballG, m), p, x2, y, z);
  o.scale.set(w, h, d);
  return o;
}
function box(p, m, x2, y, z, w, h, d, r) {
  return put(new T.Mesh(new RoundedBoxGeometry(w, h, d, 4, r), m), p, x2, y, z);
}
function tube(p, m, r, ...pts2) {
  return put(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts2.map((a) => V(...a))), 20, r, 9), m), p);
}
function stick(o, a, b) {
  o.position.lerpVectors(a, b, 0.5);
  o.scale.y = a.distanceTo(b) * 0.5 + 0.158;
  o.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize());
}
const root = group(scene), hips = group(root, 0, -1.34), body = group(hips), head = group(body, 0, 2.18), eyes = [], arms = [], ants = [], whisk = [];
shell(head, orange, 0, 1.66, 1.29, [[0, -0.8], [0.8, -0.8], [0.9, -0.76], [0.97, -0.63], [1, -0.38], [1, 0.4], [0.985, 0.57], [0.952, 0.69], [0.9, 0.777], [0.82, 0.82], [0, 0.824]], 3.65);
shell(head, brass, -0.176, 1.324, 1.114, [[0.99, 0.645], [1, 0.81], [0.991, 0.866], [0.966, 0.902], [0.942, 0.9], [0.925, 0.878], [0.9, 0.81]], 3.8);
shell(head, glass, -0.176, 1.255, 1.05, Array.from({ length: 26 }, (_, j) => {
  let r = 1 - j / 25;
  return [r, 1.014 - 0.142 * r * r];
}), 3.8);
glass.envMapIntensity = 0.052;
glass.roughness = 0.33;
let face = group(head, -0.18, 0, 1.014);
for (let j = 0; j < 6; j++) box(head, black, 1.295, 0.28 + j * 0.086, 0.825, 0.32, 0.05, 0.04, 0.019);
for (let y of [-0.54, -0.055]) {
  ball(head, brass, 1.3, y, 0.84, 0.19, 0.19, 0.14);
  box(head, black, 1.3, y, 0.975, 0.19, 0.027, 0.02, 0.01).rotation.z = 0.8;
}
for (let j = 0; j < 6; j++) box(head, black, 1.622, 0.42 - j * 0.14, 0, 0.026, 0.067, 0.58, 0.012);
ball(head, brass, 0, 1.24, 0, 0.35, 0.16, 0.29);
const piping = M(16170870, 0.27, 0.54), satin = M(2629700, 0.12, 0.48), shoe = M(1314326, 0.26, 0.23), stitch = M(12029280), cotton = M(16772046);
cloth(cotton, 0.44, 0.2);
for (const [k, material] of [blue, orange, ivory, yellow].entries()) material.customProgramCacheKey = () => String(k) + "tailor";
function tailor(p, mat, fn, N = 56, K = 40) {
  let g = new T.BufferGeometry(), v = [], uv = [], index = [], crease = [];
  for (let a = 0; a <= N; a++) for (let j = 0; j <= K; j++) {
    let t2 = a / N, ang = j / K * Math.PI * 2, [x2, y, z, b = 0] = fn(t2, ang);
    v.push(x2, y, z);
    crease.push(x2 * (1 + b), y, z * (1 + b));
    uv.push(j / K, t2);
    let n = a * (K + 1) + j;
    if (j * a) index.push(n - K - 2, n - 1, n, n - K - 2, n, n - K - 1);
  }
  g.setIndex(index);
  g.setAttribute("position", new T.Float32BufferAttribute(v, 3));
  g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  g.morphAttributes.position = [new T.Float32BufferAttribute(crease, 3)];
  return put(new T.Mesh(g, mat), p);
}
function sleeve(lower) {
  let o = tailor(body, blue, (t2, a) => {
    let s = Math.sin(a), q = Math.cos(a), r = lower ? 0.248 - 0.037 * t2 : 0.285 - 0.038 * t2;
    let k = lower ? t2 : 1 - t2;
    let fold = Math.sin(38 * k + 2.7 * s) + 0.5 * Math.sin(59 * k - 2 * q);
    let f = fold * Math.exp(-4 * k) + 0.43 * Math.sin(35 * k - 3 * s) * Math.exp(-5 * (1 - k));
    r *= (1 + 0.092 * f + 0.022 * Math.sin(a * 7 + t2 * 3)) * Math.min(1, Math.sqrt(Math.min(t2, 1 - t2) * 10));
    return [r * q, t2 * 2 - 1, r * s, 0.09 * f];
  }, 64, 32);
  return o;
}
function panel(p, points, z, mat, depth = 0.03) {
  let s = new T.Shape(points.map(([x2, y]) => new T.Vector2(x2, y)));
  return put(new T.Mesh(new T.ExtrudeGeometry(s, { depth, bevelSegments: 3, bevelThickness: 0.012, bevelSize: 0.014 }), mat), p, 0, 0, z);
}
tailor(body, blue, (t2, a) => {
  let y = t2 * 1.52 - 0.26, x2 = Math.cos(a), z = Math.sin(a), k = Math.min(1, Math.sqrt(19 * Math.min(t2, 1 - t2)));
  let f = 0.021 * Math.sin(32 * t2 + 3 * x2) * Math.exp(-5 * t2) + 0.014 * Math.sin(19 * t2 - 6 * x2) * x2 * x2;
  return [x2 * (0.865 - 0.12 * Math.sin(t2 * 3.1) + f) * k, y + 0.042 * x2 * x2, z * (0.525 + f + 0.035 * Math.sin(t2 * 3)) * k];
});
panel(body, [[-0.38, 1.12], [0.38, 1.12], [0, 0.196]], 0.557, cotton);
for (let y of [0.44, 0.647, 0.822]) ball(body, black, 0, y, 0.612, 0.038);
for (let y of [0.124, -0.086]) ball(body, satin, 0, y, 0.586, 0.065, 0.065, 0.033);
for (let d of [-1, 1]) {
  tube(body, piping, 0.012, [d * 0.795, -0.179, 0.18], [d * 0.63, -0.19, 0.374], [d * 0.42, -0.19, 0.479], [d * 0.16, -0.18, 0.54], [d * 0.025, -0.093, 0.551]);
}
let grin = group(face, 0, -0.44, 0.04);
tube(grin, ivory, 0.028, [-0.32, 0, 0], [-0.215, -0.178, 0], [0, -0.248, 0], [0.215, -0.178, 0], [0.32, 0, 0]);
const mouth = ball(face, black, 0, -0.52, 0.012, 0.32, 0.19, 0.055), tongue = ball(face, red, 0, -0.61, 0.062, 0.17, 0.08, 0.019);
for (let d of [-1, 1]) {
  let a = group(head, d * 0.13, 1.3);
  tube(a, brass, 0.032, [0, 0, 0], [0, 0.49, 0], [0, 0.98, 0]);
  ball(a, brass, 0, 1, 0, 0.093);
  ants.push(a);
  let e = group(face, d * 0.421, 0.196);
  ball(e, ivory, 0, 0, 0, 0.246, 0.343, 0.06);
  let pupil = group(e, 0, 0, 0.056);
  ball(pupil, black, 0, 0, 0, 0.105, 0.17, 0.032);
  ball(pupil, ivory, -0.023, 0.074, 0.032, 0.025);
  let brow = group(face, d * 0.43, 0.65);
  tube(brow, ivory, 0.05, [-0.17, 0, 0.02], [0, 0.062, 0.02], [0.17, 0, 0.02]);
  for (let j of [-1, 1]) ball(brow, ivory, j * 0.17, 0, 0.02, 0.048);
  let lid = group(face, d * 0.43, 0.19);
  tube(lid, ivory, 0.036, [-0.19, 0, 0.02], [0, 0.09, 0.02], [0.19, 0, 0.02]);
  eyes.push({ e, pupil, brow, lid, d });
  let w = group(face, 0, -0.203, 0.165);
  whisk.push(w);
  curl(w, d);
  let leg = tailor(hips, blue, (t2, a2) => {
    let r = (0.283 + 0.057 * t2) * (1 + 0.067 * Math.sin(t2 * 34 + 2 * Math.cos(a2)) * (1 - t2) + 0.03 * Math.sin(18 * t2 - 4 * Math.sin(a2)));
    return [Math.cos(a2) * r, 1.23 * t2 - 1.29, Math.sin(a2) * r * 1.14];
  });
  leg.position.x = d * 0.351;
  tube(hips, piping, 0.012, [d * 0.641, -1.23, 0.05], [d * 0.655, -0.82, 0.05], [d * 0.694, -0.18, 0.05]);
  ball(hips, shoe, d * 0.381, -1.356, 0.144, 0.35, 0.192, 0.562);
  box(hips, black, d * 0.381, -1.49, 0.163, 0.69, 0.096, 1.01, 0.047);
  for (let y of [0, 0.08, 0.16]) tube(hips, black, 0.019, [d * 0.381 - 0.155, -1.2, 0.18 + y], [d * 0.381, -1.159, 0.174 + y], [d * 0.381 + 0.155, -1.2, 0.18 + y]);
  let edge2 = [[0.48, 1.137], [0.638, 0.951], [0.45, 0.857], [0.596, 0.79], [0.016, 0.156]].map(([x2, y]) => [d * x2, y]);
  panel(body, [[d * 0.303, 1.126], ...edge2], 0.58, satin);
  for (let n = 1; n < edge2.length; n++) {
    let [x2, y] = edge2[n - 1], [a2, b] = edge2[n];
    tube(body, piping, 0.018, [x2, y, 0.634], [(x2 + a2) / 2, (y + b) / 2, 0.638], [a2, b, 0.634]);
  }
  box(body, blue, d * 0.525, 0.044, 0.427, 0.394, 0.12, 0.099, 0.048).rotation.z = d * 0.075;
  if (d > 0) {
    panel(body, [[0.399, 0.51], [0.527, 0.641], [0.551, 0.58], [0.654, 0.61], [0.693, 0.53]], 0.49, cotton);
    box(body, blue, 0.54, 0.508, 0.518, 0.35, 0.083, 0.061, 0.03).rotation.z = 0.085;
  }
  ball(body, yellow, d * 0.212, 0.955, 0.689, 0.231, 0.179, 0.119).rotation.z = d * 0.207;
  for (let k of [-1, 1]) tube(body, yellow, 0.018, [d * 0.097, 0.96, 0.78], [d * 0.208, 0.963 + 0.042 * k, 0.801], [d * 0.358, 0.975 + 0.09 * k, 0.757]);
  let upper = sleeve(false), lower = sleeve(true), hand = group(body), fingers = [];
  let cuff = group(body);
  box(cuff, cotton, 0, 0, 0, 0.397, 0.138, 0.37, 0.067);
  ball(cuff, brass, 0, 0, 0.187, 0.041);
  ball(hand, cotton, 0, 0, 0, 0.263, 0.236, 0.153);
  let thumb = group(hand, -d * 0.185, 0, 0.08);
  ball(thumb, cotton, 0, 0.074, 0.022, 0.104, 0.18, 0.103);
  for (let j = 0; j < 4; j++) {
    let f = group(hand, (j - 1.5) * 0.117, 0.102), len = [0.153, 0.173, 0.16, 0.123][j];
    ball(f, cotton, 0, len * 0.54, 0, 0.083, len * 0.83, 0.089);
    let tip = group(f, 0, len, 0);
    ball(tip, cotton, 0, len * 0.47, 0, 0.078, len * 0.87, 0.083);
    fingers.push({ f, tip });
  }
  arms.push({ cuff, thumb, elbow: ball(body, blue, 0, 0, 0, 0.242), upper, lower, hand, fingers, d });
}
ball(body, yellow, 0, 0.959, 0.757, 0.136);
const mic = group(arms[0].hand, 0, 0, 0.127);
box(mic, brass, 0, 0.1, 0, 0.078, 1.1, 0.078, 0.03);
box(mic, brass, 0, 0.68, 0, 0.394, 0.57, 0.37, 0.164);
for (let j = 0; j < 5; j++) box(mic, black, 0, 0.53 + j * 0.075, 0.182, 0.312, 0.032, 0.026, 0.01);
let card = group(arms[1].hand, -0.394, 0.225, 0.053);
box(card, ivory, 0, 0, 0, 1.1, 0.72, 0.061, 0.05);
for (let d of [-1, 1]) {
  box(card, orange, d * 0.165, -0.18, 0.04, 0.301, 0.083, 0.01, 4e-3);
  box(card, orange, d * 0.165, 0.014, 0.04, 0.084, 0.44, 0.012, 4e-3).rotation.z = -0.42;
}
let bun = group(arms[0].hand, 0, 0.272, 0.01);
ball(bun, M(13460502), 0, 0, 0, 0.361, 0.271, 0.288);
let pts = [];
for (let j = 0; j < 70; j++) {
  let t2 = j * 0.24;
  pts.push([0.018 * t2 * Math.cos(t2), 0.013 * t2 * Math.sin(t2), 0.288 - 4e-4 * t2 * t2]);
}
tube(bun, M(8860681), 0.024, ...pts);
const poses = [[0.1, 0.14, 0, 1, 0.19, -2.02, 1.52, 2.4, 1.36], [-0.12, 0.33, -1, 0.49, 0.032, 0.44, 0.84, -0.45, 0.59], [0, 0, 0, 1.15, 0.282, -1.34, 1.96, 1.35, 1.96], [-0.19, -0.4, 1, 0.64, 0.04, -0.96, 0.21, 0.22, 1.32], [0.16, 0.19, 0, 0, 0.273, -0.39, 0.55, 0.39, 0.55], [0.23, -0.27, 1, 0.85, 0.115, -1.76, 2.16, 0.44, 0.59], [0.24, 0.23, 1, 0.82, 0.04, -1.45, 2.01, 1.09, 1.1], [0, 0, 0, 0.84, 0.03, -0.21, 0.688, 0.21, 0.688], [0, 0, 0, 1, 0.22, -2.14, 1.87, 2.14, 1.87], [-0.067, 0.06, -1, 0.63, 0.1, -0.28, 1.27, 0.8, 0.42], [0.07, -0.1, 0, 0, 0.26, -1.99, 2.95, 1.99, 2.95], [0.11, -0.17, 0, 0, 0.08, 0.28, 0.84, 2.18, 0.54]];
let i = 0, u = 0, t = 0, yaw = -0.23, zoom = true, run = true, loop = true, old = poses[0], pose = old, prev = 0, vel = 0, flex = 0;
let x;
c.onpointerdown = (e) => {
  x = e.clientX;
  c.setPointerCapture(e.pointerId);
};
c.onpointermove = (e) => {
  if (c.hasPointerCapture(e.pointerId)) {
    yaw += (e.clientX - x) * 0.012;
    x = e.clientX;
  }
};
let confetti = Array.from({ length: 42 }, (_, j) => box(root, j % 2 ? brass : orange, 0, 0, 0, 0.08, 0.15, 0.025, 0.01));
let blush = group(face), spirals = group(face), crumbs = group(face);
for (let d of [-1, 1]) {
  for (let j = 0; j < 3; j++) tube(blush, M(15689040), 0.018, [0.78 * d + j * 0.065, -0.115, 0.04], [0.78 * d + 0.045 + j * 0.065, -0.017, 0.04]);
  let path = [];
  for (let j = 0; j < 85; j++) {
    let a = j * 0.224;
    path.push([d * 0.421 + 26e-4 * j * Math.cos(a), 0.21 + 26e-4 * j * Math.sin(a), 0.12]);
  }
  tube(spirals, black, 0.016, ...path);
}
for (let j = 0; j < 13; j++) {
  let m = j % 3 ? ivory : yellow;
  ball(crumbs, m, -0.61 + rand() * 0.63, -0.23 - rand() * 0.13, 0.346, 0.011 + 0.015 * rand());
  let a = rand() * 6.28, r = rand() * 0.22;
  ball(bun, m, r * Math.cos(a), r * Math.sin(a), 0.29 - r * r, 0.024);
}
let bars = Array.from({ length: 24 }, (_, j) => box(face, new T.MeshBasicMaterial({ color: 16777215, transparent: true, opacity: 0.65 }), 0, j * 0.067 - 0.79, 0.105, 1, 0.018, 0.01, 4e-3));
const { sin, cos } = Math;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFShadowMap;
scene.background = new T.Color(1051928);
scene.environmentIntensity = 0.29;
const key = put(new T.DirectionalLight(16768947, 2.6), scene, -4, 5, 6);
key.castShadow = true;
key.shadow.mapSize.set(1024, 1024);
Object.assign(key.shadow.camera, { left: -4.6, right: 4.6, bottom: -4.6, top: 4.6, near: 0.1, far: 18 });
key.shadow.camera.updateProjectionMatrix();
key.shadow.radius = 3.4;
key.shadow.bias = -36e-5;
key.shadow.normalBias = 0.014;
const edge = put(new T.DirectionalLight(16755282, 4.95), scene, 3, 4, -5);
const fill = put(new T.DirectionalLight(12441599, 0.88), scene, 5, 2, 4);
put(new T.HemisphereLight(16639451, 11687989, 0.48), scene);
root.traverse((o) => {
  if (o.isMesh) {
    o.castShadow = true;
    o.receiveShadow = true;
  }
});
function texture(w, h, paint) {
  const e = document.createElement("canvas");
  e.width = w;
  e.height = h;
  paint(e.getContext("2d"), w, h);
  let tex = new T.CanvasTexture(e);
  tex.colorSpace = T.SRGBColorSpace;
  return tex;
}
let glow = texture(128, 128, (g) => {
  let l = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (let [f, c2] of [[0, "#fffada"], [0.115, "#ffb643c0"], [0.31, "#ff680a55"], [1, "#ff4a0000"]]) l.addColorStop(f, c2);
  g.fillStyle = l;
  g.fillRect(0, 0, 128, 128);
});
let canvasWood = texture(1024, 1024, (g, w, h) => {
  g.fillStyle = "#77371d";
  g.fillRect(0, 0, w, h);
  for (let n = 0; n < 7900; n++) {
    let x2 = rand() * w, y = rand() * h;
    g.strokeStyle = rand() > 0.5 ? "#ffb36821" : "#1f0a0659";
    g.lineWidth = 0.2 + rand() * 2;
    g.beginPath();
    g.moveTo(x2, y);
    g.quadraticCurveTo(x2 + 60, y + rand() * 9, x2 + 360, y + 3);
    g.stroke();
  }
  for (let j = 0; j < 12; j++) {
    g.fillStyle = "#24100c";
    g.fillRect(0, j * h / 12, w, 2);
    g.fillStyle = "#ffaa6770";
    g.fillRect(0, j * h / 12 + 2, w, 1);
  }
});
canvasWood.wrapS = canvasWood.wrapT = T.RepeatWrapping;
canvasWood.repeat.set(3, 3);
canvasWood.anisotropy = 8;
let wood = M(16370093, 0.14, 0.31);
wood.map = canvasWood;
wood.bumpMap = canvasWood;
wood.bumpScale = 2e-3;
let floorY = -2.879;
let walnut = wood.clone();
walnut.color.set(7685167);
walnut.roughness = 0.46;
wood.color.set(12552561);
wood.roughness = 0.39;
wood.onBeforeCompile = (shader) => {
  shader.vertexShader = "varying vec3 worldFloor;\n" + shader.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nworldFloor=(modelMatrix*vec4(position,1.)).xyz;");
  shader.fragmentShader = "varying vec3 worldFloor;\n" + shader.fragmentShader.replace("#include <opaque_fragment>", `
vec2 f=worldFloor.xz;
float k=abs(f.x)-3.36;
float shine=exp(-abs(k)*5.5)*exp(-abs(f.y+2.55)*.32);
float scatter=texture2D(map,vMapUv).r;
float shade=exp(-pow(abs(f.x+.39*f.y),2.)*.8-pow(abs(f.y+1.),2.)*.45);
outgoingLight*= (.29+.62*exp(-dot(f,f)*.086))*(1.-.55*shade);
outgoingLight+=vec3(1.,.39,.075)*shine*(.16+scatter*4.);
#include <opaque_fragment>`);
};
let floor = put(new T.Mesh(new T.PlaneGeometry(32, 32), wood), scene, 0, floorY, 0);
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
let shadow = texture(256, 256, (g) => {
  let l = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  l.addColorStop(0, "#000");
  l.addColorStop(0.38, "#000c");
  l.addColorStop(1, "#0000");
  g.fillStyle = l;
  g.fillRect(0, 0, 256, 256);
});
const feet = group(scene, 0, floorY + 6e-3, 0);
for (let d of [-1, 0, 1]) {
  let o = put(new T.Mesh(new T.PlaneGeometry(d ? 1.18 : 4, d ? 1.63 : 2.4), new T.MeshBasicMaterial({ map: shadow, transparent: true, depthWrite: false })), feet, d * 0.381, 0, 0.15);
  o.rotation.x = -Math.PI / 2;
}
const backdrop = texture(2048, 1024, (g, w, h) => {
  let im = g.createImageData(w, h);
  for (let x2 = 0; x2 < w; x2++) for (let y = 0; y < h; y++) {
    let a = (x2 - w / 2) / 105, b = y / h, j = a * 10 + 0.23 * Math.sin(a * 7 + b * 3) + 0.49 * Math.sin(a * 3.2);
    let fold = 0.46 + 0.25 * Math.sin(j) + 0.14 * Math.sin(2 * j + 0.52) + 0.07 * Math.cos(j * 3.1);
    let pool = Math.exp(-a * a * 0.12 - (b - 0.56) ** 2 * 4), rim = Math.exp(-((Math.abs(a) - 3.1) ** 2) * 1.5);
    let v = fold * (0.4 + pool) * (1 - 0.68 * b ** 8), s = rand() * 4, p = 4 * (x2 + y * w);
    im.data[p] = 9 + s + v * (38 + rim * 44);
    im.data[p + 1] = 8 + s + v * (45 + rim * 6);
    im.data[p + 2] = 18 + s + v * 87;
    im.data[p + 3] = 255;
  }
  g.putImageData(im, 0, 0);
});
put(new T.Mesh(new T.PlaneGeometry(22, 11), new T.MeshBasicMaterial({ map: backdrop, toneMapped: false })), scene, 0, 2.4, -3.93);
let baseboard = box(scene, walnut, 0, -2.61, -3.56, 22, 0.55, 0.42, 0.09);
box(scene, brass, 0, -2.36, -3.31, 22, 0.044, 0.08, 0.019);
let set = group(scene, 0, 0, -2.85), lamp = M(16772533);
lamp.emissive.set(16761700);
lamp.emissiveIntensity = 5;
function arc(width, y, depth, r, material) {
  let path = [];
  for (let d of [-1, 1]) {
    let points = [[width, -2.88], [width, -1], [width, 1.43], [width, 2.28]];
    for (let j = 1; j <= 14; j++) {
      let a = j * Math.PI / 28;
      points.push([width - 1.42 + 1.42 * Math.cos(a), 2.28 + 1.42 * Math.sin(a)]);
    }
    if (d == 1) points.reverse();
    for (let [x2, h] of points) path.push(V(d * x2, h + y, depth));
  }
  let spline = new T.CatmullRomCurve3(path);
  put(new T.Mesh(new T.TubeGeometry(spline, 160, r, 12), material), set);
  return spline;
}
let burnt = M(11944459, 0.33, 0.32);
arc(3.43, 0.16, -0.29, 0.34, burnt);
arc(3.12, -0.15, -0.11, 0.07, brass);
arc(3.68, 0.41, -0.09, 0.069, brass);
let row = arc(3.36, 0.1, 0, 0.167, M(8205847, 0.45, 0.32));
let lights = new T.SpriteMaterial({ map: glow, blending: T.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false });
for (let j = 0; j <= 50; j++) {
  let p = row.getPointAt(j / 50);
  ball(set, brass, p.x, p.y, 0.147, 0.107, 0.107, 0.055);
  ball(set, lamp, p.x, p.y, 0.2, 0.073);
  put(new T.Sprite(lights), set, p.x, p.y, 0.29).scale.setScalar(0.87);
}
for (let d of [-1, 1]) {
  box(set, walnut, d * 5.36, -0.18, -0.58, 3.35, 5.48, 0.65, 0.22);
  for (let j = 0; j < 3; j++) box(set, j == 1 ? burnt : brass, d * 5.36, -1.47 + j * 0.19, -0.237, 3.25, 0.134, 0.05, 0.024);
  box(set, brass, d * 5.36, 2.33, -0.23, 3.18, 0.047, 0.03, 0.01);
}
let mood = 0, cheer = 0, glide = 1;
let grade = put(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: "varying vec2 v;void main(){float a=dot(v-.5,v-.5);float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.54);gl_FragColor=vec4(.043,.014,.025,a*a*2.35+n*.039);}" })), scene);
grade.renderOrder = 999;
grade.frustumCulled = false;
const score = [];
const forms = { _: [0, 0.23, 0, 0], A: [0.225, 0.324, 0.02, 0], Ä: [0.172, 0.353, 0.04, 0.18], E: [0.107, 0.354, 0, 0.29], I: [0.071, 0.37, 0, 0.56], O: [0.125, 0.132, 1, 0], Å: [0.174, 0.184, 0.86, 0], Ö: [0.123, 0.191, 0.8, 0.18], U: [0.091, 0.142, 1, 0], Y: [0.068, 0.174, 0.92, 0.44], F: [0.047, 0.289, 0.08, 0.91], S: [0.046, 0.316, 0.04, 0.94], M: [0, 0.261, 0, 0], L: [0.094, 0.283, 0, 0.2], N: [0.055, 0.265, 0, 0.23], R: [0.079, 0.248, 0.18, 0.1], T: [0.052, 0.286, 0, 0.55], K: [0.062, 0.224, 0.1, 0.07], J: [0.068, 0.319, 0, 0.25], H: [0.08, 0.245, 0.07, 0] };
forms.B = forms.P = forms.M;
forms.D = forms.T;
forms.G = forms.K;
function shapeAt(n, cs) {
  let row2 = score[n], k = row2.findIndex((a2) => a2[0] > cs);
  if (k <= 0) return forms._;
  let [a, x2] = row2[k - 1], [b, y] = row2[k], h = (cs - a) / (b - a);
  h = h * h * (3 - 2 * h);
  return forms[x2].map((v, j) => v + (forms[y][j] - v) * h);
}
const liner = put(new T.Mesh(new T.TorusGeometry(1, 0.062, 8, 56), ivory), face, 0, -0.535, 0.087);
const incisor = box(face, ivory, 0, -0.51, 0.094, 0.38, 0.04, 0.022, 0.01);
const seam = tube(face, ivory, 0.012, [-0.236, 0, 0], [0, -0.024, 0], [0.236, 0, 0]);
const smileMeshes = [liner, mouth, tongue, incisor];
for (let mesh of smileMeshes) {
  mesh.geometry = mesh.geometry.clone();
  let p = mesh.geometry.attributes.position;
  mesh.userData.rest = p.array.slice();
}
function curveMesh(obj, amount) {
  const p = obj.geometry.attributes.position, r = obj.userData.rest;
  for (let k = 0; k < p.count; k++) {
    let x2 = r[3 * k] * obj.scale.x;
    p.setY(k, r[3 * k + 1] + amount * x2 * x2 / obj.scale.y);
  }
  p.needsUpdate = true;
}
let energy, direction, returning;
// Eye movement begins 150 ms before the head. Integrate antenna motion at 48 Hz.
function draw(dt, skip = false) {
  let f = Math.min(u / 0.86, 1), m = f < 0.16 ? -0.052 * sin(f * 19.635) : 1 - (1 - (f - 0.16) / 0.84) ** 3 * cos(5 * (f - 0.16));
  pose = old.map((a, j) => a + (poses[i][j] - a) * m);
  let [roll, turn, q, e, o] = pose, laugh = i == 4 ? Math.abs(sin(9 * u)) * Math.exp(-3 * Math.max(0, u - 1.22)) : 0, bow = i == 11 ? sin(u * 0.785) ** 2 : 0, shock = i == 8 && u < 1.56, jump = i == 10 ? Math.exp(-((u - 1.44) ** 2) / 0.064) + 0.55 * Math.exp(-((u - 2.95) ** 2) / 0.05) : 0;
  const beat = (at, w = 0.22) => Math.exp(-((u - at) ** 2) / (w * w));
  let accent = 0, anticipate = 0, after = 0, look = 0;
  for (let [cs, phon, stress] of score[i]) if (stress) {
    let a = cs / 100;
    accent += beat(a, 0.13);
    anticipate += beat(a - 0.091, 0.148);
    after += beat(a + 0.071, 0.123);
    look += beat(a - 0.14, 0.22);
  }
  const [pause, side, lean] = direction;
  const gate = (at, width2) => 0.5 + 0.5 * Math.tanh((u - at) / width2);
  const glance = gate(pause - 0.37, 0.042) - gate(pause + 0.09, 0.045);
  const followHead = gate(pause - 0.22, 0.094) - gate(pause + 0.22, 0.11);
  const breath = sin(u * 3.35 + 0.3);
  const settle = beat(pause + 0.38, 0.21);
  let eyesOnAudience = Math.min(1, look);
  if (returning) {
    turn += 0.24 * beat(0.56, 0.29) - 0.14 * beat(0.96, 0.2);
    e += 0.23 * beat(0.78, 0.28);
    roll += 0.15 * beat(0.77, 0.31) - 0.08 * beat(2.1, 0.19);
  }
  turn += side * 0.21 * followHead;
  roll += lean * (0.13 * followHead - 0.06 * settle);
  if (i === 2) turn += 0.27 * sin(u * 3) * beat(1.3, 1);
  if (i === 10) e = 0.88 - 0.88 * beat(1.44, 0.24);
  if (i === 11) e = 1 - bow ** 3;
  turn += i == 8 ? 0.22 * beat(3, 0.64) : i == 9 ? 0.31 * beat(2.6, 0.6) : 0;
  roll += accent * 0.073;
  if (i == 8) q = -beat(2, 0.32);
  if (i == 1) q += beat(2.95, 0.49);
  if (i == 4) e = 0.93 * Math.min(1, Math.max(0, (u - 1.35) * 4));
  root.rotation.y = yaw;
  root.position.y = jump * 0.33;
  feet.rotation.y = yaw;
  feet.children.forEach((f2, j) => {
    f2.material.opacity = (j == 1 ? 0.44 : 0.97) * (1 - jump * 0.75);
    f2.scale.setScalar(1 + jump * 0.21);
  });
  body.rotation.x = bow * 0.77;
  body.rotation.z = 0.024 * breath + lean * (0.049 * followHead - 0.023 * settle);
  body.scale.y = 1 + 9e-3 * breath - 0.028 * settle;
  body.position.x = 0.055 * lean * followHead;
  body.position.y = -0.062 * beat(1.04, 0.15) * (i === 10);
  head.position.y = 2.24 + 0.043 * sin(t * 3) + laugh * 0.141;
  head.rotation.set(-0.05 - 0.12 * laugh + (i == 6 ? 0.17 : 0), turn + sin(2 * t) * 0.092, roll + 0.036 * sin(t * 3) + laugh * 0.083 + (shock ? 0.116 * sin(t * 32) : 0));
  if (run && dt > 0) {
    vel += (prev - head.rotation.z) * 27 - (flex * 80 + vel * 9) * dt;
    flex += vel * dt;
    prev = head.rotation.z;
  }
  confetti.forEach((a, j) => {
    a.visible = i == 10;
    a.position.set(2.64 * sin(j * 9) + 0.22 * cos(t + j), 3.62 - (u * 2.7 + j * 0.79) % 7, 1.8 * cos(j));
    a.rotation.set(j + t * 5, j * 2, t * 4);
  });
  bars.forEach((a, j) => {
    a.visible = shock;
    a.position.x = 0.47 * sin(t * 55 + j * 6.4);
    a.scale.x = 0.75 + 0.44 * cos(j + t * 16);
  });
  eyes.forEach(({ e: eye, pupil, brow, lid, d }, j) => {
    let closed = e < 0.1 || Math.abs(u - pause + 0.12) < 0.064 || i == 0 && d == 1 && u > 3.32 && u < 3.69;
    eye.visible = !closed;
    lid.visible = closed;
    lid.rotation.z = bow > 0 ? Math.PI : 0;
    eye.scale.y = Math.max(0.15, e);
    pupil.position.x = shock ? 0.115 * cos(17 * t) : 0.109 * q * (1 - 0.83 * eyesOnAudience) + 0.028 * eyesOnAudience;
    pupil.position.y = i == 6 ? -0.123 * (1 - 0.72 * eyesOnAudience) : shock ? 0.13 * cos(19 * t) : 0;
    pupil.position.x += glance * (0.112 * side - pupil.position.x);
    pupil.position.y -= glance * (i === 9 || i === 6 ? 0.096 : 0.016);
    eye.scale.y *= 1 - 0.76 * beat(pause + 0.12, 0.104);
    brow.rotation.z = d * (i == 7 || i == 3 ? 0.64 : i == 5 ? -0.46 : 0.05);
    brow.position.y = i == 7 ? 0.464 : 0.665 + (i == 3 ? d * 0.083 : 0);
    brow.position.y += Math.min(0.11, anticipate * (d == 1 ? 0.105 : 0.068)) - 0.035 * after + (d === side ? 0.108 : -0.026) * followHead;
    brow.rotation.z += 0.122 * anticipate - 0.085 * after;
    if (!closed) eye.scale.y += 0.067 * anticipate;
    ants[j].rotation.z = -d * 0.48 + flex * (1 + 0.12 * d) + 0.035 * sin(t * 5 + d) + d * 0.091 * beat(pause + 0.36, 0.18) + (shock ? 0.23 * sin(t * 34) : 0);
    whisk[j].rotation.z = d * (0.048 * sin(13 * t) + 0.145 * laugh) + flex * 0.26;
  });
  const power = energy[Math.min(399, Math.floor(u * 100 + 1))], hiss = power;
  let [aperture, width, pout, tooth] = shapeAt(i, u * 100 + 2);
  let height = aperture * (0.66 + 0.56 * power);
  let smile = [0, 1, 4, 5, 9, 10, 11].includes(i);
  let center = -0.496 - height * 0.14;
  grin.visible = false;
  mouth.visible = height > 8e-3;
  mouth.scale.set(width, Math.max(4e-3, height), 0.058);
  mouth.position.y = center;
  liner.visible = height > 0.018;
  liner.position.y = center;
  liner.scale.set(width, height, 0.2);
  liner.position.z = 0.087 + 0.01 * pout;
  seam.visible = !liner.visible;
  seam.position.y = -0.49;
  seam.scale.set(width / 0.236, smile ? 1.32 : -0.37, 1);
  incisor.visible = tooth > 0.12 && height > 0.028;
  incisor.position.y = center + height * 0.48;
  incisor.scale.set(width * 3.48, Math.min(1.05, tooth * (0.9 + 0.38 * hiss)), 1);
  tongue.visible = height > 0.079;
  tongue.position.y = center - height * 0.5;
  tongue.scale.set(width * 0.55, height * 0.36, 0.023);
  let follow = shapeAt(i, u * 100 - 4)[0];
  for (let j = 0; j < 2; j++) {
    let w = whisk[j];
    w.position.y = -0.202 + 0.34 * follow + 0.031 * after;
    w.rotation.z = (j ? 1 : -1) * (0.46 * follow + 0.105 * after + 0.06 * laugh) + flex * 0.17 + 0.022 * sin(10 * u + j) * power;
    w.scale.y = 1 + 0.042 * breath + 0.07 * after;
    w.rotation.x = 0.12 * follow + 0.075 * settle;
  }
  head.rotation.x += 0.12 * height + 0.066 * accent;
  let grinAmount = (smile ? 0.94 : i == 3 || i == 7 ? -0.27 : 0.23) * (1 - pout) * Math.min(1, height * 16);
  for (let obj of smileMeshes) if (obj.visible) curveMesh(obj, grinAmount);
  blush.visible = i == 5;
  crumbs.visible = i == 9 && u > 0.65;
  spirals.visible = shock;
  eyes.forEach(({ pupil }) => pupil.visible = !shock);
  mic.visible = i == 0;
  card.visible = i == 6;
  bun.visible = i == 9;
  arms.forEach(({ cuff, thumb, elbow, upper, lower, hand, fingers, d }, j) => {
    let X = pose[5 + j * 2] + 0.16 * d * sin(f * Math.PI), Y = pose[6 + j * 2] + 0.065 * sin(t * 3 + j) + (i == 9 && !j ? 0.51 * Math.exp(-((u - 1.62) ** 2) / 0.095) - 0.26 : 0) + laugh * 0.11 + (shock ? 0.16 * sin(27 * t + d) : 0);
    if (i == 6 && j) {
      X += 0.44 * m;
      Y -= 0.26 * m;
    }
    const gesture = beat(pause + 0.18 * j, 0.29);
    X += d * 0.12 * gesture;
    Y += 0.18 * gesture + 0.059 * beat(pause + 0.45, 0.15);
    if (returning && j) {
      X -= 0.68 * beat(0.78, 0.51);
      Y += 0.44 * beat(2.6, 0.59);
    } else if (i === 0 && j) {
      X -= 0.31 * beat(0.7, 0.36);
      Y += 0.51 * beat(0.61, 0.35);
    }
    let A = V(0.672 * d, 0.856, 0), B = V(d * (1.12 + 0.31 * Math.max(0, Math.abs(X) - 1)), 0.16 + 0.46 * Y, 0.29), C = V(X, Y, 0.88 + 0.67 * Math.max(0, Math.min(1, (Y - 0.72) * 2)) * Math.max(0, Math.min(1, (2.08 - Math.abs(X)) * 2)));
    let angle = -d * (i == 0 && j ? 1.26 : i == 11 && j ? 1.37 : i == 4 ? -0.62 : i == 7 ? -0.72 : i == 1 ? -1.31 : i == 5 && !j ? 0.43 : i == 3 && j ? -0.76 : i == 6 && !j ? 0.38 : 0.2);
    if (i == 1) C.z += j * 0.32;
    if (i == 5 && !j) {
      C.x += (-1.85 - C.x) * m;
      C.z += (0.16 - C.z) * m;
    }
    if (i == 7) {
      C.x += (d * 0.445 - C.x) * m;
      C.y += (0.671 + 0.018 * sin(t * 3) - C.y) * m;
    }
    if (i == 4) C.x += (d * 0.561 - C.x) * m;
    let ease = 1 - Math.exp(-dt * 12);
    if (!hand.userData.set || !dt) hand.rotation.z = angle;
    hand.userData.set = true;
    angle = hand.rotation.z + (angle - hand.rotation.z) * ease;
    if (returning && j) angle += 0.45 * sin(13 * u) * beat(2.62, 0.55);
    angle += d * 0.108 * beat(pause + 0.27, 0.22);
    let wrist = C.clone().add(V(0.178 * Math.sin(angle), -0.178 * Math.cos(angle), -0.035));
    let bend = 1 - Math.max(0, B.clone().sub(A).normalize().dot(wrist.clone().sub(B).normalize()));
    elbow.position.copy(B);
    stick(upper, A, B);
    stick(lower, B, wrist);
    upper.morphTargetInfluences[0] = lower.morphTargetInfluences[0] = bend;
    cuff.position.copy(wrist);
    cuff.rotation.z = angle;
    hand.position.copy(C);
    hand.rotation.z = angle;
    let open = i == 0 && j || [2, 4, 8].includes(i) || i == 11 && j || i == 7;
    let point = i == 3 && j || i == 6 && !j;
    let grip = i == 0 && !j || i == 6 && j || i == 9 && !j;
    thumb.rotation.z = d * (i == 7 ? 0.23 : open ? 0.97 : grip ? -0.93 : -0.66);
    thumb.rotation.x = open ? 0.27 : 1.04;
    fingers.forEach(({ f: f2, tip }, k) => {
      let straight = open || point && k == (j ? 0 : 3);
      let a = straight ? 0.12 + 0.25 * beat(pause + 0.048 * k, 0.17) : grip ? 1.14 : 1.32;
      f2.rotation.x += (a + 0.04 * k - f2.rotation.x) * (dt ? ease : 1);
      tip.rotation.x += ((straight ? 0.12 : 1.41) - tip.rotation.x) * (dt ? ease : 1);
      f2.rotation.z = (1.5 - k) * (i == 7 ? 0.015 : i == 4 ? 0.075 : open ? 0.203 : 0.055);
    });
  });
  let aspect = c.clientWidth / c.clientHeight;
  let blend = dt ? 1 - Math.exp(-dt * 5) : 1;
  glide += ((zoom ? 1 : 0) - glide) * blend;
  mood += ((i == 7 ? 1 : 0) - mood) * blend;
  cheer += ((i == 10 ? 1 : 0) - cheer) * blend;
  key.intensity = 2.6 - 0.42 * mood + 0.32 * cheer;
  fill.intensity = 0.88 - 0.56 * mood;
  edge.intensity = 4.95 + 1.6 * mood + cheer;
  edge.color.setRGB(1 - 0.8 * mood, 0.4 + 0.04 * mood, 0.08 + 0.92 * mood);
  lamp.emissiveIntensity = 5 - 4.3 * mood + 2 * cheer;
  lights.opacity = 1 - 0.69 * mood;
  let size = T.MathUtils.lerp(Math.max(4.14, 3.88 / aspect), Math.max(2.53, 2.96 / aspect) + 0.2 * jump, glide);
  cam.top = size;
  cam.bottom = -size;
  cam.right = size * aspect;
  cam.left = -cam.right;
  let y = T.MathUtils.lerp(0.34, 0.91 - 0.72 * bow, glide);
  cam.position.set(0, y + 2.22 - 1.57 * glide, 13);
  cam.lookAt(0, y, 0);
  cam.updateProjectionMatrix();
  if (!skip) renderer.render(scene, cam);
}
function resize() {
  renderer.setPixelRatio(Math.min(2, devicePixelRatio));
  renderer.setSize(c.clientWidth, c.clientHeight, false);
}
resize();
// Each shot uses a new scene. Times in the speech score are in centiseconds.
window.begin = ({ index, syllables, envelope, acting, callback }) => {
  returning = callback;
  i = index;
  zoom = false;
  yaw = -0.12;
  glide = 0;
  pose = poses[i].slice();
  old = pose.slice();
  old[0] *= 0.32;
  old[1] *= 0.18;
  old[6] -= 0.21;
  old[8] -= 0.18;
  vel = flex = 0;
  prev = old[0];
  mood = cheer = 0;
  energy = envelope;
  direction = acting;
  score[i] = syllables.split(" ").map((s) => [parseInt(s), s.match(/[^0-9]/)[0], s.endsWith("*")]);
};
window.renderFrame = (frame, skip = false) => {
  for (let step = 0; step < 2; step++) {
    u = (frame + 0.5 * step + 0.25) / 24;
    t = i * 4 + u;
    draw(1 / 48, skip || step === 0);
  }
  if (!skip) return c.toDataURL("image/jpeg", 0.97);
};
