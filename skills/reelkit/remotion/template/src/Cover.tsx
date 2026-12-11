/* Cover: held 0.6 s at the start AND embedded as the thumbnail. Keep everything between y 240 and 1680 (Instagram's 3:4 grid crop).
   Topic name big (blue serif box), a short hook line, and the reel's key visual. No handle, no series name, no links. */
import React from "react";
import {AbsoluteFill} from "remotion";
import {C, FontFaces, SANS, SERIF} from "./lib";
import {Check, hexA} from "./ui";

export const CoverArt: React.FC = () => (
  <AbsoluteFill style={{background: "linear-gradient(180deg,#0b1224 0%,#0a0f1c 60%,#070b15 100%)"}}>
    <FontFaces />
    <div style={{position: "absolute", left: -200, top: 700, width: 1100, height: 1100, borderRadius: 999, background: "radial-gradient(circle, rgba(61,123,255,.22) 0%, rgba(61,123,255,0) 65%)"}} />
    <div style={{position: "absolute", top: 290, left: 0, right: 0, textAlign: "center"}}>
      <div style={{display: "inline-block", fontFamily: SERIF, fontStyle: "italic", fontSize: 170, lineHeight: 1, color: "#fff", background: C.blue, padding: "0 34px 16px", borderRadius: 24, boxShadow: "0 20px 60px rgba(30,70,200,.5)"}}>Topic</div>
      <div style={{marginTop: 34, fontFamily: SANS, fontWeight: 900, fontSize: 76, lineHeight: 1.08, letterSpacing: -2, color: C.fg}}>A short hook<br />question?</div>
    </div>
    <div style={{position: "absolute", top: 930, left: 70, right: 70, borderRadius: 32, background: C.panel, padding: "34px 36px", boxShadow: "0 40px 100px rgba(0,0,0,.6), 0 0 0 2px rgba(255,255,255,.08)"}}>
      <div style={{display: "flex", alignItems: "center", gap: 20, fontFamily: SANS, fontWeight: 800, fontSize: 44, color: C.fg}}>The key visual goes here <Check at={0} size={60} /></div>
      <div style={{marginTop: 22, display: "inline-flex", background: hexA(C.red, 0.16), border: `3px solid ${C.red}`, borderRadius: 999, padding: "12px 26px", fontFamily: SANS, fontWeight: 900, fontSize: 38, color: C.red}}>one real number</div>
    </div>
  </AbsoluteFill>
);
