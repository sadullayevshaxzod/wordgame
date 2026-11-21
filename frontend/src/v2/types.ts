export type Page<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};
export type Topic = {
  id: number;
  title: string;
  slug: string;
  parent: number | null;
  order: number;
};
export type Meaning = {
  id: number;
  word_id: number;
  text: string;
  language: string;
  part_of_speech: string;
  level: string;
  definition_en: string;
  image: string | null;
  audio?: string | null;
  phonetic?: string;
  topics: Topic[];
  translations: {
    language: string;
    text: string;
    is_primary: boolean;
    is_accepted: boolean;
  }[];
};
export type Word = {
  id: number;
  language: string;
  text: string;
  meanings: Meaning[];
  parts_of_speech?: string[];
};
export type WordSet = {
  cover?: string;
  parent?: number | null;
  order?: number;
  id: number;
  title: string;
  slug: string;
  topic: number;
  level: string;
  description: string;
  ready_count: number;
};
export type Dialogue = {
  id: number;
  title: string;
  slug: string;
  level: string;
  topics: number[];
  description: string;
  cover: string | null;
  audio: string | null;
  video_url: string;
  lines: {
    id: number;
    speaker: string;
    text_en: string;
    text_uz: string;
    order: number;
    start_ms: number | null;
    end_ms: number | null;
  }[];
};
export type GameType = { key: string; label: string; supports_text: boolean };
export type Config = {
  game_type: string;
  source: string;
  word_set?: number;
  topic?: number;
  level?: string;
  language: string;
  answer_type: string;
  count: number | "all";
};
export type Session = {
  id: string;
  game_type: string;
  config: Config;
  total: number;
  correct: number;
  answered?: number;
  status: string;
  started_at: string;
  finished_at: string | null;
};
export type Question = {
  id: string;
  position: number;
  kind: string;
  prompt: string;
  context?: string;
  meaning_hint_uz?: string;
  part_of_speech?: string;
  options?: string[];
  image?: string;
  audio?: string;
  left?: { id: string; text: string }[];
  right?: { id: string; text: string }[];
};
export type GameState = { session: Session; question: Question | null };
export type Feedback = {
  accepted_answers?: string[];
  correct_mapping?: Record<string, string>;
};
export type AnswerResult = {
  is_correct: boolean;
  feedback: Feedback;
  session: Session;
  next_question: Question | null;
};
export type Examples = {
  meaning_id: number;
  level: string;
  examples: { en: string; uz: string }[];
  is_ai_generated: boolean;
  is_reviewed: boolean;
  note: string;
};
export const levels = ["A1", "A2", "B1"];
export const parts: Record<string, string> = {
  noun: "Ot",
  verb: "Fe’l",
  adjective: "Sifat",
  adverb: "Ravish",
  pronoun: "Olmosh",
  preposition: "Predlog",
  conjunction: "Bog‘lovchi",
  determiner: "Aniqlovchi",
  number: "Son",
  modal: "Modal fe’l",
  auxiliary: "Yordamchi fe’l",
  interjection: "Undov",
  other: "Boshqa",
};
export const translation = (m: Meaning) =>
  m.translations.find((t) => t.language === "uz" && t.is_primary)?.text ||
  m.translations.find((t) => t.language === "uz")?.text ||
  "Tarjima yo‘q";
export const gameTypes: GameType[] = [
  { key: "en_uz", label: "Inglizcha → O‘zbekcha", supports_text: true },
  { key: "uz_en", label: "O‘zbekcha → Inglizcha", supports_text: true },
  { key: "image_en", label: "Rasmga qarab topish", supports_text: true },
  { key: "audio_en", label: "Eshitib topish", supports_text: true },
  { key: "antonym", label: "Antonimini topish", supports_text: true },
  { key: "synonym", label: "Sinonimini topish", supports_text: true },
  { key: "matching", label: "So‘zlarni juftlash", supports_text: false },
];
