/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          50: "#f6f7f9",
          100: "#eceef2",
          200: "#d5d9e2",
          300: "#b0b7c6",
          400: "#848fa6",
          500: "#65708a",
          600: "#505a72",
          700: "#41495d",
          800: "#383f50",
          900: "#0f1117",
          950: "#080a0f",
        },
        accent: {
          DEFAULT: "#6366f1",
          soft: "#a5b4fc",
        },
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        serif: ["Georgia", "ui-serif", "serif"],
      },
    },
  },
  plugins: [],
};