// Build: cd presentation && npm install && node build_deck.js   (발표자 노트는 apply_notes.py가 자동으로 넣음)
// Output: presentation/OnDevice_WalkingAssist_RubikPi3.pptx
const path = require("path");
const { execFileSync } = require("child_process");
const pptxgen = require("pptxgenjs");
// 테마 색 적용 도구(apply_theme.js)는 제작 때 쓴 외부 도구라 제출본에 없다. 같은 폴더에 있으면 쓰고, 없으면 건너뛴다.
// 건너뛰어도 슬라이드 내용과 직접 지정한 색은 같고, PowerPoint 테마 팔레트만 기본값으로 남는다.
let applyTheme = async () => console.warn("apply_theme.js 없음: 테마 팔레트 적용 생략");
try { ({ applyTheme } = require(path.join(__dirname, "apply_theme.js"))); } catch (e) {}

const DIR = __dirname;
const A = (f) => path.join(DIR, "assets", f);
const OUT = path.join(DIR, "OnDevice_WalkingAssist_RubikPi3.pptx");
const DEMO_URL = "https://youtu.be/OHHCo93A07s";

// ---------- theme ----------
const HEX = {
  text: "222222", bg: "FFFFFF", navy: "1F4E79", pale: "EEF3F8",
  blue: "2E75B6", alert: "C0392B", teal: "0E7C7B", purple: "6A4C93", amber: "D9822B", brick: "B5523B",
  muted: "6B7280", rule: "C9D1DA", light: "F5F7FA",
};
const THEME = {
  name: "RubikPi Walking Assist",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: HEX.text, lt1: HEX.bg, dk2: HEX.navy, lt2: HEX.pale,
    accent1: HEX.blue, accent2: HEX.alert, accent3: HEX.teal, accent4: HEX.purple, accent5: HEX.amber, accent6: HEX.brick,
    hlink: HEX.blue, folHlink: HEX.purple,
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Walking Assistance with On-Device AI on Rubik Pi 3";
pres.subject = "On-Device AI team project";
const C = pres.SchemeColor;
// role colors (scheme)
const CPU = C.text2, NPU = C.accent3, GPU = C.accent4, ALERT = C.accent2, BLUE = C.accent1, TOF = C.accent5, CAM = C.accent6;

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "TITLE",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.35, w: 8.8, h: 1.5, fontSize: 34, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.0, w: 8.8, h: 1.0, fontSize: 18, color: C.background2, valign: "top", align: "left" }, text: "" } },
  ],
});
const contentObjects = (withNumber) => {
  const o = [
    { placeholder: { options: { name: "section", type: "body", x: 0.5, y: 0.2, w: 6.5, h: 0.28, fontSize: 11, bold: true, color: C.accent1, charSpacing: 1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.48, w: 9.0, h: 0.8, fontSize: 24, bold: true, color: C.text2, valign: "top", align: "left", margin: 0 }, text: "" } },
  ];
  return o;
};
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: contentObjects(true),
});
// Evaluation placeholders: no footer at all, so the lower two thirds stay completely empty
pres.defineSlideMaster({ title: "CONTENT_BARE", background: { color: C.background1 }, objects: contentObjects(false) });
pres.defineSlideMaster({
  title: "DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "section", type: "body", x: 0.6, y: 0.4, w: 6, h: 0.3, fontSize: 11, bold: true, color: C.background2, charSpacing: 1, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.75, w: 8.8, h: 1.2, fontSize: 30, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});

// ---------- helpers ----------
const T = (s, text, o) => s.addText(text, { isTextBox: true, fontSize: 14, color: C.text1, margin: 0, valign: "top", ...o });
const cite = (s, text, y = 5.24, w = 8.4) => T(s, text, { x: 0.5, y, w, h: 0.3, fontSize: 9, color: C.text1, transparency: 25, valign: "middle", objectName: "citation" });
function box(s, x, y, w, h, opt = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: opt.r ?? 0.08,
    fill: { color: opt.fill ?? C.background1, transparency: opt.ft ?? 0 },
    line: { color: opt.line ?? C.text2, width: opt.lw ?? 1, dashType: opt.dash ?? "solid" },
    objectName: opt.name,
  });
}
function boxText(s, x, y, w, h, runs, opt = {}) {
  box(s, x, y, w, h, opt);
  if (runs && typeof runs === "object" && !Array.isArray(runs)) runs = [runs];
  s.addText(runs, { isTextBox: true, x: x + 0.06, y: y + 0.04, w: w - 0.12, h: h - 0.08, fontSize: opt.fs ?? 12, color: opt.color ?? C.text1,
    align: opt.align ?? "center", valign: opt.valign ?? "middle", margin: 0, paraSpaceAfter: opt.psa ?? 0 });
}
// straight arrow from (x1,y1) to (x2,y2)
function arrow(s, x1, y1, x2, y2, color = C.text2, opt = {}) {
  const x = Math.min(x1, x2), y = Math.min(y1, y2), w = Math.abs(x2 - x1), h = Math.abs(y2 - y1);
  s.addShape(pres.shapes.LINE, {
    x, y, w: Math.max(w, 0.0001), h: Math.max(h, 0.0001),
    flipH: x2 < x1, flipV: y2 < y1,
    line: { color, width: opt.w ?? 1.5, endArrowType: opt.noHead ? undefined : "triangle", beginArrowType: opt.both ? "triangle" : undefined, dashType: opt.dash ?? "solid" },
  });
}
const line = (s, x1, y1, x2, y2, color, o = {}) => arrow(s, x1, y1, x2, y2, color, { ...o, noHead: true });
// paragraphs: array of run arrays (bold lead-in, no bullet: pptxgenjs splits a paragraph at every bulleted run)
function paras(items, bullet = false) {
  const out = [];
  items.forEach((p, i) => p.forEach((x, j) => out.push({ text: x.text, options: { ...x.options, bullet: bullet || undefined, breakLine: j === p.length - 1 && i < items.length - 1 } })));
  return out;
}
const b = (text, o = {}) => ({ text, options: { bold: true, ...o } });
const r = (text, o = {}) => ({ text, options: o });
const br = (text, o = {}) => ({ text, options: { breakLine: true, ...o } });
function slide(layout, label, title) {
  const section = label.split(" · ")[0];
  const s = pres.addSlide({ masterName: layout, sectionTitle: section });
  s.addText(label.toUpperCase(), { placeholder: "section" });
  if (title) s.addText(title, { placeholder: "title" });
  return s;
}

