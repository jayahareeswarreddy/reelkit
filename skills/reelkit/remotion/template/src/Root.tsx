import React from "react";
import {Composition, Still} from "remotion";
import {Reel} from "./Reel";
import {CoverArt} from "./Cover";
import {Gallery} from "./Gallery";
import {FPS, H, TOTAL, W} from "./lib";
export const Root: React.FC = () => (
  <>
    <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={FPS} width={W} height={H} />
    <Still id="Cover" component={CoverArt} width={W} height={H} />
    <Composition id="Gallery" component={Gallery} durationInFrames={91} fps={30} width={W * 2} height={6400} />
  </>
);
