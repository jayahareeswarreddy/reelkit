/* The component library. Every piece here was used in a published reel; see STYLE.md for when to use which.
   Times are scene-relative FRAMES, usually from at(KEY, "word"). */
import React from "react";
import {AbsoluteFill, interpolate, spring, useCurrentFrame} from "remotion";
import {C, FPS, GREY, INK, MONO, OUT, SANS, SERIF, clamp, ease} from "./lib";

/* ---------- motion helpers ---------- */
/** spring 0..1 starting at frame a. damping low = bouncier */
export const sp = (f: number, a: number, damping = 13, stiffness = 190) => spring({frame: f - a, fps: FPS, config: {damping, stiffness, mass: 0.65}});
/** default entrance: rise + settle */
export const rise = (p: number, d = 40): React.CSSProperties => ({opacity: Math.min(1, p * 1.8), transform: `translateY(${(1 - p) * d}px) scale(${0.9 + 0.1 * p})`});
/** slam in from big (titles, stamps) */
export const slam = (p: number): React.CSSProperties => ({opacity: Math.min(1, p * 2.2), transform: `scale(${1.6 - 0.6 * p})`, display: "inline-block"});
/** horizontal shake for a failure, starting at frame a */
export const shake = (f: number, a: number, amp = 14) => (f >= a && f < a + 12 ? Math.sin((f - a) * 2.2) * amp * (1 - (f - a) / 12) : 0);
/** text typed out from frame `from` at `cps` characters a second */
export const typed = (f: number, text: string, from: number, cps = 40) => text.slice(0, Math.max(0, Math.floor(((f - from) / FPS) * cps)));
export const hexA = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

/* ---------- layout ----------
   y 150-450  heading / title zone        y 470-1380  the stage (WIN)
   y 1394     source line                  y 1450+     kinetic captions (automatic) */
export const WIN = {x: 50, y: 470, w: 980, h: 910};

/* ---------- icons: simple line icons in SVG (never emoji: they render differently per machine) ---------- */
export type IconName = "search" | "mail" | "cal" | "calc" | "fridge" | "cart" | "pan" | "cursor" | "shield" | "remote" | "book" | "oven" | "lock" | "unlock" | "alert" | "play"
  | "code" | "chat" | "user" | "users" | "globe" | "phone" | "cloud" | "db" | "bolt" | "clock" | "star" | "heart" | "gear" | "file" | "image" | "chart" | "key" | "eye" | "trash" | "money";
export const ICONS: IconName[] = ["search", "mail", "cal", "calc", "fridge", "cart", "pan", "cursor", "shield", "remote", "book", "oven", "lock", "unlock", "alert", "play", "code", "chat", "user",
  "users", "globe", "phone", "cloud", "db", "bolt", "clock", "star", "heart", "gear", "file", "image", "chart", "key", "eye", "trash", "money"];