// ======================= 1. Title =======================
pres.addSection({ title: "Title" });
{
  const s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Title" });
  s.addText("Walking Assistance on Rubik Pi 3", { placeholder: "title" });
  T(s, "On-Device AI · Team Project · December 2026", { x: 0.6, y: 4.35, w: 8.8, h: 0.3, fontSize: 14, color: C.background2 });
  T(s, "Team 7: 20264442 Sungjeh Oh, 20210568 Jaewoo Jeon", { x: 0.6, y: 4.7, w: 8.8, h: 0.3, fontSize: 14, color: C.background2 });
}

// ======================= 2. Motivation =======================
pres.addSection({ title: "Problem & Motivation" });
{
  const s = slide("CONTENT", "Problem & Motivation", "What If AI Glasses Could Guide Blind Pedestrians?");
  const w = 4.3, h = w * 335 / 596;
  s.addImage({ path: A("ai_glasses_kbs.png"), x: 0.5, y: 1.45, w, h, altText: "News thumbnail: AI glasses in an exam-cheating controversy (KBS News)" });
  T(s, "AI glasses made headlines in an exam-cheating controversy.", { x: 0.5, y: 1.55 + h, w, h: 0.55, fontSize: 15 });

  T(s, "“What could we do if compact AI models could interpret what a wearer sees, right on the device?”",
    { x: 5.2, y: 1.45, w: 4.3, h: 1.0, fontSize: 17, italic: true, color: C.text2 });
  const cw = 4.3, ch = cw * 546 / 1590;
  s.addImage({ path: A("concept_glasses_phone.png"), x: 5.2, y: 2.6, w: cw, h: ch, altText: "Concept: glasses trigger, image capture, guidance generation, text to speech" });
  T(s, [b("Our application: "), r("walking assistance for blind and low-vision pedestrians")],
    { x: 5.2, y: 2.75 + ch, w: 4.3, h: 0.6, fontSize: 15, color: C.text2 });
}

