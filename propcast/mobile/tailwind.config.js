/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{js,jsx,ts,tsx}", "./components/**/*.{js,jsx,ts,tsx}"],
  presets: [require("nativewind/preset")],
  theme: {
    extend: {
      colors: {
        base: {
          bg: "#0B0F14",
          surface: "#141A21",
          border: "#232B34",
          text: "#F4F6F8",
          muted: "#8A94A0",
        },
        over: "#33D17A",
        under: "#FF5C6A",
        accent: "#5B8CFF",
      },
    },
  },
  plugins: [],
};