export const Icon: React.FC<{n: IconName; s?: number; c?: string}> = ({n, s = 48, c = "#fff"}) => {
  const st = {stroke: c, strokeWidth: 2, fill: "none", strokeLinecap: "round" as const, strokeLinejoin: "round" as const};
  const d: Record<IconName, React.ReactNode> = {
    search: <><circle cx="10.5" cy="10.5" r="6" {...st} /><path d="M15 15l5 5" {...st} /></>,
    mail: <><rect x="3" y="5.5" width="18" height="13" rx="2" {...st} /><path d="M3.5 7l8.5 6 8.5-6" {...st} /></>,
    cal: <><rect x="3.5" y="5" width="17" height="15" rx="2" {...st} /><path d="M3.5 9.5h17M8 3v4M16 3v4" {...st} /></>,
    calc: <><rect x="5" y="3" width="14" height="18" rx="2" {...st} /><path d="M8 7h8M8.5 12h.01M12 12h.01M15.5 12h.01M8.5 16h.01M12 16h.01M15.5 16h.01" {...st} /></>,
    fridge: <><rect x="6" y="2.5" width="12" height="19" rx="2" {...st} /><path d="M6 10h12M9 5.5v2M9 13v3" {...st} /></>,
    cart: <><path d="M3 4h2.5l2.2 10.5h10.6L20.5 7H6.5" {...st} /><circle cx="9" cy="19" r="1.4" {...st} /><circle cx="17" cy="19" r="1.4" {...st} /></>,
    pan: <><path d="M3 12h13a5 5 0 0 1-5 5H8a5 5 0 0 1-5-5z" {...st} /><path d="M16 12.5h5" {...st} /></>,
    shield: <><path d="M12 3l7.5 3v5.5c0 4.5-3.2 8-7.5 9.5-4.3-1.5-7.5-5-7.5-9.5V6z" {...st} /><path d="M9 12l2.2 2.2L15.5 10" {...st} /></>,
    remote: <><rect x="8.5" y="2.5" width="7" height="19" rx="3.5" {...st} /><circle cx="12" cy="8" r="2" {...st} /><path d="M12 13.5v.01M12 16.5v.01" {...st} /></>,
    book: <><path d="M4 5.5c3-1.5 5.5-1.5 8 .5 2.5-2 5-2 8-.5V19c-3-1.5-5.5-1.5-8 .5-2.5-2-5-2-8-.5z" {...st} /><path d="M12 6v13" {...st} /></>,
    oven: <><rect x="3.5" y="3.5" width="17" height="17" rx="2" {...st} /><path d="M3.5 8h17" {...st} /><rect x="7" y="11" width="10" height="6.5" rx="1" {...st} /></>,
    lock: <><rect x="5" y="10.5" width="14" height="10" rx="2" {...st} /><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3" {...st} /></>,
    unlock: <><rect x="5" y="10.5" width="14" height="10" rx="2" {...st} /><path d="M8 10.5V7.5a4 4 0 0 1 7.6-1.7" {...st} /></>,
    alert: <><path d="M12 3.5l9 16H3z" {...st} /><path d="M12 10v4.5M12 17.2v.01" {...st} /></>,
    play: <><circle cx="12" cy="12" r="9" {...st} /><path d="M10 8.5l5.5 3.5-5.5 3.5z" {...st} /></>,
    code: <path d="M8.5 7L3.5 12l5 5M15.5 7l5 5-5 5M13.5 5l-3 14" {...st} />,
    chat: <path d="M4 5h16v11H9l-5 4z" {...st} />,
    user: <><circle cx="12" cy="8" r="4" {...st} /><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5" {...st} /></>,
    users: <><circle cx="9" cy="8" r="3.5" {...st} /><circle cx="17" cy="9" r="2.8" {...st} /><path d="M2.5 20c0-3.5 3-5.5 6.5-5.5s6.5 2 6.5 5.5M15.5 14.8c3 0 6 1.6 6 4.7" {...st} /></>,
    globe: <><circle cx="12" cy="12" r="9" {...st} /><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18" {...st} /></>,
    phone: <><rect x="6.5" y="2.5" width="11" height="19" rx="2.5" {...st} /><path d="M11 18.5h2" {...st} /></>,
    cloud: <path d="M7 18h10.5a4 4 0 0 0 .5-8 6 6 0 0 0-11.5 1.5A3.3 3.3 0 0 0 7 18z" {...st} />,
    db: <><ellipse cx="12" cy="5.5" rx="7" ry="2.8" {...st} /><path d="M5 5.5v13c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8v-13M5 12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8" {...st} /></>,
    bolt: <path d="M13 2.5L5 13.5h6l-1 8 8-11h-6z" {...st} />,
    clock: <><circle cx="12" cy="12" r="9" {...st} /><path d="M12 7v5l3.5 2" {...st} /></>,
    star: <path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z" {...st} />,
    heart: <path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.3 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z" {...st} />,
    gear: <><circle cx="12" cy="12" r="3.2" {...st} /><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1" {...st} /></>,
    file: <><path d="M6 2.5h8l4 4v15H6z" {...st} /><path d="M14 2.5v4h4M9 12h6M9 16h6" {...st} /></>,
    image: <><rect x="3" y="4.5" width="18" height="15" rx="2" {...st} /><circle cx="8.5" cy="9.5" r="1.6" {...st} /><path d="M21 16l-5-5-9 8.5" {...st} /></>,
    chart: <path d="M4 20V4M4 20h16M8 16v-4M12 16V8M16 16v-6" {...st} />,
    key: <><circle cx="8" cy="15" r="4" {...st} /><path d="M11 12l9-9M16.5 6.5l2.5 2.5M14 9l2 2" {...st} /></>,
    eye: <><path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z" {...st} /><circle cx="12" cy="12" r="3" {...st} /></>,
    trash: <path d="M4.5 7h15M9.5 7V4.5h5V7M6.5 7l1 13h9l1-13" {...st} />,
    money: <><rect x="2.5" y="6" width="19" height="12" rx="2" {...st} /><circle cx="12" cy="12" r="2.8" {...st} /></>,
    cursor: <path d="M5 3l14 7.5-6.2 1.6L10.5 19z" fill={c} stroke="#0b1020" strokeWidth={1.4} strokeLinejoin="round" />,
  };
  return <svg width={s} height={s} viewBox="0 0 24 24">{d[n]}</svg>;
};
/** icon in a rounded tile */
export const IconTile: React.FC<{n: IconName; color?: string; size?: number}> = ({n, color = C.cyan, size = 96}) => (
  <div style={{width: size, height: size, borderRadius: size * 0.27, background: hexA(color, 0.14), display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0}}><Icon n={n} s={size * 0.6} c={color} /></div>
);

