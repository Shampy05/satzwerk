const token = (name) => `var(--${name})`;

module.exports = {
  future: {
    hoverOnlyWhenSupported: true,
  },
  content: {
    relative: true,
    files: ["../src/ai/demo_html.py"],
  },
  theme: {
    extend: {
      colors: Object.fromEntries(
        [
          "fir-ink",
          "fir-ink-deep",
          "on-fir-ink",
          "notebook-ink",
          "bark-ink",
          "lichen-grey",
          "placeholder-ink",
          "page-white",
          "margin-wash",
          "sage-paper",
          "leaf-wash",
          "rule-line",
          "stem-border",
          "ink-frame",
          "key-shadow",
          "paper-shadow",
          "focus-moss",
          "error-rose",
          "hint-amber-wash",
          "hint-amber-edge",
          "hint-amber-ink",
          "answer-green-wash",
          "answer-green-edge",
          "answer-green-ink",
          "alert-wash",
          "alert-edge",
          "alert-ink",
        ].map((name) => [name, token(name)]),
      ),
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
};
