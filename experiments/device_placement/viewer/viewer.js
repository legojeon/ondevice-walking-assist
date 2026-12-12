const el = id => document.getElementById(id);
const camera = el("camera"), heat = el("heat");
const source = document.createElement("canvas");
const ctx = camera.getContext("2d"), src = source.getContext("2d"), depthCtx = heat.getContext("2d");
// FFNet 분할 화면은 데모에서 표시하지 않는다 (프레임에 실려 와도 그리지 않음)
const overlay = el("tofOverlay"), grid = overlay.getContext("2d");
let current = null, paused = false;

function readFrame(buffer) {
  const view = new DataView(buffer);
  const n = view.getUint32(0, true);
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, n)));
  meta.yolo_score_threshold ??= 0.70;
  meta.objects = (meta.objects ?? []).filter(object => object.score > meta.yolo_score_threshold);
  const {w, h, dw, dh, sw = 0, sh = 0} = meta;
  const size = w*h*3/2, offset = 4+n;
  const depthBytes = dw * dh * 4, maskOffset = offset + size + depthBytes;
  if (maskOffset + sw*sh !== buffer.byteLength) throw new Error("Invalid frame length");
  return {meta, nv12: new Uint8Array(buffer, offset, size),
    depths: new DataView(buffer, offset+size, depthBytes), labels: new Uint8Array(buffer, maskOffset, sw*sh)};
}

function cameraPixels({meta: {w, h}, nv12}) {
  source.width = w; source.height = h;
  const img = src.createImageData(w, h);
  for (let y=0; y<h; y++) {
    for (let x=0; x<w; x++) {
      const i=y*w+x, j=w*h+(y>>1)*w+(x & ~1);
      const Y=1.164*(nv12[i]-16), U=nv12[j]-128, V=nv12[j+1]-128;
      img.data[4*i]=Y+1.596*V; img.data[4*i+1]=Y-.392*U-.813*V;
      img.data[4*i+2]=Y+2.017*U; img.data[4*i+3]=255;
    }
  }
  src.putImageData(img,0,0);
}

function drawDepth({meta: {dw, dh}, depths}) {
  if (!dw || !dh) {
    depthCtx.clearRect(0,0,heat.width,heat.height);
    return;
  }
  heat.width=dw; heat.height=dh;
  const img=depthCtx.createImageData(dw,dh);
  let low=Infinity, high=-Infinity;
  for (let i=0; i<dw*dh; i++) {
    const v=depths.getFloat32(4*i,true);
    if (Number.isFinite(v)) { low=Math.min(low,v); high=Math.max(high,v); }
  }
  for (let i=0; i<dw*dh; i++) {
    const v=depths.getFloat32(4*i,true);
    const t=Number.isFinite(v) ? (v-low)/Math.max(1e-8,high-low) : 0;
    img.data[4*i]=25+220*t; img.data[4*i+1]=30+195*t;
    img.data[4*i+2]=65+40*t; img.data[4*i+3]=255;
  }
  depthCtx.putImageData(img,0,0);
}

function label(text, x, y, color) {
  const width=ctx.measureText(text).width+8;
  x=Math.max(0,Math.min(x,camera.width-width)); y=Math.max(18,Math.min(camera.height,y));
  ctx.fillStyle="#0c141deb"; ctx.fillRect(x,y-17,width,17);
  ctx.fillStyle=color; ctx.fillText(text,x+4,y-4);
}

// Project equal angular zones with the same pinhole axes as tof_zone_to_image.
function gridEdges(cameraFov, tofFov, flip, pixels) {
  const halfAngle = Math.PI / 360;
  const span = 2 * Math.tan(cameraFov * halfAngle);
  return Array.from({length:9}, (_, i) => {
    const boundary = flip ? 8 - i : i;
    const angle = (boundary / 4 - 1) * tofFov * halfAngle;
    return pixels * (0.5 + Math.tan(angle) / span);
  });
}

function roiEdges(center, span, pixels) {
  return Array.from({length:9}, (_, i) => (center + (i / 8 - .5) * span) * pixels);
}

