import { defineConfig } from 'vite'
export default defineConfig({
  root: '.',
  build: {
    outDir: 'dist',
    emptyOutDir: true,
    // Inline question figures (all under 16 KB) so they never load as separate requests.
    assetsInlineLimit: 16384,
    // The local JSON generator in admin.html is deliberately excluded from public builds.
  },
  server: {
    port: 3000,
    open: true
  }
})