/* ---------- feedback marks ---------- */
/** round tick (or cross with bad) that pops and draws itself at frame `at` */
export const Check: React.FC<{at: number; size?: number; color?: string; bad?: boolean}> = ({at: a, size = 44, color = C.green, bad}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  const p = sp(f, a, 9, 240);
  const col = bad ? C.red : color;
  return (
    <div style={{width: size, height: size, borderRadius: 99, background: col, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${p})`, flexShrink: 0, boxShadow: `0 6px 20px ${hexA(col, 0.5)}`}}>
      <svg width={size * 0.6} height={size * 0.6} viewBox="0 0 24 24">
        <path d={bad ? "M6 6l12 12M18 6L6 18" : "M4 12.5l5 5L20 6.5"} stroke="#fff" strokeWidth="3.6" fill="none" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={`${ease(f, a, a + 10)} 1`} />
      </svg>
    </div>
  );
};
/** tick/cross stamp pinned to the top-right corner of a bubble or card (parent needs position: relative) */
export const Stamp: React.FC<{ok: boolean; at: number}> = ({ok, at: a}) => (
  <div style={{position: "absolute", right: -26, top: -30}}><Check at={a} size={76} bad={!ok} /></div>
);
/** a word stamp that slams in, tilted ("CHECKED", "WRONG") */
export const WordStamp: React.FC<{text: string; at: number; color?: string}> = ({text, at: a, color = C.green}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  const p = sp(f, a, 8, 260);
  return <span style={{display: "inline-block", fontFamily: SANS, fontWeight: 900, fontSize: 70, letterSpacing: 6, color, border: `8px solid ${color}`, borderRadius: 20, padding: "8px 34px",
    transform: `scale(${1.8 - 0.8 * p}) rotate(-6deg)`, opacity: Math.min(1, p * 2)}}>{text}</span>;
};
export const Spinner: React.FC<{size?: number; color?: string}> = ({size = 40, color = C.cyan}) => {
  const f = useCurrentFrame();
  return <div style={{width: size, height: size, borderRadius: 99, border: `5px solid ${hexA(color, 0.2)}`, borderTopColor: color, transform: `rotate(${f * 18}deg)`, flexShrink: 0}} />;
};
/** "typing…" dots */
export const Dots: React.FC = () => {
  const f = useCurrentFrame();
  return <div style={{display: "flex", gap: 10, padding: "8px 4px"}}>{[0, 1, 2].map((i) => <div key={i} style={{width: 16, height: 16, borderRadius: 99, background: C.dim, opacity: 0.35 + 0.65 * Math.max(0, Math.sin(f / 4 - i * 0.9))}} />)}</div>;
};
/** status pill */
export const Chip: React.FC<{text: string; color?: string; at?: number; filled?: boolean}> = ({text, color = C.red, at: a = 0, filled}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  return <div style={{display: "inline-block", fontFamily: SANS, fontWeight: 800, fontSize: 30, letterSpacing: 3, color: filled ? C.ink : color, background: filled ? color : "transparent", border: `3px solid ${color}`,
    padding: "8px 20px", borderRadius: 999, ...rise(sp(f, a, 9), 10)}}>{text}</div>;
};

/* ---------- text ---------- */
export type Seg = {t: string; hl?: string; at?: number; mono?: boolean; under?: string};
/** rich text that types out from `from`; a segment with hl gets a highlight box, lit at its `at` frame */
export const Rich: React.FC<{segs: Seg[]; from: number; cps?: number; size?: number; color?: string}> = ({segs, from, cps = 90, size = 36, color = C.fg}) => {
  const f = useCurrentFrame();
  let left = Math.max(0, Math.floor(((f - from) / FPS) * cps));
  const total = segs.reduce((a, s) => a + s.t.length, 0);
  const done = left >= total;
  return (
    <span style={{fontFamily: SANS, fontWeight: 600, fontSize: size, lineHeight: 1.36, color, whiteSpace: "pre-wrap"}}>
      {segs.map((s, i) => {
        const shown = s.t.slice(0, Math.max(0, left));
        left -= s.t.length;
        if (!shown) return null;
        const lit = s.hl ? (s.at === undefined ? 1 : ease(f, s.at, s.at + 6)) : 0;
        const ul = s.under ? (s.at === undefined ? 1 : ease(f, s.at, s.at + 8)) : 0;
        return <span key={i} style={{fontFamily: s.mono ? MONO : undefined, background: s.hl ? hexA(s.hl, 0.28 * lit) : undefined, boxShadow: s.hl && lit > 0 ? `0 0 0 3px ${hexA(s.hl, 0.55 * lit)}` : undefined,
          borderRadius: 8, padding: s.hl ? "0 3px" : undefined, textDecoration: ul > 0.05 ? `underline wavy ${hexA(s.under!, ul)}` : undefined, textUnderlineOffset: 8, textDecorationThickness: 3}}>{shown}</span>;
      })}
      {!done && f >= from ? <span style={{display: "inline-block", width: 3, height: size, background: color, marginLeft: 2, verticalAlign: "-0.15em"}} /> : null}
    </span>
  );
};
/** a highlight span that lights at frame a (for quotes): <Hl a={at(K,"give")} c={C.amber}>give in</Hl> */
export const Hl: React.FC<{a: number; c?: string; children: React.ReactNode}> = ({a, c = C.amber, children}) => {
  const f = useCurrentFrame();
  const k = ease(f, a, a + 8);
  return <span style={{background: hexA(c, 0.35 * k), boxShadow: `0 0 0 3px ${hexA(c, 0.5 * k)}`, borderRadius: 8, padding: "0 4px"}}>{children}</span>;
};

/* ---------- titles ---------- */
/** kicker pill + big title above the stage. Title: 20 characters max at 92 px or it runs off the edges */
export const Heading: React.FC<{kicker: string; title: string; color?: string; top?: number}> = ({kicker, title, color = C.cyan, top = 250}) => {
  const f = useCurrentFrame();
  const p = sp(f, 0, 13, 190), q = sp(f, 4, 12, 190);
  return (
    <div style={{position: "absolute", top, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", gap: 12}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 30, letterSpacing: 6, color: C.ink, background: color, padding: "8px 22px", borderRadius: 999, opacity: Math.min(1, p * 2), transform: `scale(${0.6 + 0.4 * p})`}}>{kicker}</div>
      <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 92, lineHeight: 1, letterSpacing: -2, color: C.fg, opacity: Math.min(1, q * 2), transform: `translateY(${(1 - q) * 40}px)`, textShadow: `0 0 40px ${hexA(color, 0.35)}`}}>{title}</div>
    </div>
  );
};
/** serif italic title for the light section or a soft scene ("A real test", "The catch") */
export const SoftTitle: React.FC<{text: string; light?: boolean; top?: number; color?: string}> = ({text, light, top = 225, color}) => {
  const f = useCurrentFrame();
  return <div style={{position: "absolute", top, left: 0, right: 0, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontSize: 106, color: color ?? (light ? INK : C.fg), ...rise(sp(f, 4), 40)}}>{text}</div>;
};
/** THE INTRO: a question that slams in word-group by word-group, in sync with the voice.
    parts: [text, frame, style] with style "plain" | "key" (blue serif box, the topic) | "accent" (amber) */
export const QuestionTitle: React.FC<{parts: [string, number, "plain" | "key" | "accent"][]; top?: number; size?: number}> = ({parts, top = 150, size = 92}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: "absolute", top, left: 40, right: 40, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: size, lineHeight: 1.1, letterSpacing: -3, color: C.fg}}>
      {parts.map(([t, a, k], i) => {
        if (t === "\n") return <br key={i} />;
        const p = sp(f, a - 2, k === "key" ? 10 : 11, 230);
        const st: React.CSSProperties = k === "key"
          ? {fontFamily: SERIF, fontStyle: "italic", fontWeight: 400, background: C.blue, padding: "0 20px 6px", borderRadius: 16, letterSpacing: 0, boxShadow: "0 14px 40px rgba(30,70,200,.5)", margin: "0 6px"}
          : k === "accent" ? {color: C.amber} : {};
        return <span key={i} style={{...slam(p), ...st, marginRight: k === "key" ? 6 : 14}}>{t}</span>;
      })}
    </div>
  );
};
/** a giant answer word that slams in and fades ("YES", "NO", "WRONG") */
export const BigWord: React.FC<{text: string; at: number; color?: string; top?: number; hold?: number}> = ({text, at: a, color = C.green, top = 820, hold = 18}) => {
  const f = useCurrentFrame();
  if (f < a - 2 || f > a + hold + 8) return null;
  const p = sp(f, a - 2, 8, 260);
  return <div style={{position: "absolute", left: 0, right: 0, top, textAlign: "center", opacity: 1 - ease(f, a + hold, a + hold + 8)}}>
    <span style={{display: "inline-block", fontFamily: SANS, fontWeight: 900, fontSize: 220, color, transform: `scale(${2 - p}) rotate(${(1 - p) * -10}deg)`, opacity: Math.min(1, p * 2), textShadow: `0 0 80px ${hexA(color, 0.6)}`}}>{text}</span>
  </div>;
};

/* ---------- chat ---------- */
/** chat bubble that pops in at `at`. who "you" = blue right, "ai" = dark left with the AI avatar */
export const Bubble: React.FC<{who: "you" | "ai"; at: number; children: React.ReactNode; stamp?: {ok: boolean; at: number}; width?: number}> = ({who, at: a, children, stamp, width = 820}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  const p = sp(f, a, 14, 200);
  const me = who === "you";
  return (
    <div style={{display: "flex", justifyContent: me ? "flex-end" : "flex-start", gap: 16, marginTop: 22, opacity: Math.min(1, p * 1.6), transform: `translateY(${(1 - p) * 40}px) scale(${0.92 + 0.08 * p})`, transformOrigin: me ? "right bottom" : "left bottom"}}>
      {!me ? <div style={{width: 58, height: 58, flexShrink: 0, borderRadius: 99, background: "linear-gradient(135deg,#7b61ff,#35e0f0)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 800, fontSize: 22, color: "#fff"}}>AI</div> : null}
      <div style={{position: "relative", maxWidth: width, background: me ? "#2a5bff" : C.panel2, borderRadius: me ? "28px 28px 8px 28px" : "28px 28px 28px 8px", padding: "20px 26px", border: me ? "none" : `2px solid ${C.line}`}}>
        {children}
        {stamp ? <Stamp ok={stamp.ok} at={stamp.at} /> : null}
      </div>
    </div>
  );
};
/** dark app window (the stage). `scroll` px moves the content up; only scroll when content really overflows */
export const Window: React.FC<{children: React.ReactNode; title?: string; scroll?: number; style?: React.CSSProperties}> = ({children, title = "AI chat", scroll = 0, style}) => (
  <div style={{position: "absolute", left: WIN.x, top: WIN.y, width: WIN.w, height: WIN.h, borderRadius: 36, background: C.panel, overflow: "hidden",
    boxShadow: "0 50px 120px rgba(0,0,0,.6), 0 0 0 2px rgba(255,255,255,.07), 0 0 90px rgba(61,123,255,.18)", ...style}}>
    <div style={{height: 76, display: "flex", alignItems: "center", gap: 14, padding: "0 30px", borderBottom: `2px solid ${C.line}`, background: "#0f1626"}}>
      <div style={{width: 14, height: 14, borderRadius: 99, background: C.green, boxShadow: `0 0 12px ${C.green}`}} />
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 28, color: C.fg}}>{title}</div>
    </div>
    <div style={{position: "absolute", top: 76, left: 0, right: 0, bottom: 0, overflow: "hidden"}}>
      <div style={{padding: "16px 34px 30px", transform: `translateY(${-scroll}px)`}}>{children}</div>
    </div>
  </div>
);
/** white browser window with traffic lights and an address pill (not a real site's name or logo) */
export const Browser: React.FC<{top: number; height: number; url?: string; at?: number; children: React.ReactNode}> = ({top, height, url = "my-app", at: a = 0, children}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  return (
    <div style={{position: "absolute", left: 70, right: 70, top, height, borderRadius: 28, background: "#fff", overflow: "hidden", boxShadow: "0 40px 100px rgba(0,0,0,.55)", ...rise(sp(f, a, 13, 170), 80)}}>
      <div style={{height: 56, background: "#eceef3", display: "flex", alignItems: "center", gap: 10, padding: "0 20px"}}>
        {["#ff5f57", "#febc2e", "#28c840"].map((c) => <div key={c} style={{width: 16, height: 16, borderRadius: 99, background: c}} />)}
        <div style={{marginLeft: 16, flex: 1, height: 34, borderRadius: 999, background: "#fff", fontFamily: SANS, fontSize: 22, color: GREY, display: "flex", alignItems: "center", padding: "0 18px"}}>{url}</div>
      </div>
      {children}
    </div>
  );
};
/** terminal / code panel; lines stream in one per `perLine` frames. Each line: [purple, amber, cyan] parts */
export const CodeStream: React.FC<{from: number; lines: string[][]; perLine?: number; size?: number; numbers?: boolean}> = ({from, lines, perLine = 4, size = 30, numbers = true}) => {
  const f = useCurrentFrame();
  const n = Math.max(0, Math.floor((f - from) / perLine));
  return (
    <div style={{fontFamily: MONO, fontSize: size, lineHeight: 1.45, whiteSpace: "pre"}}>
      {lines.slice(0, n).map(([a, b = "", c = ""], i) => (
        <div key={i} style={{opacity: ease(f, from + i * perLine, from + i * perLine + 3)}}>
          {numbers ? <span style={{color: C.dim, width: 50, display: "inline-block"}}>{i + 1}</span> : null}
          <span style={{color: C.violet}}>{a}</span><span style={{color: C.amber}}>{b}</span><span style={{color: C.cyan}}>{c}</span>
        </div>
      ))}
    </div>
  );
};
export const Terminal: React.FC<{top: number; height: number; title?: string; at?: number; children: React.ReactNode}> = ({top, height, title = "CODE", at: a = 0, children}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: "absolute", left: 70, right: 70, top, height, borderRadius: 28, background: "#0d1322", border: `2px solid ${C.line}`, padding: "22px 26px", overflow: "hidden", ...rise(sp(f, a), 40)}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 24, letterSpacing: 4, color: C.dim, marginBottom: 10}}>{title}</div>
      {children}
    </div>
  );
};
/** search row + result (agent traces). fail = frame the result turns red */
export const ToolStep: React.FC<{a: number; query: string; children: React.ReactNode; fail?: number; icon?: IconName}> = ({a, query, children, fail, icon = "search"}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  const failed = fail !== undefined && f >= fail;
  const p = sp(f, a);
  return (
    <div style={{marginBottom: 22, opacity: Math.min(1, p * 1.8), transform: `translate(${fail !== undefined ? shake(f, fail, 12) : 0}px, ${(1 - p) * 30}px)`}}>
      <div style={{display: "flex", alignItems: "center", gap: 14, background: hexA(C.cyan, 0.12), border: `2px solid ${hexA(C.cyan, 0.5)}`, borderRadius: 18, padding: "12px 18px"}}>
        <Icon n={icon} s={40} c={C.cyan} />
        <div style={{fontFamily: MONO, fontSize: 38, color: C.fg}}>{query.slice(0, Math.max(0, Math.floor((f - a) * 1.5)))}</div>
      </div>
      <div style={{marginTop: 10, marginLeft: 18, paddingLeft: 22, borderLeft: `4px solid ${failed ? C.red : hexA(C.fg, 0.2)}`}}>{children}</div>
    </div>
  );
};

/* ---------- pointer ---------- */
/** mouse pointer gliding between [frame, x, y] keyframes (absolute frame coords), with click ripples */
export const Cursor: React.FC<{keys: [number, number, number][]; clicks?: number[]}> = ({keys, clicks = []}) => {
  const f = useCurrentFrame();
  if (f < keys[0][0]) return null;
  const x = interpolate(f, keys.map((k) => k[0]), keys.map((k) => k[1]), {...clamp, easing: OUT});
  const y = interpolate(f, keys.map((k) => k[0]), keys.map((k) => k[2]), {...clamp, easing: OUT});
  const press = clicks.some((c) => f >= c && f < c + 5);
  return (
    <div style={{position: "absolute", left: x, top: y, zIndex: 9, opacity: ease(f, keys[0][0], keys[0][0] + 6)}}>
      {clicks.map((c) => (f >= c && f < c + 16 ? <div key={c} style={{position: "absolute", left: -40, top: -40, width: 80, height: 80, borderRadius: 99, border: `4px solid ${hexA(C.cyan, 1 - (f - c) / 16)}`, transform: `scale(${0.3 + (f - c) / 16})`}} /> : null))}
      <div style={{transform: `scale(${press ? 0.82 : 1})`, transformOrigin: "0 0", filter: "drop-shadow(0 6px 10px rgba(0,0,0,.5))"}}><Icon n="cursor" s={64} c="#fff" /></div>
    </div>
  );
};

/* ---------- cards ---------- */
/** dark card with soft shadow (absolute; pass position in style) */
export const Card: React.FC<{children: React.ReactNode; style?: React.CSSProperties; at?: number; color?: string}> = ({children, style, at: a = 0, color}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  return <div style={{position: "absolute", left: 60, right: 60, borderRadius: 32, background: color ? hexA(color, 0.12) : C.panel, border: color ? `3px solid ${hexA(color, 0.7)}` : `2px solid ${C.line}`, padding: "30px 34px",
    boxShadow: "0 30px 80px rgba(0,0,0,.5)", ...rise(sp(f, a), 40), ...style}}>{children}</div>;
};
/** white card for the light section */
export const Paper: React.FC<{children: React.ReactNode; style?: React.CSSProperties; at?: number}> = ({children, style, at: a = 0}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  return <div style={{position: "absolute", left: 70, right: 70, background: "#fff", borderRadius: 28, boxShadow: "0 24px 60px rgba(40,30,10,.16), 0 0 0 2px rgba(0,0,0,.05)", padding: "30px 36px", ...rise(sp(f, a), 50), ...style}}>{children}</div>;
};
/** small spaced caps label inside cards */
export const Kick: React.FC<{t: string; c?: string}> = ({t, c = GREY}) => <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 26, letterSpacing: 4, color: c}}>{t}</div>;
/** row: icon tile + label + tick that lands at `done` */
export const StepRow: React.FC<{icon: IconName; label: string; at: number; done?: number; color?: string; size?: number}> = ({icon, label, at: a, done, color = C.cyan, size = 40}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  return (
    <div style={{display: "flex", alignItems: "center", gap: 18, margin: "14px 0", ...rise(sp(f, a), 24)}}>
      <IconTile n={icon} color={color} size={64} />
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: size, color: C.fg, flex: 1}}>{label}</div>
      {done === undefined ? null : f < done ? <Spinner /> : <Check at={done} />}
    </div>
  );
};
/** big square tile with an icon that wiggles in, label and a tick (analogy steps: fridge / cart / pan) */
export const Tile: React.FC<{icon: IconName; label: string; a: number; color: string; children?: React.ReactNode; height?: number}> = ({icon, label, a, color, children, height = 300}) => {
  const f = useCurrentFrame();
  const p = sp(f, a, 11, 200), lit = ease(f, a, a + 8);
  return (
    <div style={{flex: 1, height, borderRadius: 28, background: hexA(color, 0.05 + 0.12 * lit), border: `3px solid ${hexA(color, 0.15 + 0.7 * lit)}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 14, position: "relative", ...rise(p, 50)}}>
      <div style={{transform: `rotate(${Math.sin((f - a) / 3) * 10 * (1 - ease(f, a, a + 20))}deg) scale(${1 + 0.18 * (1 - ease(f, a, a + 14))})`}}><Icon n={icon} s={110} c={color} /></div>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 36, color: C.fg, textAlign: "center"}}>{label}</div>
      {children}
      <div style={{position: "absolute", top: -18, right: -14}}><Check at={a + 12} size={56} /></div>
    </div>
  );
};
/** confirm dialog ("Agent wants to: …" Deny / Allow) */
export const Dialog: React.FC<{at: number; title: string; body: React.ReactNode; icon?: IconName; color?: string; top?: number; note?: string}> = ({at: a, title, body, icon = "shield", color = C.amber, top = 560, note}) => {
  const f = useCurrentFrame();
  const p = sp(f, a, 11, 200);
  return (
    <div style={{position: "absolute", left: 100, right: 100, top, borderRadius: 36, background: C.panel, padding: "44px 46px", boxShadow: "0 40px 120px rgba(0,0,0,.6), 0 0 0 2px rgba(255,255,255,.08)", opacity: Math.min(1, p * 1.8), transform: `scale(${0.7 + 0.3 * p})`}}>
      <div style={{display: "flex", alignItems: "center", gap: 20}}><IconTile n={icon} color={color} /><div style={{fontFamily: SANS, fontWeight: 900, fontSize: 48, color: C.fg}}>{title}</div></div>
      <div style={{marginTop: 30, fontFamily: SANS, fontWeight: 700, fontSize: 52, color: C.fg, lineHeight: 1.25}}>{body}</div>
      <div style={{display: "flex", gap: 22, marginTop: 44}}>
        <div style={{flex: 1, textAlign: "center", padding: "24px 0", borderRadius: 20, border: `3px solid ${C.line}`, fontFamily: SANS, fontWeight: 800, fontSize: 42, color: C.fg}}>Deny</div>
        <div style={{flex: 1, textAlign: "center", padding: "24px 0", borderRadius: 20, background: C.blue, fontFamily: SANS, fontWeight: 800, fontSize: 42, color: "#fff"}}>Allow</div>
      </div>
      {note ? <div style={{marginTop: 26, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontSize: 42, color: C.dim}}>{note}</div> : null}
    </div>
  );
};
/** toast banner (alarm or success) */
export const Toast: React.FC<{at: number; text: React.ReactNode; icon?: IconName; color?: string; top?: number; pulse?: boolean}> = ({at: a, text, icon = "alert", color = C.red, top = 900, pulse}) => {
  const f = useCurrentFrame();
  if (f < a) return null;
  const fl = pulse ? 0.5 + 0.5 * Math.sin((f - a) / 2.5) : 0;
  const dark = color === C.green || color === C.amber || color === C.cyan;
  return (
    <div style={{position: "absolute", left: 110, right: 110, top, borderRadius: 28, background: color, padding: "28px 30px", display: "flex", alignItems: "center", gap: 22, boxShadow: `0 20px ${50 + 40 * fl}px ${hexA(color, 0.55)}`, ...rise(sp(f, a, 9, 240), 40)}}>
      <Icon n={icon} s={80} c={dark ? INK : "#fff"} />
      <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 44, color: dark ? INK : "#fff", lineHeight: 1.15}}>{text}</div>
    </div>
  );
};

