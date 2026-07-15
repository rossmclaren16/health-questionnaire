import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3453,
    proxy: {
      '/health': 'http://localhost:7865',
      '/process-questionnaire': 'http://localhost:7865',
      '/sections': 'http://localhost:7865',
      '/results': 'http://localhost:7865',
    },
  },
  envPrefix: 'VITE_',
});
