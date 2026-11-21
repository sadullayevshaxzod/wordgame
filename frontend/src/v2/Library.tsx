import { useState } from "react";
import {
  ArrowRight,
  Layers3,
  Play,
  RotateCcw,
  Bookmark,
  Trash2,
} from "lucide-react";
import type { WordSet, Config, GameState } from "./types";
import { gameTypes, translation } from "./types";
import { client } from "./client";
import { SetArtwork } from "../components/Illustration";
import {
  Art,
  Button,
  SectionTitle,
  Empty,
  ErrorBox,
  Loading,
  Pager,
  useAsync,
} from "./ui";
export function Sets({
  sets,
  navigate,
  onSetup,
}: {
  sets: WordSet[];
  navigate: (s: string) => void;
  onSetup: (c: Partial<Config>) => void;
}) {
  const [parent, setParent] = useState<number | null>(null);
  const current = sets.find((s) => s.id === parent);
  const visible = sets.filter((s) => (s.parent || null) === parent);
  return (
    <>
      {parent !== null && <Button variant="secondary" onClick={() => setParent(current?.parent || null)}>← Yuqori to‘plam</Button>}
      {current && <><h2>{current.title}</h2><Button onClick={() => navigate("words/set/" + current.id)}>Shu mavzudagi barcha so‘zlar</Button></>}
      <SectionTitle
        eyebrow="QIZIQISHLARINGIZDAN BOSHLANG"
        title="So‘zlar to‘plami"
        text="Bir mavzu atrofida yangi so‘zlarni kashf eting."
      />
      <div className="collection-grid catalog-grid">
        {visible.map((s, i) => (
          <article className="collection-card v2-set-card" key={s.id}>
            <button
              className="v2-set-open"
              onClick={() => sets.some((child) => child.parent === s.id) ? setParent(s.id) : navigate("words/set/" + s.id)}
            >
              <div className="collection-image">
                {s.cover ? <Art src={s.cover} alt={s.title} /> : <SetArtwork index={i % 6} />}
                <span className="level-badge">
                  {s.level === "AB" ? "A1–A2 umumiy" : s.level || "A1 · A2 · B1"}
                </span>
                <span className="collection-arrow">
                  <ArrowRight size={18} />
                </span>
              </div>
              <div className="collection-copy">
                <span className="eyebrow">SO‘ZLAR TO‘PLAMI</span>
                <h3>{s.title}</h3>
                <p>
                  {s.description ||
                    "Mavzuga mos so‘zlar va yangi kashfiyotlar."}
                </p>
                <div className="collection-meta">
                  <span>{s.ready_count} ta so‘z</span>
                  <span>
                    O‘rganish <ArrowRight size={14} />
                  </span>
                </div>
              </div>
            </button>
            <Button
              variant="ghost"
              onClick={() => onSetup({ source: "set", word_set: s.id })}
            >
              <Play size={15} />
              Shu to‘plam bilan o‘ynash
            </Button>
          </article>
        ))}
      </div>
      {!sets.length && <Empty title="To‘plamlar hali qo‘shilmagan" />}
    </>
  );
}
