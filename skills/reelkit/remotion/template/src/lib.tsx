/* timing + palette + fonts. Timing comes from timings.json (written by voice.py, copied here by rv.py). */
import React from "react";
import {Easing, interpolate, staticFile} from "remotion";
import timings from "./timings.json";

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const COVER = 18; // frames the cover is held (0.6 s), must match COVER in cues.py
export const TAIL = 24;  // frames after the last word

/** palette: near-black ground, two surfaces, one accent per scene */
export const C = {
  bg: "#0a0f1c", panel: "#121a2b", panel2: "#1a2336", line: "rgba(255,255,255,.09)",
  blue: "#3d7bff", cyan: "#35e0f0", green: "#3ddc84", red: "#ff5c5c", amber: "#ffc857", violet: "#9b7bff", pink: "#ff5c8a",
  fg: "#ffffff", dim: "#93a0b8", ink: "#0d1220",
};
/** light (paper) section colours */
export const PAPER = "#f4f1ea";
export const INK = "#16181d";
export const GREY = "#6b6f7a";
export const SANS = "Montserrat";
export const SERIF = "InstrumentSerif";
export const MONO = "Consolas, 'Cascadia Mono', monospace";

export const FontFaces: React.FC = () => (
  <style>{`
@font-face{font-family:${SANS};src:url(${staticFile("Montserrat[wght].ttf")}) format("truetype");font-weight:100 900;}
@font-face{font-family:${SERIF};src:url(${staticFile("InstrumentSerif-Italic.ttf")}) format("truetype");font-style:italic;}
`}</style>
);

type Word = {w: string; t: number; d: number};
type Scene = {key: string; start: number; dur: number; text: string; words: Word[]};
const T = timings as Record<string, {audio_dur: number; text: string; words: Word[]}>;
export const SCENES: Scene[] = (() => {
  let off = COVER / FPS;
  return Object.entries(T).map(([key, v]) => {
    const s = {key, start: off, dur: v.audio_dur, text: v.text, words: v.words};
    off += v.audio_dur;
    return s;
  });
})();
export const VOICE_END = SCENES[SCENES.length - 1].start + SCENES[SCENES.length - 1].dur;
export const TOTAL = Math.ceil(VOICE_END * FPS) + TAIL;
export const sc = (key: string) => {
  const s = SCENES.find((s) => s.key === key);
  if (!s) throw new Error(`no scene ${key} in timings.json`);
  return s;
};
export const fStart = (key: string) => Math.round(sc(key).start * FPS);
export const fDur = (key: string) => {
  const i = SCENES.findIndex((s) => s.key === key);
  const end = i + 1 < SCENES.length ? fStart(SCENES[i + 1].key) : TOTAL;
  return end - fStart(key);
};
export const nw = (w: string) => w.toLowerCase().replace(/[^a-z0-9']/g, "");
/** scene-relative FRAME of the nth time a narration word is spoken: at("S2_Cake", "oven") */
export const at = (key: string, word: string, nth = 0) => {
  const hits = sc(key).words.filter((w) => nw(w.w) === word.toLowerCase());
  if (!hits[nth]) throw new Error(`${key}: no word "${word}" #${nth} (words: ${sc(key).words.map((w) => nw(w.w)).join(" ")})`);
  return Math.round(hits[nth].t * FPS);
};

export const OUT = Easing.bezier(0.16, 1, 0.3, 1);
export const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
/** 0..1 eased progress between frames a and b */
export const ease = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], {...clamp, easing: OUT});
