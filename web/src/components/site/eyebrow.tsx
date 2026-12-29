interface EyebrowProps {
  size?: "hero" | "section";
  children: React.ReactNode;
}

export function Eyebrow({ size = "section", children }: EyebrowProps) {
  return (
    <p
      className={`mb-2 font-semibold text-ocean in-data-[surface=dark]:text-cyan ${size === "hero" ? "text-xl md:text-2xl" : "text-lg"}`}
    >
      {children}
    </p>
  );
}
