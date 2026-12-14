// Flat config (ESLint 10). The advisor JS is script-global: functions and variables defined in one file are used in others.
const globals = require("globals");

module.exports = [
  { ignores: ["node_modules/**", "venv/**"] },
  {
    files: ["**/*.js"],
    languageOptions: {
      ecmaVersion: 2020,
      sourceType: "script",
      globals: {
        ...globals.browser,
        t: "readonly",
        currentLang: "readonly",
        formatDate: "readonly",
        showModal: "readonly",
        closeModal: "readonly",
        showToast: "readonly",
        showLoading: "readonly",
        hideLoading: "readonly",
      },
    },
    linterOptions: { reportUnusedDisableDirectives: "off" },
    rules: {
      "no-undef": "off",
      "no-unused-vars": ["warn", { vars: "local", varsIgnorePattern: "^_", argsIgnorePattern: "^_", caughtErrors: "none" }],
      "no-console": "error",
      "no-debugger": "error",
    },
  },
];