// OpenCV INTER_CUBIC uses four taps, a=-0.75 and half-pixel source coordinates.
const cubicTaps = Array.from({length:64}, (_, i) => {
  const x = (i + .5) / 8 - .5, base = Math.floor(x);
  return Array.from({length:4}, (_, k) => {
    const src = base + k - 1, d = Math.abs(x - src);
    const weight = d <= 1 ? (1.25*d - 2.25)*d*d + 1 : ((-.75*d + 3.75)*d - 6)*d + 3;
    return [Math.max(0, Math.min(7, src)), weight];
  });
});

function interpolateTof(zones) {
  const valid = Array.from(zones.keys()).filter(i => Number.isFinite(zones[i]));
  if (!valid.length) return null;
  const min = Math.min(...valid.map(i => zones[i])), max = Math.max(...valid.map(i => zones[i]));
  const filled = zones.map((mm, i) => {
    if (Number.isFinite(mm)) return mm;
    let best = Infinity, nearest;
    for (const j of valid) {
      const d = ((i >> 3) - (j >> 3))**2 + ((i % 8) - (j % 8))**2;
      if (d < best) { best = d; nearest = j; }
    }
    return zones[nearest];
  });
  const rows = new Float32Array(8*64), dense = new Float32Array(64*64);
  for (let r=0; r<8; r++) for (let x=0; x<64; x++) {
    for (const [c, w] of cubicTaps[x]) rows[r*64+x] += filled[r*8+c]*w;
  }
  for (let y=0; y<64; y++) for (let x=0; x<64; x++) {
    let mm = 0;
    for (const [r, w] of cubicTaps[y]) mm += rows[r*64+x]*w;
    dense[y*64+x] = Number.isFinite(zones[(y >> 3)*8+(x >> 3)]) ? Math.max(min, Math.min(max, mm)) : NaN;
  }
  return dense;
}

const tofSurface = document.createElement("canvas");
tofSurface.width = tofSurface.height = 64;
function drawTofSurface(zones, xs, ys) {
  const dense = interpolateTof(zones);
  if (!dense) return;
  const surface = tofSurface.getContext("2d"), pixels = surface.createImageData(64, 64);
  // Near red, far blue, matching the calibration viewer's 3500 mm colour scale.
  const jet = x => 255*Math.max(0, Math.min(1, 1.5-Math.abs(x)));
  for (let i=0; i<dense.length; i++) {
    if (!Number.isFinite(dense[i])) continue;
    const level = 4*(1 - Math.min(1, dense[i]/3500));
    pixels.data.set([jet(level-3), jet(level-2), jet(level-1), 115], i*4);
  }
  surface.putImageData(pixels,0,0);
  grid.imageSmoothingEnabled = false;
  grid.drawImage(tofSurface,xs[0],ys[0],xs[8]-xs[0],ys[8]-ys[0]);
}

function drawTof(tof) {
  grid.clearRect(0,0,overlay.width,overlay.height);
  const sample = tof?.state === "sample";
  const gridAvailable = sample || tof?.radar_anchors > 0;
  el("tofLegend").hidden = !(gridAvailable && tof.projection && current?.meta.dw && current.meta.dh);
  const cm = mm => (mm / 10).toFixed(1);
  if (gridAvailable && current?.meta.dw && current.meta.dh && tof.projection) {
    const p = tof.projection;
    const w = overlay.width = 2*current.meta.w, h = overlay.height = 2*current.meta.h;
    let zones = tof.zones_mm, xs, ys;
    if (p.roi) {
      const [cx, cy, width, height] = p.roi;
      xs = roiEdges(cx, width, w);
      ys = roiEdges(cy, height, h);
      zones = p.order.map(i => tof.zones_mm[i]);
      drawTofSurface(zones, xs, ys);
    } else {
      xs = gridEdges(p.cam_hfov, p.tof_fov, p.flip_x, w);
      ys = gridEdges(p.cam_vfov, p.tof_fov, p.flip_y, h);
    }
    grid.font = "bold 13px system-ui"; grid.textAlign = "center"; grid.textBaseline = "middle";
    for (let i=0; i<64; i++) {
      const row = Math.floor(i/8), col = i%8;
      const x = Math.min(xs[col],xs[col+1]), y = Math.min(ys[row],ys[row+1]);
      const width = Math.abs(xs[col+1]-xs[col]), height = Math.abs(ys[row+1]-ys[row]);
      if (x+width<=0 || y+height<=0 || x>=w || y>=h) continue;
      grid.lineWidth = 1;
      grid.strokeStyle = "rgba(28,52,51,.8)"; grid.strokeRect(x,y,width,height);
      const cx = x+width/2, cy = y+height/2;
      if (cx<0 || cx>w || cy<0 || cy>h) continue;
      const measured = zones[i];
      const estimate = tof.midas_mm?.[p.roi ? p.order[i] : i];
      const text = measured != null ? cm(measured) : Number.isFinite(estimate) ? "≈" + cm(estimate) : "—";
      grid.strokeStyle = "#15201e"; grid.lineWidth = 3;
      grid.strokeText(text,cx,cy,width-2);
      grid.fillStyle = measured != null ? "#acffcf" : Number.isFinite(estimate) ? "#ffe29a" : "#ddd";
      grid.fillText(text,cx,cy,width-2);
    }
  }
}