// ======================= 3. Why on-device =======================
{
  const s = slide("CONTENT", "Problem & Motivation", "Why On-Device?");
  const cardY = 1.45, cardH = 2.55, cw = 4.35;
  const card = (x, head, diagram, lines) => {
    box(s, x, cardY, cw, cardH, { fill: C.background2, line: C.background2, r: 0.06 });
    T(s, head, { x: x + 0.2, y: cardY + 0.15, w: cw - 0.4, h: 0.35, fontSize: 16, bold: true, color: C.text2 });
    diagram(x + 0.2, cardY + 0.65);
    T(s, lines.map((t, i) => ({ text: t, options: { breakLine: i < lines.length - 1 } })),
      { x: x + 0.2, y: cardY + 1.6, w: cw - 0.4, h: 0.85, fontSize: 14, paraSpaceAfter: 4 });
  };
  // left: round trip
  card(0.5, "Round trip in a moving scene", (x, y) => {
    boxText(s, x, y, 1.0, 0.45, "Capture", { fs: 12 });
    boxText(s, x + 1.48, y, 0.98, 0.45, "Server", { fs: 12, dash: "dash" });
    boxText(s, x + 2.95, y, 1.0, 0.45, "Alert", { fs: 12, line: ALERT, color: ALERT });
    arrow(s, x + 1.0, y + 0.22, x + 1.48, y + 0.22, C.text2);
    arrow(s, x + 2.46, y + 0.22, x + 2.95, y + 0.22, C.text2);
    line(s, x + 1.0, y + 0.6, x + 2.95, y + 0.6, ALERT, { w: 1.25 });
    T(s, "round trip + jitter", { x: x + 1.0, y: y + 0.62, w: 1.95, h: 0.22, fontSize: 11, color: ALERT, align: "center" });
  }, ["During the server round trip, an approaching person keeps closing the gap"]);
  // right: disconnection
  card(5.15, "Connection loss underground", (x, y) => {
    boxText(s, x, y, 1.0, 0.45, "Capture", { fs: 12 });
    boxText(s, x + 2.95, y, 1.0, 0.45, "Server", { fs: 12, dash: "dash", color: C.text1 });
    line(s, x + 1.0, y + 0.22, x + 2.95, y + 0.22, ALERT, { dash: "dash" });
    s.addText("✕", { isTextBox: true, x: x + 1.78, y: y - 0.02, w: 0.4, h: 0.45, fontSize: 22, bold: true, color: ALERT, align: "center", valign: "middle", margin: 0, fill: { color: C.background2 } });
    T(s, "no signal", { x: x + 1.0, y: y + 0.5, w: 1.95, h: 0.22, fontSize: 11, color: ALERT, align: "center" });
  }, ["Underground, frames cannot reach a server, but on-board alerts keep working"]);
  // benefits
  boxText(s, 0.5, 4.3, 9.0, 0.6, b("Low latency  +  Privacy  +  Offline operation  +  No cloud cost", { color: C.background1 }),
    { fill: CPU, line: CPU, fs: 17 });
}

// ======================= 4. Project idea =======================
pres.addSection({ title: "Project Idea" });
{
  const s = slide("CONTENT", "Project Idea", "Three Questions for Safe Walking");
  const qs = [
    ["What is it?", [b("object class"), r(" from the camera")]],
    ["Which side?", [b("left / ahead / right"), r(" from the box position")]],
    ["Getting closer?", [b("distance"), r(" now vs. a moment earlier")]],
  ];
  qs.forEach(([q, a], i) => {
    const y = 1.45 + i * 0.85;
    boxText(s, 0.5, y, 1.9, 0.68, b(q, { color: C.background1 }), { fill: CPU, line: CPU, fs: 15 });
    T(s, a, { x: 2.6, y, w: 2.95, h: 0.68, fontSize: 14, valign: "middle" });
  });
  line(s, 0.5, 4.08, 5.2, 4.08, C.text1, { w: 0.75 });
  T(s, paras([
    [b("Near hazard → ", { color: ALERT }), r("short alert (CPU rule)", { color: ALERT })],
    [b("Surroundings → ", { color: GPU }), r("one sentence (SLM on GPU)", { color: GPU })],
  ]), { x: 0.5, y: 4.22, w: 4.8, h: 0.75, fontSize: 15, paraSpaceAfter: 6 });
  const sz = 3.65;
  s.addImage({ path: A("walking_scene.png"), x: 5.65, y: 1.4, w: sz, h: sz, altText: "Illustration: a blind pedestrian with a cane unsure about a person and dog approaching on a busy sidewalk" });
}

