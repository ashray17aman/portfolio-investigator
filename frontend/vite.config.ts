import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import process from 'node:process';

const backend = `http://127.0.0.1:${process.env.PORTFOLIO_BACKEND_PORT || '8000'}`;
const proxy = { '/api': backend };

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
});
