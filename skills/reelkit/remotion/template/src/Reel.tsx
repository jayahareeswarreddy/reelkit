/* The reel: background, light section, scenes with cuts, kinetic captions, cover. Settings live in reel.config.ts. */
import React from "react";
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame} from "remotion";
import {C, COVER, FPS, FontFaces, INK, OUT, PAPER, SANS, SCENES, SERIF, at, clamp, fDur, fStart, nw, sc} from "./lib";
import {InCut, WIN} from "./ui";
import {CoverArt} from "./Cover";
import {HIDE_CAPTIONS, KEY_WORDS, LIGHT, PAIRS, SCENE_LIST} from "./reel.config";

/* ---- light section: paper circle-wipes in from the bottom, out from the top ---- */
const LIGHT_IN = LIGHT ? fStart(LIGHT[0]) : -1e9, LIGHT_OUT = LIGHT ? fStart(LIGHT[1]) : -1e9;
export const lightAt = (f: number) => {
  if (!LIGHT) return 0;
  const a = interpolate(f, [LIGHT_IN - 2, LIGHT_IN + 14], [0, 1], {...clamp, easing: OUT});
  const b = interpolate(f, [LIGHT_OUT - 2, LIGHT_OUT + 14], [0, 1], {...clamp, easing: OUT});
  return a - b;
};
const PaperGround: React.FC = () => {
  const f = useCurrentFrame();
  const k = lightAt(f);
  if (k <= 0) return null;
  // 160%: a smaller circle leaves dark corners at the top (2026-12-11 agents reel)
  return <AbsoluteFill style={{background: PAPER, clipPath: `circle(${k * 160}% at ${f >= LIGHT_OUT - 2 ? "50% 0%" : "50% 100%"})`}}>
    <AbsoluteFill style={{backgroundImage: "radial-gradient(rgba(0,0,0,.06) 1.5px, transparent 1.5px)", backgroundSize: "36px 36px"}} />
  </AbsoluteFill>;
};

/* ---- kinetic captions under the stage: chunks of up to 3 words, broken at punctuation; key words in a blue serif box ---- */
const KEY = new Set(KEY_WORDS);
const PAIR = new Set(PAIRS);
type Wd = {w: string; t: number; key: boolean};
type Chunk = {words: Wd[]; t0: number; t1: number};
const HIDE_FROM = HIDE_CAPTIONS ? sc(HIDE_CAPTIONS[0]).start + at(HIDE_CAPTIONS[0], HIDE_CAPTIONS[1]) / FPS - 0.1 : 1e9;
const CHUNKS: Chunk[] = (() => {
  const out: Chunk[] = [];
  for (const s of SCENES) {
    const toks = s.text.split(/\s+/);
    const punct = (i: number) => toks.length === s.words.length && /[,.?!:]$/.test(toks[i]);
    let cur: Wd[] = [];
    const flush = () => { if (cur.length) out.push({words: cur, t0: cur[0].t, t1: 0}); cur = []; };
    s.words.forEach((w, i) => {
      const nxt = s.words[i + 1];
      cur.push({w: w.w, t: s.start + w.t, key: KEY.has(nw(w.w))});
      const pair = nxt && PAIR.has(nw(w.w) + " " + nw(nxt.w)) && cur.length < 4;
      if (punct(i) || (cur.length >= 3 && !pair)) flush();
    });
    flush();
  }
  out.forEach((c, i) => (c.t1 = out[i + 1] ? Math.min(out[i + 1].t0, c.words[c.words.length - 1].t + 1.0) : c.t0 + 2));
  return out.filter((c) => c.t0 < HIDE_FROM);
})();
const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const c = CHUNKS.find((c) => t >= c.t0 && t < c.t1);
  if (!c) return null;
  const light = lightAt(f) > 0.5;
  const runs: {key: boolean; words: Wd[]}[] = [];
  c.words.forEach((w) => {
    const last = runs[runs.length - 1];
    if (last && last.key && w.key) last.words.push(w);
    else runs.push({key: w.key, words: [w]});
  });
  return (
    <div style={{position: "absolute", top: WIN.y + WIN.h + 70, left: 0, right: 0, display: "flex", justifyContent: "center"}}>
      <div style={{display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "center", gap: "6px 18px", maxWidth: 980}}>
        {runs.map((r, ri) => {
          const p = spring({frame: f - Math.round(r.words[0].t * FPS) + 1, fps: FPS, config: {damping: 12, stiffness: 260, mass: 0.5}});
          const st: React.CSSProperties = {opacity: Math.min(1, p * 2), transform: `translateY(${(1 - p) * 24}px) scale(${0.75 + 0.25 * p})`, display: "inline-block"};
          const text = r.words.map((w) => w.w.replace(/[,.:]$/, "")).join(" ");
          return r.key ? (
            <span key={ri} style={{...st, fontFamily: SERIF, fontStyle: "italic", fontSize: 88, lineHeight: 1.05, color: "#fff", background: C.blue, padding: "0 18px 6px", borderRadius: 14, boxShadow: "0 10px 30px rgba(30,70,200,.45)"}}>{text}</span>
          ) : (
            <span key={ri} style={{...st, fontFamily: SANS, fontWeight: 800, fontSize: 70, lineHeight: 1.1, color: light ? INK : C.fg, letterSpacing: -1}}>{text}</span>
          );
        })}
      </div>
    </div>
  );
};

/* ---- moving glow background ---- */
const Background: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  return (
    <AbsoluteFill style={{background: "linear-gradient(180deg,#0b1224 0%,#0a0f1c 55%,#070b15 100%)"}}>
      <div style={{position: "absolute", left: -260 + Math.sin(t * 0.5) * 60, top: 300, width: 1000, height: 1000, borderRadius: 999, background: "radial-gradient(circle, rgba(61,123,255,.22) 0%, rgba(61,123,255,0) 65%)"}} />
      <div style={{position: "absolute", right: -300 + Math.cos(t * 0.4) * 60, top: 1000, width: 1000, height: 1000, borderRadius: 999, background: "radial-gradient(circle, rgba(123,97,255,.18) 0%, rgba(123,97,255,0) 65%)"}} />
      <AbsoluteFill style={{backgroundImage: "radial-gradient(rgba(255,255,255,.06) 1.5px, transparent 1.5px)", backgroundSize: "36px 36px"}} />
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{background: C.bg}}>
    <FontFaces />
    <Background />
    <PaperGround />
    {SCENE_LIST.map(([k, Comp], i) => (
      <Sequence key={k} from={fStart(k)} durationInFrames={fDur(k)}>
        {i === 0 ? <Comp /> : <InCut dir={i % 2 ? 1 : -1}><Comp /></InCut>}
      </Sequence>
    ))}
    <Captions />
    <Sequence durationInFrames={COVER}><CoverArt /></Sequence>
  </AbsoluteFill>
);
