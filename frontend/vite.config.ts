import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['icons/icon.svg'],
      manifest: {
        name: 'GRAMHEALTH AI',
        short_name: 'GRAMHEALTH',
        description: 'Multilingual, voice-first rural healthcare assistant',
        theme_color: '#1B5E20',
        background_color: '#E8F5E9',
        display: 'standalone',
        start_url: '/',
        icons: [
          {
            src: '/icons/icon.svg',
            sizes: 'any',
            type: 'image/svg+xml',
            purpose: 'any maskable',
          },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,svg,woff2}'],
        runtimeCaching: [
          // Public, non-PHI resources safe for low-bandwidth caching
          {
            urlPattern: ({ url }) =>
              url.pathname.startsWith('/api/v1/knowledge/library') ||
              url.pathname.startsWith('/api/v1/schemes') ||
              url.pathname === '/api/v1/facilities' ||
              url.pathname.startsWith('/api/v1/voice/capabilities') ||
              url.pathname.startsWith('/api/v1/voice/commands'),
            handler: 'StaleWhileRevalidate',
            options: {
              cacheName: 'public-health-resources-v1',
              expiration: { maxEntries: 60, maxAgeSeconds: 60 * 60 * 24 },
            },
          },
          // Never cache any PHI, auth, records, reports, appointments, notifications, or chat endpoints
          {
            urlPattern: ({ url }) => url.pathname.startsWith('/api/'),
            handler: 'NetworkOnly',
          },
        ],
      },
    }),
  ],
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom', 'react-router-dom'],
          i18n: ['i18next', 'react-i18next'],
          charts: ['recharts'],
          maps: ['leaflet'],
        },
      },
    },
  },
  server: {
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/health': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/tests/setup.ts',
    exclude: ['node_modules/**', 'e2e/**'],
  },
});
