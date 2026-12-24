import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const local = {
  host: '127.0.0.1',
  port: 5173,
  strictPort: true,
  proxy: { '/api': 'http://127.0.0.1:8090' },
}

export default defineConfig({
  plugins: [vue()],
  server: local,
  preview: local,
})
