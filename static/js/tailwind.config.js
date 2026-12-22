// Theme for the Tailwind Play CDN: Ontario Tech inspired navy and blue.
// Loaded right after the CDN script in templates/base.html.
window.tailwind = window.tailwind || {};
tailwind.config = {
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef6fd",
          100: "#d8ebfa",
          200: "#b3d7f4",
          300: "#7fbbea",
          400: "#3f98da",
          500: "#0077ca",
          600: "#0068b3",
          700: "#005594",
          800: "#003c71",
          900: "#002b52",
          950: "#001a33",
        },
        accent: {
          50: "#fdf1ec",
          100: "#fbdccf",
          400: "#ef7d52",
          500: "#e75d2a",
          600: "#c94a1c",
        },
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        display: ["Plus Jakarta Sans", "Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(0, 43, 82, 0.04), 0 4px 16px rgba(0, 43, 82, 0.06)",
        lift: "0 8px 30px rgba(0, 43, 82, 0.12)",
      },
    },
  },
};
