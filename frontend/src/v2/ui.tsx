import { useEffect, useRef, useState } from "react";
import type { ReactNode, ButtonHTMLAttributes } from "react";
import {
  X,
  LoaderCircle,
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  BookOpen,
} from "lucide-react";
import { errorText, media } from "./api";
export function Button({
  children,
  variant = "primary",
  className = "",
  ...p
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: string }) {
  return (
    <button
      type="button"
      {...p}
      className={"button " + variant + " " + className}
    >
      {children}
    </button>
  );
}
export function ErrorBox({ error }: { error: unknown }) {
  return error ? (
    <div className="error-box" role="alert">
      <AlertCircle size={18} />
      <span>{errorText(error)}</span>
    </div>
  ) : null;
}
export function Loading() {
  return (
    <div className="loading" role="status">
      <LoaderCircle className="spin" />
      Yuklanmoqda…
    </div>
  );
}
export function Empty({
  title = "Hozircha ma’lumot yo‘q",
  text = "Boshqa filtr tanlang yoki keyinroq tekshiring.",
}: {
  title?: string;
  text?: string;
}) {
  return (
    <div className="empty-state">
      <BookOpen size={32} />
      <h3>{title}</h3>
      <p>{text}</p>
    </div>
  );
}
export function Art({
  src,
  alt = "",
  className = "",
}: {
  src?: string | null;
  alt?: string;
  className?: string;
}) {
  const [failed, setFailed] = useState(false);
  useEffect(() => setFailed(false), [src]);
  return src && !failed ? (
    <img
      className={className}
      src={media(src)}
      alt={alt}
      loading="lazy"
      onError={() => setFailed(true)}
    />
  ) : (
    <div className={"v2-art-fallback " + className}>
      <BookOpen size={36} />
      <span>Rasm hali qo‘shilmagan</span>
    </div>
  );
}
export function useAsync<T>(load: () => Promise<T>, deps: unknown[]) {
  const [data, setData] = useState<T | null>(null),
    [error, setError] = useState<unknown>(null),
    [loading, setLoading] = useState(true),
    [version, setVersion] = useState(0);
  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    setData(null);
    load()
      .then((d) => {
        if (active) setData(d);
      })
      .catch((e) => {
        if (active) setError(e);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [...deps, version]);
  return { data, error, loading, reload: () => setVersion((x) => x + 1) };
}
export function Pager({
  page,
  count,
  next,
  onChange,
}: {
  page: number;
  count: number;
  next: boolean;
  onChange: (p: number) => void;
}) {
  return (
    <div className="pager">
      <span>
        Jami {count} ta · {page}-sahifa
      </span>
      <div>
        <Button
          variant="secondary"
          aria-label="Oldingi sahifa"
          disabled={page <= 1}
          onClick={() => onChange(page - 1)}
        >
          <ArrowLeft size={17} />
        </Button>
        <Button
          variant="secondary"
          aria-label="Keyingi sahifa"
          disabled={!next}
          onClick={() => onChange(page + 1)}
        >
          <ArrowRight size={17} />
        </Button>
      </div>
    </div>
  );
}
export function Modal({
  title,
  children,
  onClose,
  wide = false,
}: {
  title: string;
  children: ReactNode;
  onClose: () => void;
  wide?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => {
    const previous = document.activeElement as HTMLElement;
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    ref.current?.focus();
    function key(e: KeyboardEvent) {
      if (e.key === "Escape") close.current();
      if (e.key === "Tab") {
        const nodes = [
          ...ref.current!.querySelectorAll<HTMLElement>(
            "button:not(:disabled),input:not(:disabled),select:not(:disabled),a[href],audio[controls]",
          ),
        ].filter((n) => n.offsetParent !== null);
        const first = nodes[0],
          last = nodes.at(-1);
        if (!first) return;
        if (
          e.shiftKey &&
          (document.activeElement === first ||
            document.activeElement === ref.current)
        ) {
          e.preventDefault();
          last?.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    }
    document.addEventListener("keydown", key);
    return () => {
      document.body.style.overflow = overflow;
      document.removeEventListener("keydown", key);
      previous?.focus();
    };
  }, []);
  return (
    <div
      className="modal-backdrop"
      onMouseDown={(e) => {
        if (e.currentTarget === e.target) onClose();
      }}
    >
      <div
        className={"modal " + (wide ? "wide" : "")}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        tabIndex={-1}
        ref={ref}
      >
        <div className="modal-heading">
          <h2>{title}</h2>
          <button className="icon-button" aria-label="Yopish" onClick={onClose}>
            <X />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
export function AudioPlayer({
  src,
  label = "American talaffuz",
  synthetic = false,
}: {
  src: string | null | undefined;
  label?: string;
  synthetic?: boolean;
}) {
  const ref = useRef<HTMLAudioElement>(null);
  const [error, setError] = useState(false);
  const [speed, setSpeed] = useState("1");
  useEffect(() => {
    setError(false);
    setSpeed("1");
  }, [src]);
  if (!src) return <p className="muted-small">Audio hali qo‘shilmagan.</p>;
  return (
    <div className="v2-audio">
      <div>
        <strong>{label}</strong>
        {synthetic && <small>Sun’iy ovoz</small>}
      </div>
      <audio
        key={src}
        ref={ref}
        controls
        preload="metadata"
        src={media(src)}
        onError={() => setError(true)}
        aria-label={label}
      />
      <label>
        Tezlik{" "}
        <select
          aria-label="Audio tezligi"
          value={speed}
          onChange={(e) => {
            setSpeed(e.target.value);
            if (ref.current) ref.current.playbackRate = Number(e.target.value);
          }}
        >
          <option value="0.75">0.75×</option>
          <option value="1">1×</option>
          <option value="1.25">1.25×</option>
        </select>
      </label>
      {!!error && (
        <p role="alert">Audio yuklanmadi. Fayl va ulanishni tekshiring.</p>
      )}
    </div>
  );
}
export function Translation({
  children,
  label = "O‘zbekcha tarjima",
}: {
  children: ReactNode;
  label?: string;
}) {
  return (
    <details className="v2-translation">
      <summary>{label}</summary>
      <div>{children}</div>
    </details>
  );
}
export function SectionTitle({
  eyebrow,
  title,
  text,
  action,
}: {
  eyebrow?: string;
  title: string;
  text?: string;
  action?: ReactNode;
}) {
  return (
    <section className="page-intro">
      <div>
        <span className="eyebrow">{eyebrow}</span>
        <h1>{title}</h1>
        {text && <p>{text}</p>}
      </div>
      {action}
    </section>
  );
}
