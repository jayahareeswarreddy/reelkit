/* Gallery: one still (2160x3840) showing every component, for STYLE.md and for picking pieces. Render: python rv.py gallery (renders frame 90, when every entrance has settled) */
import React from "react";
import {AbsoluteFill} from "remotion";
import {C, FontFaces, INK, PAPER, SANS} from "./lib";
import {BigWord, Bubble, Chip, Check, CodeStream, CommentBox, Dialog, Donut, Bar, Heading, Hl, ICONS, Icon, LoopRing, Orb, Paper, PaperRef, Poll, QuestionTitle, QuoteCard, Rich, StepRow, Tile,
  Toast, ToolStep, Window, WordStamp} from "./ui";

const Cell: React.FC<{x: number; y: number; label: string; light?: boolean; children: React.ReactNode}> = ({x, y, label, light, children}) => (
  <div style={{position: "absolute", left: x * 1080, top: y * 1280, width: 1080, height: 1280, overflow: "hidden", background: light ? PAPER : "transparent", borderRight: "2px solid #223", borderBottom: "2px solid #223"}}>
    <div style={{position: "absolute", left: 0, top: -400, width: 1080, height: 1920, transform: "scale(1)", transformOrigin: "0 0"}}>{children}</div>
    <div style={{position: "absolute", left: 24, top: 18, fontFamily: SANS, fontWeight: 900, fontSize: 34, color: light ? INK : C.amber, background: light ? "#fff" : "#000a", padding: "6px 16px", borderRadius: 12}}>{label}</div>
  </div>
);

export const Gallery: React.FC = () => (
  <AbsoluteFill style={{background: C.bg}}>
    <FontFaces />
    <Cell x={0} y={0} label="QuestionTitle + BigWord">
      <QuestionTitle top={560} parts={[["Can", 0, "plain"], ["vibe coding", 0, "key"], ["\n", 0, "plain"], ["build an app", 0, "plain"], ["\n", 0, "plain"], ["without code?", 0, "accent"]]} />
      <BigWord text="YES" at={-1} top={1130} hold={999} />
    </Cell>
    <Cell x={1} y={0} label="Window + Bubble + stamps + Rich">
      <Window><Bubble who="you" at={0}><Rich from={-999} size={44} segs={[{t: "Explain it in "}, {t: "2 sentences", hl: C.green}]} /></Bubble>
        <Bubble who="ai" at={0} stamp={{ok: false, at: 0}}><Rich from={-999} size={42} segs={[{t: "A long, vague answer", hl: C.red}]} /></Bubble>
        <Bubble who="ai" at={0} stamp={{ok: true, at: 0}}><Rich from={-999} size={42} segs={[{t: "Exactly two sentences."}]} /></Bubble>
        <div style={{marginTop: 30, display: "flex", gap: 16}}><Chip text="ONLY TALKS" /><Chip text="DONE" color={C.green} filled /></div></Window>
    </Cell>
    <Cell x={0} y={1} label="Heading + StepRow + CodeStream">
      <Heading kicker="KICKER" title="Twenty chars max" color={C.violet} top={480} />
      <Window style={{top: 700, height: 700}} title="Agent">
        <StepRow icon="search" label="Searched 3 restaurants" at={0} done={0} />
        <StepRow icon="cal" label="Booked: Friday, 8 pm" at={0} done={0} color={C.green} />
        <div style={{marginTop: 20}}><CodeStream from={-999} lines={[["function ", "add", "() {"], ["  list.", "append", "(li);"], ["}"]]} /></div>
      </Window>
    </Cell>
    <Cell x={1} y={1} label="LoopRing">
      <div style={{position: "absolute", inset: 0, transform: "translateY(-30px)"}}>
        <LoopRing nodes={[["THINK", "what next?", C.violet], ["ACT", "use a tool", C.cyan], ["LOOK", "check it", C.amber]]} marks={[-60, -40, -20]} center={<Check at={-30} size={110} />} />
      </div>
    </Cell>
    <Cell x={0} y={2} label="Light: PaperRef + Paper + Donut + Bar" light>
      <PaperRef title="ReAct: Synergizing Reasoning and Acting" meta="Yao et al. · ICLR 2023 · Figure 1" at={-30} top={480} />
      <Paper at={-30} style={{top: 760, display: "flex", gap: 30, alignItems: "center"}}><Donut a={-60} pct={45} light size={300} />
        <div style={{flex: 1}}><Bar a={-60} label="works" value={80} max={100} color={C.green} unit="%" light /><Bar a={-60} label="safe" value={55} max={100} color={C.red} unit="%" light /></div></Paper>
    </Cell>
    <Cell x={1} y={2} label="QuoteCard + Hl + ToolStep">
      <QuoteCard initials="AK" name="Real Person" meta="role · date of the post" at={-30} top={470}>“Their real words, with <Hl a={-30}>a highlight</Hl> on the part you say.”</QuoteCard>
      <div style={{position: "absolute", left: 60, right: 60, top: 1000}}><ToolStep a={-60} query="Search[Front Row]" fail={-30}><div style={{fontFamily: SANS, fontWeight: 700, fontSize: 38, color: C.red}}>Could not find [Front Row].</div></ToolStep></div>
    </Cell>
    <Cell x={0} y={3} label="Tile + Dialog">
      <div style={{position: "absolute", left: 50, right: 50, top: 470, display: "flex", gap: 22}}><Tile icon="fridge" label="Checks fridge" a={-60} color={C.cyan} /><Tile icon="cart" label="Buys" a={-60} color={C.amber} /><Tile icon="pan" label="Cooks" a={-60} color={C.green} /></div>
      <Dialog at={-30} top={830} title="Agent wants to:" body={<>Pay ₹1,200 for 2 tickets</>} />
    </Cell>
    <Cell x={1} y={3} label="Poll + CommentBox (ending)">
      <div style={{position: "absolute", inset: 0, transform: "translateY(240px)"}}><Poll at={-30} question="Which one is an agent?" options={[["A", "Writes an email for you", -30], ["B", "Answers emails by itself", -30]]} /><CommentBox at={-60} top={1000} /></div>
    </Cell>
    <Cell x={0} y={4} label="Toast + WordStamp + Orb">
      <Toast at={-30} top={500} text={<>The app ran it<br />as code!</>} icon="unlock" />
      <Toast at={-30} top={720} color={C.green} icon="lock" text={<>A safe app shows<br />it as text</>} />
      <div style={{position: "absolute", left: 0, right: 0, top: 1000, display: "flex", justifyContent: "center", gap: 60, alignItems: "center"}}><WordStamp text="CHECKED" at={-60} /><Orb at={-60} size={200} /></div>
    </Cell>
    <Cell x={1} y={4} label="Icon set (36)">
      <div style={{position: "absolute", left: 60, right: 60, top: 500, display: "flex", flexWrap: "wrap", gap: 26}}>
        {ICONS.map((n) => <div key={n} style={{width: 140, display: "flex", flexDirection: "column", alignItems: "center", gap: 6}}><Icon n={n} s={84} c={C.cyan} /><div style={{fontFamily: SANS, fontSize: 22, color: C.dim}}>{n}</div></div>)}
      </div>
    </Cell>
  </AbsoluteFill>
);
