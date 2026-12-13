import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// In development, forward /api calls to the Flask server (chat_api.py),
// so the browser sees one origin and we need no CORS setup.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:5000',
    },
  },
})
