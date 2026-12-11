/* Per-reel settings. Scene keys must match voice.py SCRIPT keys (and timings.json). */
import React from "react";
import {S0, S1, S2, S3} from "./Scenes";

/** scene key -> component, in order */
export const SCENE_LIST: [string, React.FC][] = [["S0_Intro", S0], ["S1_Chat", S1], ["S2_Source", S2], ["S3_End", S3]];
/** caption words drawn in the blue serif box: ONE per sentence at most, the word the sentence is about */
export const KEY_WORDS = ["template", "before", "after", "source", "forty", "five", "percent", "question"];
/** word pairs kept in the same caption chunk */
export const PAIRS = ["forty five", "five percent"];
/** the light (paper) section: [first light scene, first dark scene after it], or null */
export const LIGHT: [string, string] | null = ["S2_Source", "S3_End"];
/** hide captions from this word on (the poll ending carries its own text), or null */
export const HIDE_CAPTIONS: [string, string] | null = ["S3_End", "which"];
