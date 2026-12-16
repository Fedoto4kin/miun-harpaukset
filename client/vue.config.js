const { defineConfig } = require('@vue/cli-service')

// In docker-compose the Node container reaches Django as `web`.
// Host `npm run serve`: DEV_PROXY_TARGET=http://localhost:8000
const proxyTarget = process.env.DEV_PROXY_TARGET || 'http://web:8000'

module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    // Django ALLOWED_HOSTS has localhost, not the compose service name `web`.
    // changeOrigin alone would send Host: web → 400; pin Host to localhost.
    proxy: {
      '^/media': {
        target: proxyTarget,
        changeOrigin: true,
        headers: { Host: 'localhost' },
      },
      '^/static': {
        target: proxyTarget,
        changeOrigin: true,
        headers: { Host: 'localhost' },
      },
    },
  },
})