const logView = el("logView"), entries = el("entries");
const clock = new Intl.DateTimeFormat("en-GB", {hour:"2-digit", minute:"2-digit", second:"2-digit", hourCycle:"h23"});
const logLimit = 1000;
let lastAnswerFrame = null, lastFrame = null;
let alertSession = null, lastAlertId = 0;

// 최신 로그가 맨 위. 사용자가 아래로 내려 읽는 중이면 새 줄이 들어와도 보던 위치를 유지한다
function atLatest() {
  return logView.scrollTop < 3;
}

function logAnswer(message, source) {
  const follow = atLatest();
  const row = document.createElement("li"), time = document.createElement("time");
  const body = document.createElement("p");
  const now = new Date();
  time.dateTime = now.toISOString();
  time.textContent = clock.format(now) + (source === "cpu" ? " · CPU Emergency" : " · SLM");
  body.textContent = message;
  row.append(time, body);
  el("empty").hidden = true;
  entries.prepend(row);
  if (entries.childElementCount > logLimit) entries.lastElementChild.remove();
  if (follow) logView.scrollTop = 0;
  else logView.scrollTop += row.getBoundingClientRect().height;
  el("latest").hidden = atLatest();
}
logView.addEventListener("scroll", () => { el("latest").hidden = atLatest(); }, {passive:true});
el("latest").onclick = () => { logView.scrollTop = 0; logView.focus(); };

function indicator(id, text, active = false) {
  const node = el(id);
  if (node.textContent !== text) node.textContent = text;
  node.toggleAttribute("data-active", active);
}

function reportFrame(m) {
  if (lastFrame !== null && m.frame < lastFrame) lastAnswerFrame = null;
  lastFrame = m.frame;
  indicator("cameraState", "Live", true);
  const detections = m.objects.length;
  indicator("yoloState", detections + (detections === 1 ? " object" : " objects"), true);
  const tof = m.tof;
  indicator("tofState", tof?.state === "sample" ? tof.valid_zones + "/64" : tof?.state === "off" ? "Off" : "Waiting", tof?.state === "sample");
  const matches = m.objects.filter(o => o.radar).length;
  const radar = !m.radar_on ? "Off" : m.radar_skew_ms == null ? "Waiting" : matches + (matches === 1 ? " match" : " matches");
  indicator("radarState", radar, Boolean(m.radar_on && m.radar_skew_ms != null));
  el("radarState").title = m.radar_on && m.radar_mount === "nominal" ? "Nominal mounting geometry" : "";
  const depths = {affine: "Calibrated", scale_only: "Scaled"};
  indicator("depthState", m.dw && m.dh ? depths[tof?.midas_method] ?? "Relative" : "Waiting", Boolean(m.dw && m.dh));
  const answer = m.slm;
  indicator("slmState", answer?.state === "ready" ? "Ready" : answer?.state === "off" ? "Off" : "Waiting", answer?.state === "ready");
  if (Array.isArray(m.alerts)) {
    if (alertSession !== m.alert_session) {
      alertSession = m.alert_session;
      lastAlertId = 0;
    }
    for (const alert of m.alerts) {
      if (alert.id <= lastAlertId) continue;
      lastAlertId = alert.id;
      const message = alert.message?.trim();
      if (message) logAnswer(message, alert.source);
    }
    return;
  }
  if (answer?.state !== "ready" || answer.frame === lastAnswerFrame) return;
  lastAnswerFrame = answer.frame;
  const message = answer.text?.trim();
  if (message) logAnswer(message);
}

function showWaiting(message) {
  for (const id of ["cameraState","yoloState","tofState","radarState","depthState","slmState"]) indicator(id, message);
}

