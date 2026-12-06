import React from "react";
import { Composition, Folder } from "remotion";
import "./fonts";
import { FPS, H, W } from "./theme";
import { MG } from "./registry";

export const RemotionRoot: React.FC = () => (
  <>
    {(["titles", "people", "vascu", "solar", "kosen", "ending"] as const).map((group) => (
      <Folder key={group} name={group}>
        {MG.filter((m) => m.group === group).map((m) => (
          <Composition
            key={m.id}
            id={m.id}
            component={m.component}
            durationInFrames={Math.round(m.dur * FPS)}
            fps={FPS}
            width={W}
            height={H}
          />
        ))}
      </Folder>
    ))}
  </>
);