/* ---------- numbers & diagrams ---------- */
/** number that counts from 0 to `to` between frames a and b */
export const count = (f: number, a: number, b: number, to: number) => Math.round(interpolate(f, [a, b], [0, to], {...clamp, easing: OUT}));
/** donut that fills to pct% between frames a and a+26, with the number in the middle */
export const Donut: React.FC<{a: number; pct: number; color?: string; light?: boolean; size?: number}> = ({a, pct, color = C.red, light, size = 380}) => {
  const f = useCurrentFrame();
  const v = interpolate(f, [a - 2, a + 26], [0, pct], {...clamp, easing: OUT});
  const R = size * 0.395, L = 2 * Math.PI * R, c = size / 2;
  return (
    <svg width={size} height={size}>
      <circle cx={c} cy={c} r={R} fill="none" stroke={light ? "#e4e1d8" : hexA(C.fg, 0.12)} strokeWidth={size * 0.115} />
      <circle cx={c} cy={c} r={R} fill="none" stroke={color} strokeWidth={size * 0.115} strokeDasharray={`${(v / 100) * L} ${L}`} transform={`rotate(-90 ${c} ${c})`} />
      <text x={c} y={c + size * 0.066} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={size * 0.25} fill={light ? INK : C.fg}>{Math.round(v)}%</text>
    </svg>
  );
};
/** horizontal bar that grows to value/max (comparisons). Label left, value right */
export const Bar: React.FC<{a: number; label: string; value: number; max: number; color?: string; unit?: string; light?: boolean}> = ({a, label, value, max, color = C.blue, unit = "", light}) => {
  const f = useCurrentFrame();
  const k = ease(f, a, a + 20);
  return (
    <div style={{margin: "18px 0", opacity: f >= a ? 1 : 0}}>
      <div style={{display: "flex", justifyContent: "space-between", fontFamily: SANS, fontWeight: 800, fontSize: 36, color: light ? INK : C.fg}}><span>{label}</span><span>{Math.round(value * k)}{unit}</span></div>
      <div style={{marginTop: 10, height: 34, borderRadius: 99, background: light ? "#e4e1d8" : hexA(C.fg, 0.1)}}><div style={{width: `${(value / max) * 100 * k}%`, height: "100%", borderRadius: 99, background: color}} /></div>
    </div>
  );
};
/** labelled loop ring (THINK -> ACT -> LOOK). marks = frames each node lights; laps = extra fast laps from lapFrom to lapTo */
export const LoopRing: React.FC<{nodes: [string, string, string][]; marks: number[]; lapFrom?: number; lapTo?: number; laps?: number; cx?: number; cy?: number; R?: number; center?: React.ReactNode}> =
  ({nodes, marks, lapFrom, lapTo, laps: nLaps = 1, cx = 540, cy = 950, R = 290, center}) => {
  const f = useCurrentFrame();
  const n = nodes.length;
  const base = interpolate(f, marks, marks.map((_, i) => i / n), {...clamp, easing: OUT});
  const laps = lapFrom !== undefined && lapTo !== undefined ? interpolate(f, [lapFrom, lapTo], [0, nLaps + 1 / n], {...clamp, easing: (x) => x * x * (3 - 2 * x)}) : 0;
  const pos = base + laps;
  const ang = (-90 + pos * 360) * (Math.PI / 180);
  return (
    <>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <circle cx={cx} cy={cy} r={R} fill="none" stroke={hexA(C.fg, 0.12)} strokeWidth={14} />
        <circle cx={cx} cy={cy} r={R} fill="none" stroke={C.cyan} strokeWidth={14} strokeLinecap="round" pathLength={1} strokeDasharray={`${Math.min(1, pos)} 1`} transform={`rotate(-90 ${cx} ${cy})`} opacity={0.8} />
        {f >= marks[0] ? <circle cx={cx + R * Math.cos(ang)} cy={cy + R * Math.sin(ang)} r={24} fill="#fff" style={{filter: "drop-shadow(0 0 18px #35e0f0)"}} /> : null}
      </svg>
      {nodes.map(([name, sub, col], i) => {
        const a = (-90 + (i * 360) / n) * (Math.PI / 180);
        const on = f >= marks[i] - 2;
        const p = sp(f, marks[i] - 2, 9, 220);
        const dist = Math.abs((((pos - i / n) % 1) + 1.5) % 1 - 0.5);
        const flash = laps > 0.02 ? Math.max(0, 1 - dist * 10) : 0;
        return (
          <div key={name} style={{position: "absolute", left: cx + R * Math.cos(a) - 160, top: cy + R * Math.sin(a) - 60, width: 320, display: "flex", flexDirection: "column", alignItems: "center"}}>
            <div style={{padding: "20px 38px", borderRadius: 26, background: on ? col : C.panel2, border: `3px solid ${on ? col : C.line}`, fontFamily: SANS, fontWeight: 900, fontSize: 52, color: on ? C.ink : C.dim,
              transform: `scale(${on ? 0.9 + 0.1 * p + 0.12 * flash : 0.9})`, boxShadow: on ? `0 0 ${40 + 60 * flash}px ${hexA(col, 0.6)}` : "none"}}>{name}</div>
            <div style={{marginTop: 10, fontFamily: SERIF, fontStyle: "italic", fontSize: 44, color: C.fg, opacity: on ? 1 : 0, whiteSpace: "nowrap"}}>{sub}</div>
          </div>
        );
      })}
      {center ? <div style={{position: "absolute", left: cx - 160, top: cy - 90, width: 320, height: 180, display: "flex", alignItems: "center", justifyContent: "center"}}>{center}</div> : null}
    </>
  );
};
/** hub and spokes: a centre node with satellites that pop in at their frames, joined by dashed lines with travelling dots */
export const HubSpokes: React.FC<{hub: React.ReactNode; spokes: [IconName, string, number, number][]; cx?: number; cy?: number; R?: number; color?: string}> = ({hub, spokes, cx = 540, cy = 930, R = 330, color = C.cyan}) => {
  const f = useCurrentFrame();
  const r0 = 200, r1 = R - 80;
  return (
    <>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        {spokes.map(([, label, a, deg]) => {
          if (f < a) return null;
          const r = (deg * Math.PI) / 180, d = ease(f, a, a + 10), k = ((((f - a) % 24) + 24) % 24) / 24;
          const P = (rr: number) => [cx + rr * Math.cos(r), cy + rr * Math.sin(r)];
          const [x1, y1] = P(r0), [x2, y2] = P(r0 + (r1 - r0) * d), [px, py] = P(r0 + (r1 - r0) * k);
          return <g key={label}><line x1={x1} y1={y1} x2={x2} y2={y2} stroke={hexA(C.fg, 0.3)} strokeWidth={4} strokeDasharray="10 10" />{d > 0.95 ? <circle cx={px} cy={py} r={8} fill={color} /> : null}</g>;
        })}
      </svg>
      <div style={{position: "absolute", left: cx - 115, top: cy - 115, width: 230, height: 230, display: "flex", alignItems: "center", justifyContent: "center"}}>{hub}</div>
      {spokes.map(([ic, label, a, deg]) => {
        if (f < a) return null;
        const r = (deg * Math.PI) / 180;
        return (
          <div key={label} style={{position: "absolute", left: cx + (R + 40) * Math.cos(r) - 110, top: cy + (R + 40) * Math.sin(r) - 85, width: 220, display: "flex", flexDirection: "column", alignItems: "center", gap: 8, transform: `scale(${sp(f, a, 10, 220)})`}}>
            <div style={{width: 120, height: 120, borderRadius: 30, background: C.panel2, border: `3px solid ${hexA(color, 0.6)}`, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 16px 40px rgba(0,0,0,.5)"}}><Icon n={ic} s={66} c={color} /></div>
            <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 32, color: C.fg, whiteSpace: "nowrap"}}>{label}</div>
          </div>
        );
      })}
    </>
  );
};
/** gradient AI orb (hub of HubSpokes, avatars) */
export const Orb: React.FC<{text?: string; size?: number; at?: number}> = ({text = "AI", size = 230, at: a = 0}) => {
  const f = useCurrentFrame();
  return <div style={{width: size, height: size, borderRadius: 999, background: "linear-gradient(135deg,#7b61ff,#35e0f0)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 900,
    fontSize: size * 0.42, color: "#fff", boxShadow: "0 0 80px rgba(53,224,240,.45)", transform: `scale(${sp(f, a, 10, 180)})`}}>{text}</div>;
};

