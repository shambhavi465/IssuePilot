/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  darkMode: "class",
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
      },
      colors: {
        stone: {
          50:  "#fafaf9",
          100: "#f5f5f4",
          200: "#e7e5e4",
          300: "#d6d3d1",
          400: "#a8a29e",
          500: "#78716c",
          600: "#57534e",
          700: "#44403c",
          800: "#292524",
          900: "#1c1917",
          950: "#0f0e0d",
        },
        ink: {
          50:  "#eef2f7",
          100: "#d8e2ef",
          400: "#6e90b4",
          500: "#3d5a80",
          600: "#2e4a6a",
          700: "#213a55",
          800: "#162840",
          900: "#0d1c2f",
        },
      },
    },
  },
  plugins: [],
}
