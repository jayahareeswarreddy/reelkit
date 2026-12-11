import {Config} from "@remotion/cli/config";
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setMuted(true); // audio is mixed separately (cues.py) and muxed by rv.py final