function draw() {
  if (!current) return;
  const m=current.meta, w=camera.width=2*m.w, h=camera.height=2*m.h;
  ctx.drawImage(source,0,0,w,h); ctx.font="13px system-ui"; ctx.lineWidth=2;
  for (const stage of document.querySelectorAll(".stage")) stage.style.aspectRatio = m.w + "/" + m.h;
  for (const o of m.objects) {
    const [x0,y0,x1,y1]=o.box;
    ctx.strokeStyle=o.radar ? "#ffb752" : "#64ecb8"; ctx.strokeRect(x0*w,y0*h,(x1-x0)*w,(y1-y0)*h);
    const percent = (o.score * 100).toFixed(1);
    const thresholdPercent = m.yolo_score_threshold * 100;
    const scoreText = Number(percent) <= thresholdPercent ? ">" + Math.round(thresholdPercent) : percent;
    const info = ["#" + o.tid, o.label, scoreText + "%"];
    if (o.dist_m != null) info.push(o.dist_m.toFixed(1) + " m");
    if (o.motion !== "unknown" && o.motion !== "steady") info.push(o.motion);
    if (o.moving) info.push(o.moving === "left" ? "← left" : "→ right");
    label(info.join(" · "), x0*w, y0*h, "#a8ffd7");
    if (o.radar) {
      const r=o.radar, parts=["#"+r.id];
      if (r.speed_mps!=null) parts.push(r.speed_mps.toFixed(1)+" m/s");
      if (r.lateral_motion) parts.push(r.lateral_motion==="left"?"← Left":"→ Right");
      label(parts.join(" · "),x0*w,y1*h,"#ffcb75");
    }
  }
  for (const [id,x,y] of m.points) {
    ctx.strokeStyle="#ffb752"; ctx.beginPath(); ctx.arc(x*w,y*h,5,0,2*Math.PI); ctx.stroke();
    label("#"+id,x*w+7,y*h,"#ffcb75");
  }
  drawDepth(current);
  drawTof(m.tof);
  if (m.dw && m.dh) {
    const w = overlay.width, h = overlay.height;
    grid.font = "bold 13px system-ui"; grid.textAlign = "left"; grid.textBaseline = "bottom";
    for (const o of m.objects) {
      if (!o.radar?.uv) continue;
      const r = o.radar, [x0,y0,x1,y1] = o.box;
      grid.strokeStyle = "#ffb752"; grid.lineWidth = 2;
      grid.strokeRect(x0*w,y0*h,(x1-x0)*w,(y1-y0)*h);
      grid.fillStyle = "#ffcb75";
      grid.fillRect(r.uv[0]*w-2,r.uv[1]*h-2,4,4);
      const text = "#" + r.id + " · Z " + r.depth_m.toFixed(2) + " m" + (r.grid_anchor ? " · Anchor" : "");
      grid.strokeStyle = "#192022"; grid.lineWidth = 3;
      const x = Math.min(Math.max(0,x0*w),Math.max(0,w-grid.measureText(text).width));
      const y = Math.max(15,y0*h);
      grid.strokeText(text,x,y); grid.fillText(text,x,y);
    }
  }
  reportFrame(m);
}

el("pause").onclick=()=>{
  paused=!paused;
  el("pause").textContent = paused ? "Resume" : "Pause";
  el("pause").setAttribute("aria-label", paused ? "Resume preview" : "Pause preview");
  showWaiting(paused ? "Paused" : "Waiting");
};
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function clearFrame(message) {
  current=null;
  ctx.clearRect(0,0,camera.width,camera.height);
  depthCtx.clearRect(0,0,heat.width,heat.height);
  drawTof(null);
  showWaiting(message);
}

async function loop() {
  while (true) {
    if (paused || document.hidden) { await wait(200); continue; }
    try {
      const response=await fetch("/frame",{headers:{"X-Preview":"1"},cache:"no-store"});
      if (response.status===204) { if (!paused) clearFrame("Waiting"); continue; }
      if (!response.ok) throw new Error();
      const frame=readFrame(await response.arrayBuffer());
      if (!paused && !document.hidden) { current=frame; cameraPixels(frame); draw(); }
    } catch {
      if (!paused) clearFrame("Offline");
      await wait(800);
    }
  }
}
loop();
