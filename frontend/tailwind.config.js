/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: '#17365D',
        ink: '#24364B',
        mist: '#F5F8FC',
        line: '#E2EAF3',
        blue: '#2F72C4',
      },
      boxShadow: {
        soft: '0 8px 24px rgba(23, 54, 93, 0.07)',
      },
    },
  },
  plugins: [],
}