/* ---------- sources ---------- */
/** the small italic source line under the stage: say where a real example or number came from */
export const SourceLine: React.FC<{text: string; light?: boolean; top?: number; at?: number}> = ({text, light, top = 1394, at: a = 10}) => {
  const f = useCurrentFrame();
  return <div style={{position: "absolute", top, left: 0, right: 0, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontSize: 32, color: light ? GREY : C.dim, opacity: ease(f, a, a + 10)}}>{text}</div>;
};
/** quote card for a real person's real words: avatar initials, name, role + date, the quote with <Hl> highlights */
export const QuoteCard: React.FC<{initials: string; name: string; meta: string; at?: number; top?: number; children: React.ReactNode}> = ({initials, name, meta, at: a = 4, top = 480, children}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: "absolute", left: 60, right: 60, top, borderRadius: 36, background: C.panel, padding: "40px 44px", boxShadow: "0 40px 100px rgba(0,0,0,.55), 0 0 0 2px rgba(255,255,255,.07)", ...rise(sp(f, a, 13, 170), 60)}}>
      <div style={{display: "flex", alignItems: "center", gap: 22}}>
        <div style={{width: 96, height: 96, borderRadius: 99, background: "linear-gradient(135deg,#9b7bff,#3d7bff)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 900, fontSize: 40, color: "#fff"}}>{initials}</div>
        <div><div style={{fontFamily: SANS, fontWeight: 900, fontSize: 46, color: C.fg}}>{name}</div><div style={{fontFamily: SANS, fontWeight: 600, fontSize: 30, color: C.dim}}>{meta}</div></div>
      </div>
      <div style={{marginTop: 30, fontFamily: SANS, fontWeight: 600, fontSize: 48, lineHeight: 1.38, color: C.fg, opacity: ease(f, a + 4, a + 14)}}>{children}</div>
    </div>
  );
};
/** paper/document card for a research paper or report (light section) */
export const PaperRef: React.FC<{title: string; meta: string; at: number; top?: number; icon?: IconName}> = ({title, meta, at: a, top = 420, icon = "book"}) => (
  <Paper at={a} style={{top}}>
    <div style={{display: "flex", gap: 22, alignItems: "center"}}>
      <Icon n={icon} s={76} c={INK} />
      <div><div style={{fontFamily: SANS, fontWeight: 900, fontSize: 40, color: INK, lineHeight: 1.15}}>{title}</div><div style={{fontFamily: SANS, fontWeight: 600, fontSize: 28, color: GREY, marginTop: 8}}>{meta}</div></div>
    </div>
  </Paper>
);

