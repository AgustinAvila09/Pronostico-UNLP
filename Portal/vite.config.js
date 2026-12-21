import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    proxy: {
      '/api/v1/news': 'http://127.0.0.1:5001',
      '/api/v1/auth': 'http://127.0.0.1:5001',
      '/api/v1/cities': 'http://127.0.0.1:5001',
      '/api/v1/forecasts': 'http://127.0.0.1:5001',
      '/api/v1/users': 'http://127.0.0.1:5001',
      '/api/v1/settings': 'http://127.0.0.1:5001',
      '/api/forecasts/export': 'http://127.0.0.1:5001',
      '/media/news': 'http://127.0.0.1:5001',
    },
  },
})
