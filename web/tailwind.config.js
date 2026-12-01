module.exports = {
  content: {
    relative: true,
    files: ["../src/ai/demo_html.py"],
  },
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
};