// ======================= 5. Sensors =======================
{
  const s = slide("CONTENT", "Project Idea · Sensor Inputs", "Three Sensors");
  const cols = [
    { x: 0.5, name: "RGB camera", spec: "1280×720 color, 14 FPS input", role: "Appearance and image position; position and size change across frames", img: ["camera_module.png", 525 / 380], color: CAM },
    { x: 3.55, name: "ToF distance sensor", spec: "ST VL53L7CX, I²C, 8×8 zones, 10 Hz", role: "Light round-trip time in 64 zones; zones inside a box give the object distance", img: ["st_vl53l7cx.png", 836 / 819], color: TOF },
    { x: 6.6, name: "mmWave radar", spec: "TI IWRL6432BOOST, 60 GHz, USB-UART", role: "Point and track position and speed; used when matched one-to-one to a detected person", img: ["ti_iwrl6432boost.png", 2000 / 1334], color: BLUE },
  ];
  const W = 2.9, PH = 2.0, PY = 1.5;
  cols.forEach((c) => {
    if (c.img) {
      const [f, ar] = c.img;
      let h = PH, w = h * ar; if (w > W) { w = W; h = w / ar; }
      s.addImage({ path: A(f), x: c.x + (W - w) / 2, y: PY + (PH - h) / 2, w, h, altText: c.name + " photo" });
    } else {
      box(s, c.x, PY, W, PH, { fill: C.background2, line: C.text1, dash: "dash", name: "photo-placeholder-camera" });
      T(s, "Photo needed:\nteam's RGB camera module", { x: c.x, y: PY, w: W, h: PH, fontSize: 12, align: "center", valign: "middle", transparency: 20 });
    }
    T(s, c.name, { x: c.x, y: PY + PH + 0.15, w: W, h: 0.32, fontSize: 16, bold: true, color: c.color });
    T(s, c.spec, { x: c.x, y: PY + PH + 0.5, w: W, h: 0.45, fontSize: 12, bold: true });
    T(s, c.role, { x: c.x, y: PY + PH + 0.95, w: W, h: 0.7, fontSize: 12 });
  });
}

// ======================= 6. Sensor capability + detection range =======================
{
  const s = slide("CONTENT", "Project Idea · Sensor Capabilities", "Sensor Roles and Detection Range");
  const w = 6.45, h = w * 672 / 1200;
  s.addImage({ path: A("detection_rate_20261206.png"), x: 0.45, y: 1.5, w, h, altText: "Person detection rate by distance: ToF 100, 100, 99, 21, 0 percent; mmWave 100, 100, 94, 90, 78 percent at 0.6 to 3.0 m" });
  const caps = [
    [b("Camera", { color: CAM }), r(": what and where; no meters")],
    [b("ToF", { color: TOF }), r(": precise distance up to 1.8 m")],
    [b("Radar", { color: BLUE }), r(": distance and motion, still 78% at 3.0 m")],
  ];
  T(s, paras(caps), { x: 7.1, y: 1.75, w: 2.4, h: 2.4, fontSize: 14, paraSpaceAfter: 10 });
  T(s, "→ Camera finds the person; ToF and radar measure it", { x: 7.1, y: 4.3, w: 2.4, h: 0.7, fontSize: 13, bold: true, color: C.text2 });
}

