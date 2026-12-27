import { useEffect, useRef, useState } from "react";
import { Pause, Play, Maximize2, Minimize2 } from "lucide-react";
import type { Check, Guide, Scenario } from "./api";

type P = {
  checks: Check[];
  guide?: Guide;
  scenario?: Scenario;
  onSelect: (id: string) => void;
};
type XY = [number, number];
const tau = 2 * Math.PI;
function rand(i: number) {
  const k = Math.sin(i * 371.37 + 711.413) * 54672.127;
  return k - Math.floor(k);
}
const colors = ["#a59afd", "#ffac69", "#fe708f", "#4ce6cc", "#98a9ff"];
function prism(ctx: CanvasRenderingContext2D, w: number, h: number, t: number) {
  const cx = w * 0.46,
    cy = h * 0.49 + Math.sin(t * 0.75) * 4,
    s = Math.min(w * 0.34, h * 0.6);
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(s, s);
  const path = (
    pts: XY[],
    stroke: string,
    fill?: CanvasGradient | string,
    width = 0.004,
  ) => {
    ctx.beginPath();
    pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    if (fill) {
      ctx.closePath();
      ctx.fillStyle = fill;
      ctx.fill();
    }
    ctx.lineWidth = width;
    ctx.strokeStyle = stroke;
    ctx.stroke();
  };
  const grad = (
    x: number,
    y: number,
    a: number,
    b: number,
    ...col: string[]
  ) => {
    let g = ctx.createLinearGradient(x, y, a, b);
    col.forEach((c, i) => g.addColorStop(i / (col.length - 1), c));
    return g;
  };
  const glow = (x: number, y: number, r: number, color: string) => {
    let g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color);
    g.addColorStop(1, "transparent");
    ctx.fillStyle = g;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  };
  ctx.globalCompositeOperation = "lighter";
  glow(0, 0, 1.07, "#6137dd55");
  glow(0.26, 0.02, 0.55, "#176ec35a");
  ctx.globalCompositeOperation = "source-over";
  const top: XY = [0.025, -0.562],
    l: XY = [-0.555, 0.324],
    r: XY = [0.484, 0.415],
    center: XY = [0.06, 0.175];
  const ink = "#b8b5ffbd";
  path(
    [l, top, center],
    ink,
    grad(-0.42, 0.3, 0.16, 0.17, "#a289ff", "#38217f", "#131236", "#6543d0"),
  );
  path(
    [center, top, r],
    ink,
    grad(0.37, -0.28, 0.08, 0.35, "#e7e6ff", "#6963e1", "#131545", "#313e9f"),
  );
  path(
    [r, center, l],
    ink,
    grad(-0.4, 0.13, 0.05, 0.44, "#a1a3f9", "#3c2c9c", "#110e2c", "#7353e1"),
  );
  path([l, [-0.015, -0.375], top], ink, "#dcdbff66");
  path([top, [0.1, 0.157], center], ink, "#eceaff59");
  path([center, [0.378, 0.363], r], ink, "#8885ff66");
  path([l, r, [0.029, 0.348]], ink, "#8b7efaa6");
  ctx.globalCompositeOperation = "lighter";
  for (let i = 0; i < 80; i++) {
    const y = (i / 80 - 0.5) * 0.35;
    ctx.beginPath();
    ctx.moveTo(-2.4, y * 1.9 + 0.07);
    ctx.bezierCurveTo(
      -1.23,
      y * 1.7 + Math.sin(i * 0.1 + t) * 0.26,
      -1,
      y * 0.01,
      -0.25,
      -0.075 + y * 0.07,
    );
    ctx.lineWidth = 0.0018;
    ctx.strokeStyle = i % 4 ? "#8a65ff45" : "#bbdcff75";
    ctx.stroke();
  }
  path(
    [
      [-2, -0.075],
      [-0.255, -0.075],
      [0.31, 0.052],
    ],
    "#fafaff",
    undefined,
    0.008,
  );
  for (let i = 0; i < 95; i++) {
    let f = i / 94;
    ctx.beginPath();
    ctx.moveTo(-0.26, -0.075);
    ctx.lineTo(0.282, 0.044 + (f - 0.5) * 0.06);
    ctx.bezierCurveTo(
      0.78,
      0.08 + (f - 0.5) * 0.68,
      1.13,
      (f - 0.5) * 1.2 + 0.08 * Math.sin(t + f * 9),
      2.25,
      (f - 0.5) * 1.72,
    );
    ctx.strokeStyle =
      "hsla(" + (173 + f * 146) + ",100%,66%," + (i % 5 ? 0.35 : 0.77) + ")";
    ctx.lineWidth = i % 3 ? 0.002 : 0.004;
    ctx.stroke();
  }
  glow(-0.267, -0.075, 0.22, "#857dff");
  glow(0.29, 0.04, 0.26, "#21b9ff");
  glow(0.29, 0.04, 0.085, "#ffffff");
  glow(0.022, -0.554, 0.095, "#dedcff");
  glow(-0.555, 0.324, 0.12, "#aa7aff");
  path([l, top, r, l], "#ddddffdd", undefined, 0.005);
  ctx.restore();
}

