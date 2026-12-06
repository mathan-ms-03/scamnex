import React from "react";
import Link from "next/link";

interface ScamnexLogoProps {
  size?: "sm" | "md" | "lg";
  href?: string;
  showTagline?: boolean;
}

export function ScamnexLogo({ size = "md", href = "/", showTagline = false }: ScamnexLogoProps) {
  const iconDim = size === "sm" ? 30 : size === "lg" ? 44 : 36;
  const textSize = size === "sm" ? "text-lg" : size === "lg" ? "text-2xl" : "text-xl";

  const content = (
    <span className="inline-flex items-center gap-2.5 select-none group">
      <svg
        width={iconDim}
        height={iconDim}
        viewBox="0 0 48 48"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        className="shrink-0 transition-transform duration-300 group-hover:scale-105"
      >
        <defs>
          <linearGradient id="scamnexShieldGrad" x1="6" y1="4" x2="42" y2="44" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#16D9F5" />
            <stop offset="55%" stopColor="#4F8CFF" />
            <stop offset="100%" stopColor="#20C997" />
          </linearGradient>
        </defs>
        {/* Outer Shield Frame */}
        <path
          d="M24 4L8 10.5V22.8C8 33.1 14.9 41.6 24 44.5C33.1 41.6 40 33.1 40 22.8V10.5L24 4Z"
          fill="#0B1728"
          stroke="url(#scamnexShieldGrad)"
          strokeWidth="2.4"
        />
        {/* Detection Lens Ring */}
        <circle cx="23" cy="23" r="8.2" stroke="#16D9F5" strokeWidth="2" />
        {/* Lens Handle / Digital Signal Beam */}
        <path d="M29.2 29.2L33.5 33.5" stroke="#16D9F5" strokeWidth="2.4" strokeLinecap="round" />
        {/* Inner Signal Pulse Nodes */}
        <circle cx="23" cy="23" r="2.6" fill="#20C997" />
        <path
          d="M17.5 18.5C19 17 21 16.2 23 16.2"
          stroke="#4F8CFF"
          strokeWidth="1.8"
          strokeLinecap="round"
        />
        <circle cx="34.5" cy="14.5" r="1.8" fill="#16D9F5" />
      </svg>
      <span className="flex flex-col leading-none">
        <span className={`${textSize} font-extrabold tracking-tight text-slate-900 dark:text-white`}>
          SCAM<span className="text-[#16D9F5]">NEX</span>
        </span>
        {showTagline && (
          <span className="text-[10px] font-medium tracking-widest uppercase text-slate-500 dark:text-slate-400 mt-1">
            Detect. Understand. Stay Protected.
          </span>
        )}
      </span>
    </span>
  );

  if (!href) return content;
  return <Link href={href}>{content}</Link>;
}
