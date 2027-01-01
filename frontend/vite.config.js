import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // In development, forward /api calls to the FastAPI server so the
    // frontend can use relative URLs (same as in production on Vercel).
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})
