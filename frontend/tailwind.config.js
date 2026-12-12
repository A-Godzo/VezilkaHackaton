/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: { 50: "#EEF5F1", 100: "#D6E7DE", 200: "#ADD0BD", 500: "#1F6B50", 600: "#165A42", 700: "#0F4733", 800: "#0A3526", 900: "#06241A" },
        ink: { DEFAULT: "#16231D", soft: "#4A5A52", faint: "#7B8A82" },
        paper: { DEFAULT: "#FFFFFF", tint: "#F6F8F6", line: "#E1E8E4" },
      },
      fontFamily: {
        sans: ['"Instrument Sans"', "system-ui", "sans-serif"],
        display: ['"Newsreader"', "Georgia", "serif"],
      },
      boxShadow: { card: "0 1px 2px rgba(15,71,51,.06), 0 4px 16px rgba(15,71,51,.04)" },
    },
  },
  plugins: [],
};