// ======================= 8. System design =======================
pres.addSection({ title: "System Design" });
{
  const s = slide("CONTENT", "System Design", "System Pipeline");
  const Yc = 2.62; // main row center
  const lab = (text, x, y, w, color, o = {}) => T(s, text, { x, y, w, h: 0.24, fontSize: 11, bold: true, color, align: "center", ...o });
  // camera
  const cw = 1.4, ch = cw * 324 / 640;
  lab("Camera", 0.5, Yc - ch / 2 - 0.3, cw, CAM);
  s.addImage({ path: A("frame_input.jpg"), x: 0.5, y: Yc - ch / 2, w: cw, h: ch, altText: "Input camera frame (night street)" });
  lab("1280×720 · 14 fps", 0.5, Yc + ch / 2 + 0.05, cw, C.text1, { bold: false, fontSize: 10 });
  // NPU group
  const nx = 2.2, nw = 1.6, ny = 1.56, nh = 2.12, iw = 1.36;
  box(s, nx, ny, nw, nh, { fill: C.background1, line: NPU, dash: "dash", r: 0.05 });
  s.addImage({ path: A("frame_det_yolox.jpg"), x: nx + 0.12, y: ny + 0.1, w: iw, h: iw * 252 / 480, altText: "YOLOX-S detections" });
  lab("YOLOX-S · NPU", nx, ny + 0.1 + iw * 252 / 480 + 0.02, nw, NPU, { fontSize: 10 });
  const my = ny + 1.08;
  s.addImage({ path: A("frame_depth_midas.jpg"), x: nx + 0.12, y: my, w: iw, h: iw * 324 / 640, altText: "MiDaS relative depth" });
  lab("MiDaS · NPU", nx, my + iw * 324 / 640 + 0.02, nw, NPU, { fontSize: 10 });
  arrow(s, 0.5 + cw, Yc, nx, Yc, C.text2);
  // align & fuse
  const ax = 4.15, aw = 1.3, ah = 1.0;
  boxText(s, ax, Yc - ah / 2, aw, ah, [br("Align & fuse", { bold: true, fontSize: 13, color: C.background1 }), r("CPU", { fontSize: 11, color: C.background1 })], { fill: CPU, line: CPU });
  arrow(s, nx + nw, Yc, ax, Yc, C.text2);
  // latest-only queue
  const qx = 5.8, qw = 1.1, qh = 0.8;
  boxText(s, qx, Yc - qh / 2, qw, qh, [br("Latest-only", { bold: true, fontSize: 11 }), r("queue", { fontSize: 11 })], { line: CPU });
  arrow(s, ax + aw, Yc, qx, Yc, C.text2);
  // Qwen (GPU)
  const gx = 7.2, gw = 1.1, gh = 1.3, gy = Yc - gh / 2;
  box(s, gx, gy, gw, gh, { line: GPU, lw: 1.5 });
  s.addImage({ path: A("qwen_logo.png"), x: gx + (gw - 0.5) / 2, y: gy + 0.1, w: 0.5, h: 0.5, altText: "Qwen logo" });
  T(s, [br("Qwen3-0.6B", { bold: true, fontSize: 11 }), r("GPU", { fontSize: 10, bold: true, color: GPU })], { x: gx, y: gy + 0.66, w: gw, h: 0.55, align: "center" });
  arrow(s, qx + qw, Yc, gx, Yc, C.text2);
  // output
  const ox = 8.6, ow = 0.9, oh = 1.0;
  boxText(s, ox, Yc - oh / 2, ow, oh, [br("Warning", { bold: true, fontSize: 12, color: C.background1 }), r("text", { bold: true, fontSize: 12, color: C.background1 })], { fill: C.text1, line: C.text1 });
  arrow(s, gx + gw, Yc, ox, Yc, C.text2);
  // sensors (bottom left) -> align
  const sy = 4.2;
  s.addImage({ path: A("st_vl53l7cx.png"), x: 0.62, y: sy, w: 0.72, h: 0.72 * 819 / 836, altText: "ST ToF sensor board" });
  lab("ToF 8×8", 0.4, sy + 0.75, 1.15, TOF, { fontSize: 10 });
  s.addImage({ path: A("ti_iwrl6432boost.png"), x: 1.8, y: sy, w: 1.1, h: 1.1 * 1334 / 2000, altText: "TI 60 GHz radar board" });
  lab("60 GHz radar", 1.75, sy + 0.75, 1.2, BLUE, { fontSize: 10 });
  const jy = 3.95, sx = ax + 0.35;
  line(s, 0.98, sy, 0.98, jy, C.text2, { w: 1.25 });
  line(s, 2.35, sy, 2.35, jy, C.text2, { w: 1.25 });
  line(s, 0.98, jy, sx, jy, C.text2, { w: 1.25 });
  arrow(s, sx, jy, sx, Yc + ah / 2, C.text2);
  // rule-based alert branch
  const rx = 5.8, rw = 2.5, rh = 0.55, ry = 4.25;
  boxText(s, rx, ry, rw, rh, [b("Rule-based alert", { color: ALERT }), r("  ·  CPU", { bold: true })], { line: ALERT, fs: 12 });
  const ex = ax + aw - 0.35;
  line(s, ex, Yc + ah / 2, ex, ry + rh / 2, ALERT);
  arrow(s, ex, ry + rh / 2, rx, ry + rh / 2, ALERT);
  line(s, rx + rw, ry + rh / 2, ox + ow / 2, ry + rh / 2, ALERT);
  arrow(s, ox + ow / 2, ry + rh / 2, ox + ow / 2, Yc + oh / 2, ALERT);
}

