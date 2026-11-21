import { useState, useEffect } from "react";
import {
  ArrowLeft,
  ArrowRight,
  Search,
  Sparkles,
  BookmarkPlus,
  Play,
  BookOpen,
} from "lucide-react";
import { client } from "./client";
import { ApiError } from "./api";
import type { Topic, WordSet, Word, Meaning, Examples } from "./types";
import { levels, parts, translation } from "./types";
import {
  Button,
  Art,
  AudioPlayer,
  SectionTitle,
  Translation,
  ErrorBox,
  Empty,
  Loading,
  Pager,
  useAsync,
} from "./ui";
export function Filters({
  level,
  topic,
  pos,
  onLevel,
  onTopic,
  onPos,
  topics,
}: {
  level: string;
  topic: string;
  pos?: string;
  onLevel: (v: string) => void;
  onTopic: (v: string) => void;
  onPos?: (v: string) => void;
  topics: Topic[];
}) {
  return (
    <div className="v2-filters">
      <select
        aria-label="Daraja"
        value={level}
        onChange={(e) => onLevel(e.target.value)}
      >
        <option value="">Barcha daraja</option>
        {levels.map((l) => (
          <option key={l} value={l}>{l === "AB" ? "A1–A2 umumiy" : l}</option>
        ))}
      </select>
      <select
        aria-label="Mavzu"
        value={topic}
        onChange={(e) => onTopic(e.target.value)}
      >
        <option value="">Barcha mavzu</option>
        {topics.map((t) => (
          <option key={t.id} value={t.id}>
            {t.title}
          </option>
        ))}
      </select>

    </div>
  );
}
export function WordTile({ word, onOpen }: { word: Word; onOpen: () => void }) {
  const m=word.meanings[0];
  return <article className="word-card v2-word">
    <button className="word-flip" onClick={onOpen}>
      <div className="word-art"><Art src={m?.image} alt={word.text}/></div>
      <span className="word-level">{m?.level}</span>
      <h3>{word.text}</h3><p>{m ? translation(m) : "Tarjima tekshirilmoqda"}</p>
    </button>
    <div className="word-bottom"><span>{[...new Set(word.meanings.map(m=>parts[m.part_of_speech]||m.part_of_speech))].join(" · ")}</span></div>
    <AudioPlayer src={m?.audio}  label="American · tinglash"/>
  </article>;
}
export function Words({
  topics,
  sets,
  navigate,
  setId = "",
  initialSearch = "",
}: {
  topics: Topic[];
  sets: WordSet[];
  navigate: (p: string) => void;
  setId?: string;
  initialSearch?: string;
}) {
  const [search, setSearch] = useState(initialSearch),
    [query, setQuery] = useState(initialSearch),
    [level, setLevel] = useState(""),
    [topic, setTopic] = useState(""),
    [page, setPage] = useState(1);
  const data = useAsync(
    () =>
      client.words({
        page,
        search: query,
        level,
        topic,
        set: setId,
      }),
    [page, query, level, topic, setId],
  );
  const choose = (fn: (v: string) => void) => (v: string) => {
    fn(v);
    setPage(1);
  };
  const set = sets.find((s) => s.id === Number(setId));
  return (
    <>
      <SectionTitle
        eyebrow="YANGI SO‘Z YANGI IMKONIYAT"
        title={set?.title || "So‘zlar olami"}
        text="Ko‘ring, tinglang va gap ichida qo‘llang."

      />
      {setId && (
        <Button variant="ghost" onClick={() => navigate("sets")}>
          <ArrowLeft size={16} />
          To‘plamlar
        </Button>
      )}
      <div className="v2-toolbar">
        {!setId ? (
          <form
            className="v2-search"
            onSubmit={(e) => {
              e.preventDefault();
              setQuery(search.trim());
              setPage(1);
            }}
          >
            <Search size={19} />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              maxLength={100}
              placeholder="Inglizcha yoki o‘zbekcha so‘z…"
              aria-label="So‘z qidirish"
            />
            <button type="submit">
              Qidirish <ArrowRight size={16} />
            </button>
          </form>
        ) : (
          <Button variant="secondary" onClick={() => navigate("words")}>
            <Search size={16} />
            Butun lug‘atdan qidirish
          </Button>
        )}
        <Filters
          topics={topics}
          level={level}
          topic={topic}
          onLevel={choose(setLevel)}
          onTopic={choose(setTopic)}
        />
      </div>
      <p className="muted-small v2-tip">
        ✦ Har bir inglizcha so‘z bitta kartada. Ma’nolarini karta ichida ko‘ring. American audioni tinglab takrorlang.
      </p>
      <ErrorBox error={data.error} />
      {!!data.error && (
        <Button variant="secondary" onClick={data.reload}>
          Qayta urinish
        </Button>
      )}
      {data.loading ? (
        <Loading />
      ) : data.data?.results.length ? (
        <>
          <div className="word-grid">
            {data.data.results.map((w) => (
              <WordTile
                key={w.id + "-" + w.meanings[0]?.id}
                word={w}
                onOpen={() =>
                  navigate("word/" + w.id + "/" + w.meanings[0]?.id)
                }
              />
            ))}
          </div>
          <Pager
            page={page}
            count={data.data.count}
            next={!!data.data.next}
            onChange={setPage}
          />
        </>
      ) : (
        !data.error && <Empty title="Mos so‘z topilmadi" />
      )}
    </>
  );
}
export function WordDetail({
  id,
  meaningId,
  navigate,
  protectedAction,
}: {
  id: number;
  meaningId?: number;
  navigate: (p: string) => void;
  protectedAction: (fn: () => void) => void;
}) {
  const data = useAsync(() => client.word(id), [id]);
  const [chosen, setChosen] = useState(meaningId);
  const word = data.data;
  const m = word?.meanings.find((m) => m.id === chosen) || word?.meanings[0];
  return (
    <>
      <Button variant="ghost" onClick={() => navigate("words")}>
        <ArrowLeft size={16} />
        Lug‘atga qaytish
      </Button>
      <ErrorBox error={data.error} />
      {data.loading ? (
        <Loading />
      ) : word && m ? (
        <>
          <div className="v2-meaning-tabs">
            {word.meanings.length > 1 &&
              word.meanings.map((a) => (
                <button
                  className={"pill " + (a.id === m.id ? "active" : "")}
                  key={a.id}
                  onClick={() => setChosen(a.id)}
                >
                  {parts[a.part_of_speech]} · {translation(a)}
                </button>
              ))}
          </div>
          <MeaningDetail
            key={m.id}
            word={word}
            meaning={m}
            navigate={navigate}
            protectedAction={protectedAction}
          />
        </>
      ) : (
        !data.error && <Empty title="So‘z topilmadi" />
      )}
    </>
  );
}
function MeaningDetail({
  word,
  meaning: m,
  navigate,
  protectedAction,
}: {
  word: Word;
  meaning: Meaning;
  navigate: (p: string) => void;
  protectedAction: (fn: () => void) => void;
}) {
  const [level, setLevel] = useState(m.level),
    [count, setCount] = useState(5),
    [batch, setBatch] = useState<Examples | null>(null),
    [error, setError] = useState<unknown>(null),
    [busy, setBusy] = useState(false),
    [retryAt, setRetryAt] = useState(0);
  const [now,setNow]=useState(Date.now());
  useEffect(()=>{if(!retryAt)return;const id=setInterval(()=>setNow(Date.now()),1000);return()=>clearInterval(id)},[retryAt]);
  const p = {audio:m.audio, phonetic:m.phonetic};
  async function generate() {
    setBusy(true);
    setError(null);
    try {
      setBatch(await client.examples(m, level, count));
    } catch (e) {
      setError(e);
      if(e instanceof ApiError && e.retryAfter)setRetryAt(Date.now()+e.retryAfter*1000);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <section className="v2-word-detail">
        <div className="v2-detail-art">
          <Art src={m.image} alt={word.text} />
          <span className="level-badge">{m.level === "AB" ? "A1–A2" : m.level}</span>
        </div>
        <div className="v2-detail-copy">
          <div className="eyebrow">
            {m.topics.map((t) => t.title).join(" / ") || "LUG‘AT"}
          </div>
          <span className="v2-pos">{parts[m.part_of_speech]}</span>
          <h1>{word.text}</h1>
          <h2>{translation(m)}</h2>
          {m.translations
            .filter((t) => !t.is_primary && t.language === "uz")
            .map((t) => (
              <span className="v2-alias" key={t.text}>
                {t.text}
              </span>
            ))}
          {m.definition_en && (
            <p className="v2-definition">{m.definition_en}</p>
          )}
          {p?.phonetic && (
            <p className="v2-phonetic">{p.phonetic} · American</p>
          )}
          <AudioPlayer src={p?.audio}  />
          <div className="v2-actions">
            <Button variant="ghost" onClick={() => navigate("games")}>
              <Play size={16} />
              O‘yin o‘ynash
            </Button>
          </div>

        </div>
      </section>
      <section className="v2-panel v2-ai">
        <div className="v2-panel-heading">
          <div>
            <span className="eyebrow">SO‘ZDAN GAPLARGA</span>
            <h2>
              <Sparkles size={22} />
              Misol gaplar yarating
            </h2>
            <p>
              Daraja va gaplar sonini tanlang. Har 5 daqiqada 2 marta gap yaratish mumkin.
            </p>
          </div>
          <span className="v2-ai-badge">MISOL GAPLAR</span>
        </div>
        <div className="v2-ai-controls">
          <label>
            Daraja
            <select
              value={level}
              disabled={busy}
              onChange={(e) => setLevel(e.target.value)}
            >
              {levels.map((l) => (
                <option key={l} value={l}>{l === "AB" ? "A1–A2 umumiy" : l}</option>
              ))}
            </select>
          </label>
          <label>
            Gaplar soni
            <select
              value={count}
              disabled={busy}
              onChange={(e) => setCount(Number(e.target.value))}
            >
              <option value={5}>5 ta gap</option>
              <option value={10}>10 ta gap</option>
            </select>
          </label>
          <Button
            disabled={busy || now<retryAt}
            onClick={() => protectedAction(() => void generate())}
          >
            <Sparkles size={17} />
            {busy ? "Gaplar tayyorlanmoqda…" : now<retryAt ? `${Math.ceil((retryAt-now)/1000)} soniya kuting` : "Gaplar yaratish"}
          </Button>
        </div>
        <ErrorBox error={error} />
        {batch && (
          <div className="v2-example-list">
            <p className="muted-small">
              {batch.level} · {batch.note}{" "}
              
            </p>
            {batch.examples.map((e, i) => (
              <article key={i}>
                <span className="v2-number">
                  {String(i + 1).padStart(2, "0")}
                </span>
                <div>
                  <p>{e.en}</p>
                  <Translation>{e.uz}</Translation>
                </div>
              </article>
            ))}
          </div>
        )}
        {!batch && !busy && (
          <div className="v2-ai-empty">
            <BookOpen size={28} />
            <p>Yangi so‘zni gap ichida eslab qoling.</p>
            <small>Tarjimani pastga qaragan strelka bilan ochasiz.</small>
          </div>
        )}
      </section>
    </>
  );
}
