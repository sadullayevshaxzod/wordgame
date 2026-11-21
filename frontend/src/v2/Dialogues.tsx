import { useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  MessageCircle,
  Play,
  Eye,
  EyeOff,
} from "lucide-react";
import type { Topic } from "./types";
import { client } from "./client";
import { youtube } from "./api";
import { Filters } from "./Words";
import {
  Button,
  Art,
  SectionTitle,
  ErrorBox,
  Loading,
  Empty,
  AudioPlayer,
  useAsync,
} from "./ui";
export function Dialogues({
  topics,
  navigate,
}: {
  topics: Topic[];
  navigate: (p: string) => void;
}) {
  const [level, setLevel] = useState(""),
    [topic, setTopic] = useState("");
  const data = useAsync(() => client.dialogues(level, topic), [level, topic]);
  return (
    <>
      <SectionTitle
        eyebrow="TINGLANG TUSHUNING TAKRORLANG"
        title="Haqiqiy hayot suhbatlari"
        text="Kundalik vaziyatlar orqali inglizchaga yaqinlashing."
      />
      <Filters
        topics={topics}
        level={level}
        topic={topic}
        onLevel={setLevel}
        onTopic={setTopic}
      />
      <ErrorBox error={data.error} />
      {data.loading ? (
        <Loading />
      ) : data.data?.length ? (
        <div className="v2-dialog-grid">
          {data.data.map((d, i) => (
            <button
              className="v2-dialog-card"
              key={d.id}
              onClick={() => navigate("dialogue/" + d.id)}
            >
              <div className={"v2-dialog-cover tone-" + i}>
                <Art
                  src={
                    d.cover ||
                    "/learning/" + (i % 2 ? "cafe" : "greetings") + ".svg"
                  }
                  alt=""
                />
                <span className="level-badge">{d.level === "AB" ? "A1–A2" : d.level}</span>
                <span className="v2-play-circle">
                  <Play size={23} />
                </span>
              </div>
              <div>
                <span className="eyebrow">
                  {d.video_url ? "VIDEO SUHBAT" : "TINGLASH VA AMALIYOT"}
                </span>
                <h2>{d.title}</h2>
                <p>{d.description}</p>
                <span className="v2-card-link">
                  Suhbatni ochish <ArrowRight size={16} />
                </span>
              </div>
            </button>
          ))}
        </div>
      ) : (
        !data.error && <Empty title="Mos suhbat topilmadi" />
      )}
    </>
  );
}
export function DialogueDetail({
  id,
  navigate,
}: {
  id: number;
  navigate: (p: string) => void;
  protectedAction: (fn: () => void) => void;
}) {
  const data = useAsync(() => client.dialogue(id), [id]);
  const [showUz, setShowUz] = useState(true),
    [role, setRole] = useState(""),
    [loaded, setLoaded] = useState(false);
  const d = data.data;
  const embed = d?.video_url ? youtube(d.video_url) : null;
  return (
    <>
      <Button variant="ghost" onClick={() => navigate("dialogues")}>
        <ArrowLeft size={16} />
        Barcha suhbatlar
      </Button>
      <ErrorBox error={data.error} />
      {data.loading ? (
        <Loading />
      ) : d ? (
        <>
          <SectionTitle
            eyebrow={d.level + " · SUHBAT"}
            title={d.title}
            text={d.description}
          />
          <div className="v2-dialog-layout">
            <section className="v2-panel">
              <div className="v2-dialog-banner">
                <Art src={d.cover || "/learning/cafe.svg"} alt="" />
                <div>
                  <MessageCircle />
                  <h2>Listen. Understand. Speak.</h2>
                  <p>Avval tinglang, so‘ng matn bilan takrorlang.</p>
                </div>
              </div>
              {d.video_url && (
                <div className="v2-video">
                  {!embed ? (
                    <p>Videoni quyidagi havola orqali oching.</p>
                  ) : loaded ? (
                    <iframe
                      src={embed}
                      title={d.title}
                      allow="fullscreen; encrypted-media; picture-in-picture"
                      allowFullScreen
                    />
                  ) : (
                    <Button onClick={() => setLoaded(true)}>
                      <Play size={20} />
                      YouTube pleyerini ochish
                    </Button>
                  )}
                  <a href={d.video_url} target="_blank" rel="noreferrer">
                    YouTube’da ochish ↗
                  </a>
                </div>
              )}
              <AudioPlayer
                src={d.audio}
                label="Suhbat audiosi · American"
                
              />
              <div className="v2-dialog-tools">
                <Button
                  variant="secondary"
                  onClick={() => setShowUz((x) => !x)}
                >
                  {showUz ? <EyeOff size={16} /> : <Eye size={16} />}Tarjima{" "}
                  {showUz ? "yashirilsin" : "ko‘rsatilsin"}
                </Button>
                <label>
                  Rolni mashq qilish
                  <select
                    value={role}
                    onChange={(e) => setRole(e.target.value)}
                  >
                    <option value="">Barcha replikalar</option>
                    {[...new Set(d.lines.map((l) => l.speaker))].map((s) => (
                      <option key={s} value={s}>
                        {s} rolini yashirish
                      </option>
                    ))}
                  </select>
                </label>
              </div>
              <div className="v2-chat">
                {d.lines.map((l, i) => (
                  <article className={i % 2 ? "reply" : ""} key={l.id}>
                    <span className="v2-chat-avatar">{l.speaker[0]}</span>
                    <div>
                      <small>{l.speaker}</small>
                      {role === l.speaker ? (
                        <details className="v2-role">
                          <summary>
                            Javobni o‘zingiz ayting, keyin oching
                          </summary>
                          <p>{l.text_en}</p>
                          {showUz && <span>{l.text_uz}</span>}
                        </details>
                      ) : (
                        <>
                          <p>{l.text_en}</p>
                          {showUz && <span>{l.text_uz}</span>}
                        </>
                      )}
                    </div>
                  </article>
                ))}
              </div>
              <p className="muted-small">
                Rolni yashirish mustaqil takrorlash uchun. Ovoz yozilmaydi va
                talaffuz avtomatik baholanmaydi.
              </p>
            </section>
            <aside className="v2-panel v2-dialog-practice">
              <span className="eyebrow">TINGLANG VA TAKRORLANG</span>
              <h2>Suhbatni mashq qiling</h2>
              <p>Avval audioni matnga qaramasdan tinglang. Keyin inglizcha replikalarni ovoz chiqarib takrorlang.</p>
              <p>Tarjimani yashiring yoki suhbatdoshlardan birining rolini tanlab, uning gaplarini o‘zingiz ayting.</p>
            </aside>
          </div>

        </>
      ) : null}
    </>
  );
}