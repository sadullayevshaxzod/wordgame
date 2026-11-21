import {
  ArrowRight,
  BookOpen,
  Play,
  MessageCircle,
  RotateCcw,
  CheckCircle2,
  Layers3,
  Target,
  Sparkles,
} from "lucide-react";
import type { WordSet, Config } from "./types";
import { HeroIllustration, SetArtwork } from "../components/Illustration";
import { Button, SectionTitle } from "./ui";
export function Home({sets,navigate,onSetup}:{sets:WordSet[];navigate:(p:string)=>void;onSetup:(c:Partial<Config>)=>void}) {
  return (
    <>
      <SectionTitle
        eyebrow="SIZNING O‘QUV MAYDONINGIZ"
        title="Salom, O‘quvchi ✦"
        text="Bugun yangi so‘zlar uchun ajoyib kun."
        action={
          <span className="count-chip">
            {new Date().getDate() +
              "-" +
              [
                "yanvar",
                "fevral",
                "mart",
                "aprel",
                "may",
                "iyun",
                "iyul",
                "avgust",
                "sentabr",
                "oktabr",
                "noyabr",
                "dekabr",
              ][new Date().getMonth()]}
          </span>
        }
      />
      <section className="hero">
        <div className="hero-copy">
          <div className="hero-kicker">
            <Sparkles size={15} />
            HAR KUNI OZGINADAN
          </div>
          <h2>
            Ingliz tiliga yo‘l oching.<span>Har kuni yangi qadam.</span>
          </h2>
          <p>
            Yangi so‘zlar, jonli dialoglar va qiziqarli o‘yinlar.
            <br />
            Ingliz tilini o‘zingizga yoqadigan usulda o‘rganing.
          </p>
          <Button onClick={() => onSetup({})}>
            <Play size={18} fill="currentColor" />
            Mashqni boshlash
            <ArrowRight size={17} />
          </Button>
          <div className="hero-footnote">
            Sizning sur’atingiz. Sizning natijangiz.
          </div>
        </div>
        <HeroIllustration />
      </section>
      <div className="section-heading">
        <div>
          <span className="eyebrow">TANLANG VA BOSHLANG</span>
          <h2>Bugun nimani kashf etamiz?</h2>
          <p>Tilni turli usullarda o‘rganing.</p>
        </div>
      </div>
      <div className="v2-paths">
        <button className="tone-0" onClick={() => navigate("words")}>
          <BookOpen size={28} />
          <span className="eyebrow">SO‘ZLAR OLAMI</span>
          <h2>Bir so‘zdan boshlang</h2>
          <p>Rasm, American audio va misol gaplar bilan.</p>
          <strong>
            Lug‘atni ochish <ArrowRight size={17} />
          </strong>
        </button>
        <button className="tone-1" onClick={() => navigate("dialogues")}>
          <MessageCircle size={28} />
          <span className="eyebrow">TINGLANG VA TAKRORLANG</span>
          <h2>Hayotdagi suhbatlar</h2>
          <p>Tanishuv, kafeda buyurtma va yangi vaziyatlar.</p>
          <strong>
            Suhbatlarni ko‘rish <ArrowRight size={17} />
          </strong>
        </button>
        <button className="tone-2" onClick={() => navigate("games")}>
          <Layers3 size={28} />
          <span className="eyebrow">BILIMINGIZNI SINANG</span>
          <h2>O‘ynab eslab qoling</h2>
          <p>Rasm, audio, antonimlar va juftlash o‘yinlari.</p>
          <strong>
            O‘yin tanlash <ArrowRight size={17} />
          </strong>
        </button>
      </div>
      <div className="section-heading">
        <div>
          <h2>Qiziqishlaringizdan boshlang</h2>
          <p>Mavzular bo‘yicha kichik kashfiyotlar.</p>
        </div>
        <Button variant="ghost" onClick={() => navigate("sets")}>
          Barcha to‘plamlar <ArrowRight size={16} />
        </Button>
      </div>
      <div className="collection-grid v2-home-sets">
        {sets.filter((s) => !s.parent).slice(0, 3).map((s, i) => (
          <button
            className="collection-card"
            key={s.id}
            onClick={() => navigate("sets")}
          >
            <div className="collection-image">
              {s.cover ? <img src={s.cover} alt={s.title} style={{width:"100%",height:"100%",objectFit:"contain"}} /> : <SetArtwork index={i} />}
              <span className="level-badge">{s.level === "AB" ? "A1–A2" : s.level || "A1 · A2 · B1"}</span>
            </div>
            <div className="collection-copy">
              <span className="eyebrow">SO‘ZLAR TO‘PLAMI</span>
              <h3>{s.title}</h3>
              <p>{s.ready_count} ta so‘z</p>
              <div className="collection-meta">
                <span>O‘rganish</span>
                <ArrowRight size={17} />
              </div>
            </div>
          </button>
        ))}
      </div>
      <div className="v2-info-strip">
        <Sparkles />
        <div>
          <strong>Yangi so‘zni bitta gap bilan bog‘lang.</strong>
          <p>
            So‘z detailida o‘zingizga mos darajada inglizcha–o‘zbekcha misollar
            yarating.
          </p>
        </div>
        <Button variant="ghost" onClick={() => navigate("words")}>
          So‘z tanlash <ArrowRight size={16} />
        </Button>
      </div>
    </>
  );
}
