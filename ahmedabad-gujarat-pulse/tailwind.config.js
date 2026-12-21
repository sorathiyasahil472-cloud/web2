/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        serif: ['Newsreader', 'Noto Sans Gujarati', 'Georgia', 'serif'],
        sans: ['Inter', 'Noto Sans Gujarati', 'system-ui', 'sans-serif'],
      },
      colors: {
        pulse: {
          red: '#C81E1E',
          redDark: '#991B1B',
          ink: '#111827',
          slate: '#1E293B',
          paper: '#FAF9F6',
          border: '#E5E7EB',
          muted: '#6B7280',
        },
      },
      keyframes: {
        ticker: {
          '0%': { transform: 'translateX(0%)' },
          '100%': { transform: 'translateX(-50%)' },
        },
      },
      animation: {
        ticker: 'ticker 38s linear infinite',
      },
    },
  },
  plugins: [],
};