// ======================= 9. Rubik Pi 3 utilization =======================
pres.addSection({ title: "Rubik Pi 3 Utilization" });
{
  const s = slide("CONTENT", "Rubik Pi 3 Utilization", "Processor Roles and Shared Buffers");
  const top = 1.4, bot = 5.0;
  // board frame
  const fx = 0.5, fw = 5.85;
  box(s, fx, top, fw, bot - top, { fill: C.background2, line: C.background2, r: 0.04 });
  T(s, "Rubik Pi 3 · Qualcomm QCS6490", { x: fx + 0.2, y: top + 0.1, w: 4, h: 0.25, fontSize: 11, bold: true, color: C.text2 });
  // processors
  const py = 1.8, ph = 1.4, wt = { color: C.background1 };
  boxText(s, 0.7, py, 1.85, ph, [br("CPU", { bold: true, fontSize: 15, ...wt }), br("Kryo, cores 4–7", { fontSize: 10, ...wt }), r("preprocess · post · align", { fontSize: 10, ...wt })], { fill: CPU, line: CPU, psa: 2 });
  boxText(s, 2.7, py, 1.75, ph, [br("NPU", { bold: true, fontSize: 15, ...wt }), br("Hexagon HTP", { fontSize: 10, ...wt }), r("YOLOX-S · MiDaS", { fontSize: 10, ...wt })], { fill: NPU, line: NPU, psa: 2 });
  boxText(s, 4.6, py, 1.55, ph, [br("GPU", { bold: true, fontSize: 15, ...wt }), br("Adreno 643", { fontSize: 10, ...wt }), r("Qwen3-0.6B", { fontSize: 10, ...wt })], { fill: GPU, line: GPU, psa: 2 });
  // memory frame enclosing all buffers
  const my = 3.38, mh = bot - 0.15 - my;
  box(s, 0.7, my, 5.45, mh, { fill: C.background1, line: C.text1, lw: 1, r: 0.04 });
  T(s, "Memory (DRAM)", { x: 0.82, y: my + 0.06, w: 3, h: 0.22, fontSize: 10, bold: true, color: C.text1 });
  const by = my + 0.36, bh = mh - 0.5;
  boxText(s, 0.82, by, 3.58, bh, [br("Shared buffer", { bold: true, fontSize: 14, ...wt }), r("NPU input/output tensors, registered once per slot", { fontSize: 9, ...wt })], { fill: BLUE, line: BLUE, r: 0.05 });
  boxText(s, 4.6, by, 1.43, bh, [br("Scene JSON", { bold: true, fontSize: 11, color: GPU }), r("text only", { fontSize: 9 })], { line: GPU, dash: "dash", r: 0.05 });
  // right column: four items spread over the figure height
  const items = [
    ["Shared buffer", BLUE, "CPU writes NPU input straight from NV12 and reads outputs in place"],
    ["NPU and GPU in parallel", GPU, "GPU writes a sentence while the NPU runs newer frames"],
    ["Two frame slots", NPU, "When both are busy, the newest frame replaces the oldest waiting one"],
    ["CPU → GPU", CPU, "Only a short scene JSON string; no shared buffer"],
  ];
  const ih = (bot - top) / items.length;
  items.forEach(([h, col, d], i) => {
    const y = top + i * ih;
    s.addShape(pres.shapes.RECTANGLE, { x: 6.65, y: y + 0.04, w: 0.06, h: ih - 0.16, fill: { color: col }, line: { color: col, width: 0 } });
    T(s, h, { x: 6.85, y: y + 0.02, w: 2.65, h: 0.28, fontSize: 13, bold: true, color: col });
    T(s, d, { x: 6.85, y: y + 0.32, w: 2.65, h: ih - 0.4, fontSize: 11 });
  });
}

