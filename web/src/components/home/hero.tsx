import { getImageProps } from "next/image";
import { ButtonLink } from "@/components/site/button-link";
import { Eyebrow } from "@/components/site/eyebrow";
import { ANALYZE_PATH, DEMO_PATH } from "@/components/site/links";
import desktopImage from "../../../public/hero-desktop.webp";
import mobileImage from "../../../public/hero-mobile.webp";

function HeroImage() {
  const alt = "Illustration of a security overview screen with sample figures";
  const desktop = getImageProps({ src: desktopImage, alt, sizes: "(min-width: 64rem) 110vw, 220vw" }).props;
  const mobile = getImageProps({
    src: mobileImage,
    alt,
    sizes: "100vw",
    loading: "eager",
    fetchPriority: "high",
  }).props;

  return (
    <picture>
      <source
        media="(min-width: 40rem)"
        srcSet={desktop.srcSet}
        sizes={desktop.sizes}
        width={desktop.width}
        height={desktop.height}
      />
      {/* eslint-disable-next-line jsx-a11y/alt-text */}
      <img
        {...mobile}
        className="absolute inset-x-0 bottom-0 -z-1 h-auto w-full object-cover object-right sm:max-lg:h-[88vw] sm:max-lg:mask-t-from-80% lg:h-full"
      />
    </picture>
  );
}

export function Hero() {
  return (
    <section data-surface="dark" className="relative isolate overflow-hidden bg-midnight text-white">
      <HeroImage />
      <div
        className="absolute inset-0 -z-1 hidden bg-linear-to-r from-midnight from-30% to-transparent to-55% lg:block"
        aria-hidden
      />
      <div className="site-container pt-12 pb-[80vw] sm:pt-16 lg:flex lg:min-h-[clamp(38.75rem,40.3vw,52rem)] lg:items-center lg:py-20">
        <div className="mx-auto max-w-xl animate-rise text-center lg:mx-0 lg:max-w-sm lg:text-left xl:max-w-xl">
          <Eyebrow size="hero">Security log analyst</Eyebrow>
          <h1 className="text-4xl font-bold text-balance md:text-5xl">From raw logs to clear action</h1>
          <p className="mt-4 text-lg text-pretty text-white/90 md:text-xl">
            Find the attacks in your server logs, see the lines that prove them and decide what happens next.
          </p>
          <div className="mt-8 flex flex-wrap justify-center gap-3 lg:justify-start">
            <ButtonLink href={DEMO_PATH} tone="white">
              Try live demo
            </ButtonLink>
            <ButtonLink href={ANALYZE_PATH} tone="outline">
              Analyze logs
            </ButtonLink>
          </div>
        </div>
      </div>
    </section>
  );
}
