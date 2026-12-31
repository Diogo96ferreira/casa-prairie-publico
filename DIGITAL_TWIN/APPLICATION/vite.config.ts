import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwind from '@tailwindcss/vite'
export default defineConfig({ base: './', plugins: [react(), tailwind()], server: { port: 5210, proxy: { '/docs': 'http://127.0.0.1:5200', '/api': 'http://127.0.0.1:5200' } }, build: { target: 'es2022', chunkSizeWarningLimit: 2000 } })
