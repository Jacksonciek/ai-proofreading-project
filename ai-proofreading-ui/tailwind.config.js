/** @type {import('tailwindcss').Config} */
export default {
    content: [
      "./index.html",
      "./src/**/*.{vue,js,ts,jsx,tsx}",
    ],
    theme: {
      extend: {
        animation: {
          'pulse': 'pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite',
          'bounce': 'bounce 3s infinite',
        },
        backdropBlur: {
          xs: '2px',
        }
      },
    },
    plugins: [],
  }