export default function Field({ checks, guide, scenario, onSelect }: P) {
  const ref = useRef<HTMLCanvasElement>(null),
    panel = useRef<HTMLDivElement>(null);
  const [paused, toggle] = useState(
    () => matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  const [full, expand] = useState(false);
  const [tip, hover] = useState<{ x: number; y: number; i: number }>();
  const points = useRef<XY[]>([]),
    time = useRef(0);
  const data = useRef({ checks, guide, scenario });
  data.current = { checks, guide, scenario };
  const intro = !guide;
  useEffect(() => {
    const canvas = ref.current!,
      ctx = canvas.getContext("2d")!;
    let w = 0,
      h = 0,
      frame = 0,
      last = 0;
    function fit() {
      w = canvas.clientWidth;
      h = canvas.clientHeight;
      const d = Math.min(devicePixelRatio, 2);
      canvas.width = Math.round(w * d);
      canvas.height = Math.round(h * d);
      ctx.setTransform(d, 0, 0, d, 0, 0);
      draw(0, true);
    }
    function draw(now: number, resize = false) {
      if (!resize) frame = requestAnimationFrame((v) => draw(v));
      if (w < 1 || h <= 22) return;
      if (!resize && (now - last < 32 || document.hidden)) return;
      if (!paused && !resize) time.current += Math.min(40, now - last) / 1000;
      if (!resize) last = now;
      const t = time.current,
        { checks, guide, scenario } = data.current;
      ctx.clearRect(0, 0, w, h);
      if (!guide) prism(ctx, w, h, t);
      let rec = new Set(scenario?.recoveredIds),
        late = new Set(guide?.late),
        quiet = new Set(guide?.silent);
      let cols = w < 450 ? 16 : 20,
        rows = Math.ceil(checks.length / cols),
        gap = Math.min((w * 0.88) / cols, (h - 22) / rows);
      checks.forEach((c, i) => {
        let x, y, r, color;
        if (!guide) {
          const pos = (rand(i + 52) + t * (0.023 + rand(i + 1101) * 0.04)) % 1;
          x = pos * w;
          const d = pos - 0.46,
            range = 0.14 + Math.abs(d) * 1.38;
          y =
            h * (0.48 + (rand(i + 876) - 0.5) * (i % 4 ? range : 0.98)) +
            Math.sin(i + t * 0.84) * 5;
          if (Math.abs(d) < 0.125 && Math.abs(y - h * 0.5) < w * 0.127)
            y += (y < h * 0.5 ? -1 : 1) * Math.min(h * 0.32, w * 0.136);
          r = 0.6 + rand(i + 124) * 1.58;
          color = pos < 0.5 ? "#c1adff" : y < h * 0.49 ? "#7edcfe" : "#d3a6ff";
        } else {
          x = w / 2 + ((i % cols) - (cols - 1) / 2) * gap;
          y = h / 2 + (Math.floor(i / cols) - (rows - 1) / 2) * gap;
          color = rec.has(c.id)
            ? colors[3]
            : late.has(c.id)
              ? quiet.has(c.id) || scenario
                ? colors[1]
                : colors[2]
              : colors[4];
          r = gap * (late.has(c.id) ? 0.238 : 0.15);
        }
        const prev = points.current[i];
        if (prev && !resize && !paused && guide) {
          x = prev[0] + (x - prev[0]) * 0.17;
          y = prev[1] + (y - prev[1]) * 0.17;
        }
        points.current[i] = [x, y];
        ctx.fillStyle = color;
        const bright = !guide || late.has(c.id);
        ctx.globalAlpha = bright ? 0.78 + 0.22 * Math.sin(i + t * 2) : 0.54;
        ctx.beginPath();
        ctx.arc(x, y, r, 0, tau);
        ctx.fill();
        if (bright) {
          ctx.globalAlpha = 0.12;
          ctx.beginPath();
          ctx.arc(x, y, r * 1.85, 0, tau);
          ctx.fill();
        }
        if (guide && late.has(c.id) && !quiet.has(c.id) && !scenario) {
          ctx.globalAlpha = 1;
          ctx.strokeStyle = colors[2];
          ctx.lineWidth = 1.35;
          ctx.beginPath();
          ctx.arc(x, y, r * 1.65, 0, tau);
          ctx.stroke();
        }
      });
      ctx.globalAlpha = 1;
    }
    let ro = new ResizeObserver(fit);
    ro.observe(canvas);
    fit();
    frame = requestAnimationFrame((v) => draw(v));
    return () => {
      ro.disconnect();
      cancelAnimationFrame(frame);
    };
  }, [paused]);
  useEffect(() => {
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape") expand(false);
    }
    window.addEventListener("keydown", escape);
    return () => window.removeEventListener("keydown", escape);
  }, []);
  function closest(e: React.PointerEvent | React.MouseEvent) {
    const box = ref.current!.getBoundingClientRect();
    const i = points.current.findIndex(
      ([x, y]) =>
        Math.hypot(x - e.clientX + box.left, y - e.clientY + box.top) <
        (box.width < 450 ? 9 : 13),
    );
    return i < 0
      ? undefined
      : {
          x: Math.max(68, Math.min(box.width - 68, points.current[i][0])),
          y: points.current[i][1],
          i,
        };
  }
  return (
    <div className={"field " + (full ? "expanded" : "")} ref={panel}>
      <div className="row between fieldTop">
        <span className="chip">
          <span className="live" />{" "}
          {intro
            ? "Muestra activa"
            : scenario
              ? "Simulación"
              : "Impacto observado"}
        </span>
        <div className="row">
          <button
            className="icon"
            aria-label={paused ? "Reanudar animación" : "Pausar animación"}
            onClick={() => toggle(!paused)}
          >
            {paused ? <Play /> : <Pause />}
          </button>
          <button
            className="icon"
            aria-label={full ? "Reducir" : "Ampliar"}
            onClick={() => expand(!full)}
          >
            {full ? <Minimize2 /> : <Maximize2 />}
          </button>
        </div>
      </div>
      <div className="map">
        <span className="mapExplain">{intro?"Cada luz es una solicitud. Investiga para ver los tiempos.":scenario?"Verde · "+scenario.recovered+" informes que el respaldo recuperaría":"Pulsa un punto para consultar su tiempo y sus mensajes."}</span>
        <canvas
          ref={ref}
          aria-label="200 verificaciones simuladas. También puedes abrirlas desde Ver registros"
          style={{ cursor: tip ? "pointer" : "default" }}
          onPointerMove={(e) => {
            if (guide) hover(closest(e));
          }}
          onPointerLeave={() => hover(undefined)}
          onClick={(e) => {
            let p = closest(e);
            if (guide && p) onSelect(checks[p.i].id);
          }}
        />
        {tip && guide && (
          <span className="tooltip" style={{ left: tip.x, top: tip.y }}>
            {checks[tip.i].id} · {checks[tip.i].seconds} s
          </span>
        )}
      </div>
      <div className="legend">
        {intro ? (
          <>
            <span>
              <i />1 punto = 1 verificación
            </span>
            <span>200 en total</span>
          </>
        ) : (
          <>
            <span>
              <i />A tiempo
            </span>
            <span>
              <i className="amber" />
              {scenario ? "Demora" : "Sin reclamo"}
            </span>
            <span>
              <i className={scenario ? "green" : "pink"} />
              {scenario ? "Recuperada" : "Con reclamo"}
            </span>
          </>
        )}
      </div>
    </div>
  );
}
