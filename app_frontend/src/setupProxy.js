const { createProxyMiddleware } = require('http-proxy-middleware')

// Used by `npm start` (CRA dev server): forwards backend calls to FastAPI.
module.exports = function (app) {
  const target = `http://${process.env.BACKEND_HOST || 'localhost'}:${process.env.SERVICE_PORT || 8000}`
  app.use(['/api', '/health'], createProxyMiddleware({ target, changeOrigin: true }))
}
