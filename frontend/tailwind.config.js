/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        './src/**/*.{js,ts,jsx,tsx,mdx}',
    ],
    darkMode: 'class',
    theme: {
        extend: {
            colors: {
                brand: {
                    50: '#eef4ff',
                    100: '#d9e5ff',
                    200: '#bbd0ff',
                    300: '#8ab4ff',
                    400: '#528cff',
                    500: '#2b6bff',
                    600: '#0c4aff',
                    700: '#0038f5',
                    800: '#0030c6',
                    900: '#052d9c',
                    950: '#071c5f',
                },
                neon: {
                    blue: '#00d4ff',
                    purple: '#a855f7',
                    green: '#22c55e',
                    amber: '#f59e0b',
                    red: '#ef4444',
                    cyan: '#06b6d4',
                },
                surface: {
                    dark: '#0a0e1a',
                    card: '#111827',
                    elevated: '#1a2332',
                    border: '#1e293b',
                },
            },
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
                mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
            },
            animation: {
                'pulse-glow': 'pulse-glow 2s ease-in-out infinite',
                'slide-up': 'slide-up 0.3s ease-out',
                'fade-in': 'fade-in 0.4s ease-out',
                'scan-line': 'scan-line 3s linear infinite',
            },
            keyframes: {
                'pulse-glow': {
                    '0%, 100%': { boxShadow: '0 0 5px rgba(0, 212, 255, 0.3)' },
                    '50%': { boxShadow: '0 0 20px rgba(0, 212, 255, 0.6)' },
                },
                'slide-up': {
                    '0%': { transform: 'translateY(10px)', opacity: '0' },
                    '100%': { transform: 'translateY(0)', opacity: '1' },
                },
                'fade-in': {
                    '0%': { opacity: '0' },
                    '100%': { opacity: '1' },
                },
                'scan-line': {
                    '0%': { transform: 'translateY(-100%)' },
                    '100%': { transform: 'translateY(100%)' },
                },
            },
            boxShadow: {
                'neon': '0 0 10px rgba(0, 212, 255, 0.3), 0 0 30px rgba(0, 212, 255, 0.1)',
                'neon-strong': '0 0 15px rgba(0, 212, 255, 0.5), 0 0 45px rgba(0, 212, 255, 0.2)',
            },
        },
    },
    plugins: [],
};
