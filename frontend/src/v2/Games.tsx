import { useState } from "react";
import {
  ArrowRight,
  Play,
  Image,
  Volume2,
  Languages,
  ArrowLeftRight,
  Link2,
  Shuffle,
  Trophy,
  CheckCircle2,
  RotateCcw,
} from "lucide-react";
import { client } from "./client";
import type {
  Topic,
  WordSet,
  Config,
  GameState,
  AnswerResult,
  Question,
} from "./types";
import { gameTypes, levels, parts } from "./types";
import {
  Button,
  Modal,
  SectionTitle,
  Loading,
  ErrorBox,
  Art,
  AudioPlayer,
  useAsync,
} from "./ui";
export const gameIcons = [
  Languages,
  ArrowLeftRight,
  Image,
  Volume2,
  Shuffle,
  Link2,
  Link2,
];
const descriptions = [
  "Inglizcha so‘zga mos tarjimani toping.",
  "O‘zbekcha ma’nodan inglizcha so‘zni eslang.",
  "Rasmni so‘z bilan bog‘lang.",
  "American talaffuzni tinglab javob bering.",
  "Qarama-qarshi ma’noli so‘zlarni toping.",
  "Ma’nodosh so‘zlarni tanlang.",
  "So‘zlarni tarjimasi bilan juftlang.",
];
export function Games({ onSetup }: { onSetup: (p: Partial<Config>) => void }) {
  return (
    <>
      <SectionTitle
        eyebrow="O‘YNAB ESLAB QOLING"
        title="Bugun qanday o‘rganamiz?"
        text="O‘zingizga mos usulni tanlang. Har bir o‘yin — yangi mashq."
      />
      <div className="v2-games-grid">
        {gameTypes.map((g, i) => {
          const Icon = gameIcons[i];
          return (
            <button
              className={"v2-game-card tone-" + i}
              key={g.key}
              onClick={() => onSetup({ game_type: g.key })}
            >
              <span className="v2-game-icon">
                <Icon size={27} />
              </span>
              <span className="eyebrow">
                {String(i + 1).padStart(2, "0")} · SO‘Z O‘YINI
              </span>
              <h2>{g.label}</h2>
              <p>{descriptions[i]}</p>
              <strong>
                Boshlash <ArrowRight size={17} />
              </strong>
            </button>
          );
        })}
      </div>
      <div className="v2-info-strip">
        <RotateCcw />
        <div>
          <strong>Bilim takrorlash bilan mustahkamlanadi.</strong>
          <p>
            Natija o‘yin oxirida ko‘rsatiladi. Yana o‘ynab, bilimingizni mustahkamlang.
          </p>
        </div>
      </div>
    </>
  );
}
export function GameSetup({
  preset,
  topics,
  sets,
  onClose,
  onStart,
}: {
  preset: Partial<Config>;
  topics: Topic[];
  sets: WordSet[];
  onClose: () => void;
  onStart: (s: GameState) => void;
}) {
  const [config, setConfig] = useState<Config>({
      game_type: "en_uz",
      source: "mixed",
      answer_type: "choice",
      language: "en",
      count: "all",
      ...preset,
    }),
    [busy, setBusy] = useState(false),
    [error, setError] = useState<unknown>(null);
  const types = useAsync(() => client.types(), []);
  const change = (k: keyof Config, v: unknown) =>
    setConfig((c) => ({ ...c, [k]: v }));
  async function start(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const d = { ...config };
      if (d.source !== "set") delete d.word_set;
      if (!d.topic) delete d.topic;
      if (!d.level) delete d.level;
      if (d.game_type === "matching") d.answer_type = "choice";
      onStart(await client.start(d));
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  return (
    <Modal
      title="Mashqni o‘zingizga moslang"
      onClose={() => {
        if (!busy) onClose();
      }}
    >
      <p className="muted-small">
        So‘zlar bir o‘yinda takrorlanmaydi. Variantlar tanlangan manbadan olinadi. Mos so‘zlar kam bo‘lsa, savollar soni avtomatik kamayadi.
      </p>
      <ErrorBox error={types.error || error} />
      <form className="v2-form" onSubmit={start}>
        <label>
          O‘yin turi
          <select
            value={config.game_type}
            onChange={(e) => change("game_type", e.target.value)}
            disabled={busy}
          >
            {(types.data || gameTypes).map((g) => (
              <option key={g.key} value={g.key}>
                {g.label}
              </option>
            ))}
          </select>
        </label>
        <div className="v2-form-row">
          <label>
            So‘zlar manbasi
            <select
              value={config.source}
              disabled={busy}
              onChange={(e) => {
                const source = e.target.value;
                setConfig((c) => ({
                  ...c,
                  source,
                  count: "all",
                  ...(source === "set" ? { word_set: sets[0]?.id } : {}),
                }));
              }}
            >
              {[
                ["mixed", "Aralash"],
                ["set", "To‘plam"],
                
                
                
              ].map(([v, l]) => (
                <option key={v} value={v}>
                  {l === "AB" ? "A1–A2 umumiy" : l}
                </option>
              ))}
            </select>
          </label>
          <label>
            Daraja
            <select
              value={config.level || ""}
              disabled={busy}
              onChange={(e) => change("level", e.target.value)}
            >
              <option value="">Barchasi</option>
              {levels.map((l) => (
                <option key={l} value={l}>{l === "AB" ? "A1–A2 umumiy" : l}</option>
              ))}
            </select>
          </label>
        </div>
        {config.source === "set" && (
          <label>
            To‘plam
            <select
              required
              value={config.word_set || ""}
              disabled={busy}
              onChange={(e) => setConfig((c) => ({...c, word_set: Number(e.target.value), count: "all"}))}
            >
              <option value="">Tanlang</option>
              {sets.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.title}
                </option>
              ))}
            </select>
          </label>
        )}
        <div className="v2-form-row">
          <label>
            Mavzu
            <select
              value={config.topic || ""}
              disabled={busy}
              onChange={(e) => change("topic", Number(e.target.value))}
            >
              <option value="">Barchasi</option>
              {topics.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.title}
                </option>
              ))}
            </select>
          </label>

        </div>
        <div className="v2-form-row">
          <label>
            Javob usuli
            <select
              disabled={busy || config.game_type === "matching"}
              value={
                config.game_type === "matching" ? "choice" : config.answer_type
              }
              onChange={(e) => change("answer_type", e.target.value)}
            >
              <option value="choice">Variant tanlash</option>
              <option value="text">Yozib javob berish</option>
            </select>
          </label>
          <label>
            Savollar soni
            <select
              disabled={busy}
              value={config.count}
              onChange={(e) => change("count", e.target.value === "all" ? "all" : Number(e.target.value))}
            >
              <option value="all">Barchasi — takrorlanmasdan</option>
              {[5, 10, 20, 30].map((n) => (
                <option key={n} value={n} disabled={config.source === "set" && n > (sets.find((s) => s.id === config.word_set)?.ready_count || 0)}>
                  {n} ta
                </option>
              ))}
            </select>
          </label>
        </div>
        <Button type="submit" disabled={busy || types.loading || !!types.error}>
          <Play size={17} />
          {busy ? "Savollar tayyorlanmoqda…" : "Mashqni boshlash"}
        </Button>
      </form>
    </Modal>
  );
}
export function Game({
  initial,
  onClose,
  onUpdate,
  onAgain,
}: {
  initial: GameState;
  onClose: () => void;
  onUpdate: () => void;
  onAgain: (c: Partial<Config>) => void;
}) {
  const [state, setState] = useState(initial),
    [result, setResult] = useState<AnswerResult | null>(null),
    [busy, setBusy] = useState(false),
    [error, setError] = useState<unknown>(null);
  async function answer(value: string | Record<string, string>) {
    if (!state.question) return;
    setBusy(true);
    setError(null);
    try {
      const r = await client.answer(state.session.id, state.question.id, value);
      setResult(r);
      onUpdate();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  async function reload() {
    setBusy(true);
    try {
      setState(await client.resume(state.session.id));
      setResult(null);
      setError(null);
      onUpdate();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  async function stop() {
    setBusy(true);
    try {
      await client.finish(state.session.id);
      onUpdate();
      onClose();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  const q = state.question;
  const session = result?.session || state.session;
  const completed = !q;
  const percent = session.total
    ? Math.round((session.correct / session.total) * 100)
    : 0;
  return (
    <Modal
      title={
        completed
          ? "Mashq natijasi"
          : gameTypes.find((g) => g.key === session.game_type)?.label ||
            "So‘z o‘yini"
      }
      onClose={onClose}
      wide
    >
      <ErrorBox error={error} />
      {!!error && (
        <Button variant="secondary" disabled={busy} onClick={reload}>
          O‘yin holatini qayta olish
        </Button>
      )}
      {completed ? (
        <div className="v2-game-result">
          <span className="v2-trophy">
            <Trophy size={45} />
          </span>
          <span className="eyebrow">YANA BIR QADAM OLDINGA</span>
          <h2>
            {percent >= 70
              ? "Ajoyib mashq bo‘ldi!"
              : "Davom eting, o‘rganasiz!"}
          </h2>
          <div className="v2-score">
            {session.correct}
            <span> / {session.total}</span>
          </div>
          <p>
            {percent}% to‘g‘ri javob ·{" "}
            {session.status === "abandoned" ? "To‘xtatilgan" : "Yakunlangan"}
          </p>
          <div className="v2-actions">
            <Button
              onClick={() => {
                onClose();
                onAgain(session.config);
              }}
            >
              <RotateCcw size={16} />
              Yana o‘ynash
            </Button>
            <Button variant="secondary" onClick={onClose}>
              Yakunlash
            </Button>
          </div>
        </div>
      ) : (
        <>
          <div className="v2-question-meta">
            <span>
              Savol {q.position} / {session.total}
            </span>
            <span>
              <CheckCircle2 size={16} />
              {session.correct} ta to‘g‘ri
            </span>
          </div>
          <div className="progress-track">
            <span
              style={{ width: ((q.position - 1) / session.total) * 100 + "%" }}
            />
          </div>
          <QuestionPane
            key={q.id}
            question={q}
            busy={busy}
            result={result}
            onAnswer={answer}
          />
          {result && (
            <>
              <div
                className={
                  "v2-feedback " + (result.is_correct ? "correct" : "wrong")
                }
                role="status"
              >
                <strong>
                  {result.is_correct
                    ? "To‘g‘ri, davom etamiz!"
                    : "To‘g‘ri javobni eslab qoling."}
                </strong>
                {result.feedback.accepted_answers && (
                  <p>Javob: {result.feedback.accepted_answers.join(" / ")}</p>
                )}
                {result.feedback.correct_mapping && (
                  <div>
                    {q.left?.map((l) => (
                      <p key={l.id}>
                        {l.text} —{" "}
                        {
                          q.right?.find(
                            (r) =>
                              r.id === result.feedback.correct_mapping![l.id],
                          )?.text
                        }
                      </p>
                    ))}
                  </div>
                )}
              </div>
              <Button
                className="v2-next"
                onClick={() => {
                  setState({
                    session: result.session,
                    question: result.next_question,
                  });
                  setResult(null);
                  setError(null);
                }}
              >
                {result.next_question ? "Keyingi savol" : "Natijani ko‘rish"}
                <ArrowRight size={18} />
              </Button>
            </>
          )}
          <div className="v2-game-footer">
            <small>
              O‘yin va natija tarixga saqlanmaydi.
            </small>
            <Button variant="ghost" disabled={busy} onClick={stop}>
              O‘yinni to‘xtatish
            </Button>
          </div>
        </>
      )}
    </Modal>
  );
}
function QuestionPane({
  question: q,
  busy,
  result,
  onAnswer,
}: {
  question: Question;
  busy: boolean;
  result: AnswerResult | null;
  onAnswer: (a: string | Record<string, string>) => void;
}) {
  const [value, setValue] = useState(""),
    [mapping, setMapping] = useState<Record<string, string>>({}),
    [left, setLeft] = useState(q.left?.[0]?.id || "");
  const disabled = busy || !!result;
  const ready =
    q.kind === "matching"
      ? q.left?.every((l) => mapping[l.id])
      : Boolean(value.trim());
  return (
    <div className="v2-question">
      <h2>{q.prompt}</h2>
      {q.meaning_hint_uz && <p className="v2-hint">{q.meaning_hint_uz}</p>}
      {q.image && (
        <div className="v2-question-art">
          <Art src={q.image} alt="So‘zni topish uchun rasm" />
        </div>
      )}
      {q.audio && (
        <AudioPlayer
          src={q.audio}
          
          label="So‘zni tinglang · American"
        />
      )}
      {q.kind === "matching" ? (
        <div className="v2-matching">
          <div>
            {q.left?.map((l) => (
              <button
                key={l.id}
                disabled={disabled}
                className={
                  "v2-match " +
                  (left === l.id ? "selected " : "") +
                  (mapping[l.id] ? "paired" : "")
                }
                onClick={() => setLeft(l.id)}
              >
                <strong>{l.text}</strong>
                <small>
                  {q.right?.find((r) => r.id === mapping[l.id])?.text ||
                    "Mos tarjimani tanlang"}
                </small>
              </button>
            ))}
          </div>
          <div>
            {q.right?.map((r) => (
              <button
                className={
                  "v2-match " +
                  (Object.values(mapping).includes(r.id) ? "paired" : "")
                }
                key={r.id}
                disabled={disabled || !left}
                onClick={() => {
                  setMapping((old) => {
                    const next = Object.fromEntries(
                      Object.entries(old).filter(
                        ([k, v]) => k !== left && v !== r.id,
                      ),
                    );
                    next[left] = r.id;
                    return next;
                  });
                  setLeft(
                    q.left?.find((l) => l.id !== left && !mapping[l.id])?.id ||
                      "",
                  );
                }}
              >
                {r.text}
              </button>
            ))}
          </div>
        </div>
      ) : q.options?.length ? (
        <div className="v2-options">
          {q.options.map((o, i) => (
            <button
              className={
                "v2-choice " +
                (value === o ? "selected " : "") +
                (result?.feedback.accepted_answers?.includes(o)
                  ? "correct"
                  : "")
              }
              key={o}
              aria-pressed={value === o}
              disabled={disabled}
              onClick={() => setValue(o)}
            >
              <span>{String.fromCharCode(65 + i)}</span>
              {o}
            </button>
          ))}
        </div>
      ) : (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (ready && !disabled) onAnswer(value.trim());
          }}
        >
          <label className="v2-answer-label">
            Javobingiz
            <input
              autoFocus
              value={value}
              onChange={(e) => setValue(e.target.value)}
              disabled={disabled}
              maxLength={150}
              autoComplete="off"
              placeholder="So‘zni yozing…"
            />
          </label>
        </form>
      )}
      {!result && (
        <Button
          className="v2-check"
          disabled={!ready || busy}
          onClick={() =>
            onAnswer(q.kind === "matching" ? mapping : value.trim())
          }
        >
          {busy ? "Tekshirilmoqda…" : "Tekshirish"}
          <CheckCircle2 size={18} />
        </Button>
      )}
    </div>
  );
}