// ======================= 10. Conceptual timeline =======================
{
  const s = slide("CONTENT", "Rubik Pi 3 Utilization · Pipelining", "Pipelined Execution");
  const N = 9, taken = [1, 4, 7], gpuTaken = [1, 4];
  const rows = [
    ["CPU", "copy + preprocess", CPU, 1],
    ["NPU", "YOLOX + MiDaS", NPU, 2],
    ["CPU", "align + alert", CPU, 3],
  ];
  const gx = 2.45, gy = 1.85, cw = (9.5 - gx) / N, ch = 0.55, gap = 0.07, rs = ch + 0.2;
  T(s, "Conceptual timeline", { x: 6.5, y: 0.2, w: 3.0, h: 0.28, fontSize: 11, bold: true, color: ALERT, align: "right", valign: "middle" });
  for (let k = 1; k <= N; k++) T(s, String(k), { x: gx + (k - 1) * cw, y: gy - 0.32, w: cw - gap, h: 0.25, fontSize: 11, align: "center", transparency: 20 });
  T(s, "logical step →", { x: 0.5, y: gy - 0.32, w: 1.7, h: 0.25, fontSize: 11, transparency: 20 });
  rows.forEach(([u, task, col, start], i) => {
    const y = gy + i * rs;
    T(s, [b(u + "  ", { color: col }), r(task)], { x: 0.5, y, w: 1.95, h: ch, fontSize: 12, valign: "middle" });
    for (let k = start; k <= N; k++) {
      const f = k - start + 1, solid = taken.includes(f);
      boxText(s, gx + (k - 1) * cw, y, cw - gap, ch, b("F" + f, { color: solid ? C.background1 : col }), { fill: col, ft: solid ? 0 : 85, line: col, lw: 0.75, fs: 12, r: 0.05 });
    }
  });
  const y4 = gy + 2 * rs + ch + 0.55;
  T(s, [b("GPU  ", { color: GPU }), r("scene sentence")], { x: 0.5, y: y4, w: 1.95, h: ch, fontSize: 12, valign: "middle" });
  gpuTaken.forEach((f) => {
    const k0 = f + 3; // starts the step after F(f) is aligned
    boxText(s, gx + (k0 - 1) * cw, y4, 3 * cw - gap, ch, b(`F${f} sentence`, { color: C.background1 }), { fill: GPU, line: GPU, fs: 12, r: 0.05 });
    // aligned scene -> GPU
    const yb = gy + 2 * rs + ch, ax = gx + (k0 - 2) * cw + (cw - gap) / 2, my2 = (yb + y4) / 2, tx = gx + (k0 - 1) * cw + 0.3;
    line(s, ax, yb, ax, my2, GPU, { w: 2 });
    line(s, ax, my2, tx, my2, GPU, { w: 2 });
    arrow(s, tx, my2, tx, y4 - 0.02, GPU, { w: 2 });
  });
}

// ======================= 10-11. Evaluation & results =======================
pres.addSection({ title: "Evaluation & Results" });
function evalSlide(n, title, setup, img, pw, ph, alt) {
  const s = slide("CONTENT", `Evaluation & Results · Experiment ${n}`, title);
  T(s, setup, { x: 0.5, y: 1.0, w: 9.0, h: 0.26, fontSize: 13, italic: true });
  const w = 8.6, h = w * ph / pw;
  s.addImage({ path: A(img), x: (10 - w) / 2, y: 1.38, w, h, altText: alt });
}
evalSlide(1, "Latency by Device Placement",
  "Only CPU vs. Only GPU vs. Ours (vision on NPU, SLM on GPU) · MOT17 video at 30 FPS, no ToF/mmWave",
  "latency_device.png", 2200, 960,
  "Bar charts, p50 latency. Camera to detections and depth: Only CPU 1,301 ms, Only GPU 246 ms, Ours 17 ms. Camera to SLM sentence: Only CPU 11.4 s (7.3x slower), Only GPU 3.8 s (2.4x slower), Ours 1.6 s");
evalSlide(2, "Effect of Shared Buffers",
  "Ours (shared buffers) vs. no shared buffers (full-frame NV12 → RGB copy) · MOT17 video, no ToF/mmWave",
  "latency_shared_buffer.png", 2200, 920,
  "Stacked bars of mean camera-to-alignment latency. Ours: align 1.0, NPU execute 10.1, preprocess 4.8, buffer copy 1.4, total 17.3 ms. No shared buffers: 1.0, 10.2, 4.7, buffer copy 7.5, total 23.4 ms (+6.1 ms)");

// ======================= 14. Conclusion =======================
pres.addSection({ title: "Conclusion" });
{
  const s = slide("CONTENT", "Conclusion", "Fully On-Device Walking Alerts");
  T(s, "Sensing to warning, all on one Rubik Pi 3", { x: 0.5, y: 1.4, w: 5.4, h: 0.4, fontSize: 17, bold: true, color: C.text2 });
  const items = [
    ["Heterogeneous execution", NPU, "NPU: detection + depth; CPU alerts never wait for the GPU"],
    ["Frame pipelining", GPU, "New frames keep flowing while an earlier scene is described"],
    ["Shared buffers", BLUE, "CPU writes NPU input directly; no full-frame RGB copy"],
  ];
  const top = 1.95, ih = (4.85 - top) / items.length;
  items.forEach(([h, col, d], i) => {
    const y = top + i * ih;
    s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: y + 0.04, w: 0.06, h: ih - 0.2, fill: { color: col }, line: { color: col, width: 0 } });
    T(s, h, { x: 0.72, y: y + 0.02, w: 5.1, h: 0.32, fontSize: 15, bold: true, color: col });
    T(s, d, { x: 0.72, y: y + 0.36, w: 5.1, h: ih - 0.45, fontSize: 13 });
  });
  // future work
  box(s, 6.2, 1.4, 3.3, 3.45, { fill: C.background2, line: C.background2, r: 0.06 });
  T(s, "Future Work", { x: 6.4, y: 1.55, w: 2.9, h: 0.35, fontSize: 17, bold: true, color: C.text2 });
  const fw = [
    ["TTS", "speak warnings and scene sentences"],
    ["OCR", "read signs and find targets"],
    ["Path recognition", "add a model for walkable paths"],
  ];
  fw.forEach(([h, d], i) => {
    const y = 2.1 + i * 0.9;
    T(s, h, { x: 6.4, y, w: 2.9, h: 0.3, fontSize: 14, bold: true });
    T(s, d, { x: 6.4, y: y + 0.32, w: 2.9, h: 0.45, fontSize: 12 });
  });
}

