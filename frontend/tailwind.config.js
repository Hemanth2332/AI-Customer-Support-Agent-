/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#132238',
        mist: '#eef4f8',
        coral: '#ff7c5c',
        ember: '#ffb07a',
        sea: '#1d8f8a',
      },
      boxShadow: {
        panel: '0 20px 45px rgba(19, 34, 56, 0.12)',
      },
      backgroundImage: {
        'hero-glow':
          'radial-gradient(circle at top left, rgba(255, 124, 92, 0.28), transparent 35%), radial-gradient(circle at bottom right, rgba(29, 143, 138, 0.24), transparent 28%)',
      },
      fontFamily: {
        sans: ['"Segoe UI"', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
