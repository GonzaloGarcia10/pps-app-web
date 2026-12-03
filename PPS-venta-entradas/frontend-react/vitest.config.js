import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// Config exclusiva de tests (Vitest). No interfiere con vite.config.js
// (dev/build), que conserva su proxy hacia el backend en :8000.
export default defineConfig({
  plugins: [react()],
  esbuild: {
    jsx: 'automatic',
    jsxImportSource: 'react',
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test-setup.js'],
    include: ['src/**/*.test.{js,jsx}'],
  },
})
