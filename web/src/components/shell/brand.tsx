type Surface = "dark" | "light";

const MARK: Record<Surface, [string, string]> = {
  dark: ["stroke-cyan", "stroke-teal"],
  light: ["stroke-navy", "stroke-ocean"],
};

export function BrandMark({ surface = "dark" }: { surface?: Surface }) {
  const [left, right] = MARK[surface];
  return (
    <svg viewBox="0 0 48 56" className="h-8 w-7 shrink-0" fill="none" strokeWidth="4" aria-hidden>
      <path d="M23 3 3 10v21c0 10 9 17 20 22M12 19h23M12 27h17M12 35h10" className={left} />
      <path d="m25 3 20 7v21c0 10-9 17-20 22M28 36l4 4 7-8" className={right} />
    </svg>
  );
}

export function Wordmark({ surface = "dark" }: { surface?: Surface }) {
  return (
    <span className="text-base font-semibold whitespace-nowrap">
      TraceWard <span className={surface === "dark" ? "text-teal" : "text-ocean"}>AI</span>
    </span>
  );
}