/* ---------- the ending ---------- */
/** poll card: QUESTION FOR YOU label, the question, option rows that pop in at their frames */
export const Poll: React.FC<{at: number; question: string; sub?: string; subAt?: number; options: [string, string, number][]}> = ({at: a, question, sub, subAt = a, options}) => {
  const f = useCurrentFrame();
  return (
    <>
      <div style={{position: "absolute", top: 240, left: 0, right: 0, textAlign: "center", fontFamily: SANS, fontWeight: 800, fontSize: 34, letterSpacing: 8, color: C.cyan, ...rise(sp(f, 4), 30)}}>QUESTION FOR YOU</div>
      {f >= a - 6 ? (
        <div style={{position: "absolute", left: 60, right: 60, top: 330, borderRadius: 36, background: C.panel, padding: "40px 40px 24px", boxShadow: "0 40px 100px rgba(0,0,0,.55), 0 0 0 2px rgba(255,255,255,.07)", ...rise(sp(f, a - 6), 50)}}>
          <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 64, color: C.fg, lineHeight: 1.08, marginBottom: sub ? 14 : 28}}>{question}</div>
          {sub ? <div style={{fontFamily: SERIF, fontStyle: "italic", fontSize: 56, color: C.amber, marginBottom: 26, opacity: ease(f, subAt - 4, subAt + 6)}}>{sub}</div> : null}
          {options.map(([l, t, oa]) => f >= oa - 4 ? (
            <div key={l} style={{display: "flex", alignItems: "center", gap: 24, background: C.panel2, borderRadius: 24, padding: "24px 26px", marginBottom: 18, border: `2px solid ${C.line}`, ...rise(sp(f, oa - 4), 30)}}>
              <div style={{width: 80, height: 80, borderRadius: 99, background: C.blue, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 900, fontSize: 44, color: "#fff", flexShrink: 0}}>{l}</div>
              <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 44, color: C.fg, lineHeight: 1.2}}>{t}</div>
            </div>) : null)}
        </div>
      ) : null}
    </>
  );
};
/** comment box that types a placeholder (never the real answer) with a blinking caret */
export const CommentBox: React.FC<{at: number; text?: string; top?: number}> = ({at: a, text = "my answer: ", top = 1170}) => {
  const f = useCurrentFrame();
  if (f < a - 4) return null;
  const t = text.slice(0, Math.max(0, Math.floor((f - a - 4) / 3)));
  return (
    <div style={{position: "absolute", left: 60, right: 60, top, borderRadius: 30, background: C.panel, padding: "26px 30px", boxShadow: "0 30px 80px rgba(0,0,0,.5)", ...rise(sp(f, a - 4), 40)}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 32, color: C.fg, marginBottom: 18}}>Comments</div>
      <div style={{display: "flex", alignItems: "center", gap: 18}}>
        <div style={{width: 64, height: 64, borderRadius: 99, background: "linear-gradient(135deg,#ffc857,#ff5c8a)"}} />
        <div style={{flex: 1, borderRadius: 999, background: C.panel2, border: `2px solid ${C.line}`, padding: "18px 28px", fontFamily: SANS, fontWeight: 600, fontSize: 40, color: C.fg}}>
          {t}<span style={{display: "inline-block", width: 3, height: 40, background: C.fg, marginLeft: 3, verticalAlign: "-0.15em", opacity: Math.floor(f / 8) % 2 ? 1 : 0}} />
        </div>
      </div>
    </div>
  );
};

/* ---------- transitions ---------- */
/** scene change: slide + motion blur in (Reel.tsx wraps every scene after the first) */
export const InCut: React.FC<{children: React.ReactNode; dir?: 1 | -1}> = ({children, dir = 1}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, 8], [1, 0], {...clamp, easing: OUT});
  return <AbsoluteFill style={{transform: `translateX(${dir * p * 220}px)`, filter: p > 0.02 ? `blur(${p * 18}px)` : undefined, opacity: 1 - p * 0.4}}>{children}</AbsoluteFill>;
};