// ======================= Demo (after conclusion) =======================
pres.addSection({ title: "Implementation & Demo" });
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Implementation & Demo" });
  s.addText("IMPLEMENTATION & DEMO", { placeholder: "section" });
  s.addText("Live Demo on Rubik Pi 3", { placeholder: "title" });
  s.addShape(pres.shapes.ISOSCELES_TRIANGLE, { x: 0.65, y: 2.65, w: 0.55, h: 0.5, rotate: 90, fill: { color: C.background1 }, line: { color: C.background1 }, hyperlink: { url: DEMO_URL, tooltip: "Play demo video" } });
  T(s, [{ text: "Recorded video", options: { hyperlink: { url: DEMO_URL, tooltip: "Play demo video" }, color: C.background1 } }], { x: 1.45, y: 2.6, w: 6, h: 0.6, fontSize: 24, bold: true, color: C.background1, valign: "middle" });
}

// ======================= 15. References =======================
pres.addSection({ title: "References" });
{
  const s = slide("CONTENT", "References", "References");
  const refs = [
    "KBS News. Video report on AI glasses with Korean-language support causing a stir in exam halls — thumbnail used on slide 2.",
    "STMicroelectronics. VL53L7CX time-of-flight 8×8 multizone ranging sensor — product page and datasheet.",
    "Texas Instruments. IWRL6432BOOST evaluation module for the 60 GHz IWRL6432 mmWave sensor — product page.",
    "Z. Ge, S. Liu, F. Wang, Z. Li, J. Sun. YOLOX: Exceeding YOLO Series in 2021. arXiv:2107.08430, 2021.",
    "R. Ranftl, K. Lasinger, D. Hafner, K. Schindler, V. Koltun. Towards Robust Monocular Depth Estimation: Mixing Datasets for Zero-Shot Cross-Dataset Transfer (MiDaS). IEEE TPAMI 44(3), 2022.",
    "Qwen Team. Qwen3 Technical Report. arXiv:2505.09388, 2025.",
    "A. Milan, L. Leal-Taixé, I. Reid, S. Roth, K. Schindler. MOT16: A Benchmark for Multi-Object Tracking. arXiv:1603.00831, 2016 (MOT17 sequences).",
    "Qualcomm AI Hub (model export to QNN context binaries); ggml-org llama.cpp (OpenCL backend for Adreno).",
  ];
  T(s, refs.map((t, i) => ({ text: t, options: { breakLine: i < refs.length - 1 } })), { x: 0.5, y: 1.4, w: 9.0, h: 3.7, fontSize: 12, paraSpaceAfter: 7 });
}

(async () => {
  // page numbers as "current/total" (title and evaluation placeholders stay unnumbered)
  const total = pres.slides.length;
  pres.slides.forEach((sl, i) => {
    const m = sl._slideLayout && sl._slideLayout._name;
    if (m === "TITLE" || m === "CONTENT_BARE") return;
    T(sl, `${i + 1}/${total}`, { x: 8.7, y: 5.27, w: 0.8, h: 0.25, fontSize: 10, align: "right", valign: "middle", color: m === "DARK" ? C.background2 : C.text1, objectName: "page-number" });
  });
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  // speaker notes live in speaker_notes.json (EN + KO script); pptxgenjs cannot write multi-paragraph notes
  execFileSync("python3", [path.join(DIR, "apply_notes.py"), OUT, path.join(DIR, "speaker_notes.json")], { stdio: "inherit" });
  console.log("wrote", OUT);
})();
