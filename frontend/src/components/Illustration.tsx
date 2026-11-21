import { Sparkles, Check, Star } from "lucide-react";
export function HeroIllustration() {
  return (
    <div className="hero-illustration" aria-hidden="true">
      <div className="hero-orbit" />
      <span className="hero-spark one">
        <Sparkles />
      </span>
      <span className="hero-spark two">✦</span>
      <div className="floating-label">
        <span className="label-check">
          <Check size={12} />
        </span>{" "}
        Yangi so‘z, yangi imkoniyat
      </div>
      <div className="back-flashcard" />
      <div className="hero-flashcard">
        <div className="mini-lang">
          ENGLISH <span>A1</span>
        </div>
        <img src="/illustrations/apple.svg" alt="" />
        <strong>apple</strong>
        <span className="phonetic">/ˈæp.əl/</span>
        <div className="flash-divider" />
        <span className="translation">olma</span>
      </div>
      <div className="small-flashcard">
        <span>O‘rganish</span>
        <strong>
          +1 so‘z <Star size={17} fill="currentColor" />
        </strong>
      </div>
      <div className="book-stack">
        <span />
        <span />
        <span />
      </div>
    </div>
  );
}
export function SetArtwork({ index }: { index: number }) {
  const themes = [
    ["apple", "pear"],
    ["house", "book"],
    ["sun", "tree"],
    ["book", "flower"],
    ["sun", "moon"],
    ["cherry", "flower"],
  ];
  const pair = themes[index % themes.length];
  return (
    <div className={`set-art theme-${index % 6}`} aria-hidden="true">
      <div className="art-circle" />
      <span className="art-star">✦</span>
      <img
        className="art-primary"
        src={`/illustrations/${pair[0]}.svg`}
        alt=""
      />
      <img
        className="art-secondary"
        src={`/illustrations/${pair[1]}.svg`}
        alt=""
      />
      <span className="art-dot" />
    </div>
  );
}
