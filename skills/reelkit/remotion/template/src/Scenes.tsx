/* Scenes, one component per SCRIPT key. This demo shows the four core patterns; replace it for each reel.
   Every time comes from at(KEY, "word") so the motion lands on the spoken word. */
import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {C, at} from "./lib";
import {BigWord, Bubble, CommentBox, Dots, Donut, Heading, Kick, Paper, PaperRef, Poll, QuestionTitle, Rich, SoftTitle, SourceLine, Window, rise, sp} from "./ui";

/* 1. INTRO: the question slams in with the topic in the blue box, a big answer word, then the first visual */
export const S0: React.FC = () => {
  const K = "S0_Intro";
  const f = useCurrentFrame();
  const start = at(K, "starting");
  return (
    <AbsoluteFill>
      <QuestionTitle parts={[["What", 1, "plain"], ["actually", at(K, "actually"), "plain"], ["\n", 0, "plain"], ["is this", at(K, "is"), "plain"], ["template?", at(K, "template"), "key"]]} />
      <BigWord text="START" at={at(K, "it's")} color={C.green} />
      {f >= start - 6 ? (
        <div style={{...rise(sp(f, start - 6, 14, 170), 120)}}>
          <Window title="New reel">
            <Bubble who="you" at={start - 4}><Rich from={start} cps={34} size={44} segs={[{t: "Make the next reel"}]} /></Bubble>
          </Window>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* 2. CHAT BEFORE / AFTER: a wrong answer gets a red cross, the better prompt gets a green tick */
export const S1: React.FC = () => {
  const K = "S1_Chat";
  const f = useCurrentFrame();
  const before = at(K, "before"), cross = at(K, "cross"), after = at(K, "after"), tick = at(K, "tick");
  return (
    <AbsoluteFill>
      <Heading kicker="PATTERN 2" title="Before and after" color={C.amber} />
      <Window>
        <Bubble who="you" at={before - 6}><Rich from={before - 4} cps={40} size={44} segs={[{t: "Explain it"}]} /></Bubble>
        <Bubble who="ai" at={before + 8} stamp={{ok: false, at: cross}}>{f < before + 18 ? <Dots /> : <Rich from={before + 18} cps={60} size={42} segs={[{t: "A long, vague answer…", hl: C.red, at: cross}]} />}</Bubble>
        <Bubble who="you" at={after - 4}><Rich from={after - 2} cps={40} size={44} segs={[{t: "Explain it in "}, {t: "2 sentences", hl: C.green, at: after + 10}]} /></Bubble>
        <Bubble who="ai" at={after + 12} stamp={{ok: true, at: tick}}>{f < after + 20 ? <Dots /> : <Rich from={after + 20} cps={60} size={42} segs={[{t: "Exactly what you wanted."}]} />}</Bubble>
      </Window>
    </AbsoluteFill>
  );
};

/* 3. LIGHT SECTION: a real source on paper, a number that counts up, the source line underneath */
export const S2: React.FC = () => {
  const K = "S2_Source";
  const f = useCurrentFrame();
  const forty = at(K, "forty");
  return (
    <AbsoluteFill>
      <SoftTitle text="A real source" light />
      <PaperRef title="Name of the report or paper" meta="Who · year · figure or page" at={at(K, "paper") - 6} />
      {f >= forty - 6 ? (
        <Paper at={forty - 6} style={{top: 700, display: "flex", flexDirection: "column", alignItems: "center"}}>
          <Kick t="THE NUMBER" />
          <Donut a={forty} pct={45} light />
        </Paper>
      ) : null}
      <SourceLine text="demo number: every real one needs a source here" light />
    </AbsoluteFill>
  );
};

/* 4. ENDING: question for the viewers in a poll card, the comment box types a placeholder */
export const S3: React.FC = () => {
  const K = "S3_End";
  return (
    <AbsoluteFill>
      <Poll at={at(K, "which")} question="Which scene will you use first?" options={[["A", "Chat before / after", at(K, "a", 1)], ["B", "Paper source", at(K, "b")], ["C", "Loop ring", at(K, "c")]]} />
      <CommentBox at={at(K, "comment")} top={1210} />
    </AbsoluteFill>
  );
};
