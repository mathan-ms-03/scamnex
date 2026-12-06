import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        scamnex: {
          navy: "#07111F",
          midnight: "#0B1728",
          elevated: "#102038",
          border: "#1A2E4B",
          cyan: "#16D9F5",
          blue: "#4F8CFF",
          green: "#20C997",
          amber: "#FFB84D",
          red: "#FF5263",
          lightBg: "#F5F8FC",
          lightSurface: "#FFFFFF",
        },
      },
      fontFamily: {
        sans: ["var(--font-jakarta)", "system-ui", "sans-serif"],
        mono: ["var(--font-jetbrains)", "monospace"],
      },
      boxShadow: {
        "scamnex-card": "0 8px 30px rgba(7, 17, 31, 0.25)",
        "scamnex-cyan": "0 0 24px rgba(22, 217, 245, 0.14)",
      },
    },
  },
  plugins: [],
};

export default config;
