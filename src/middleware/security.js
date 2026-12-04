const cors = require('cors');
const rateLimit = require('express-rate-limit');

function sanitizeValue(value) {
  if (typeof value === 'string') {
    return value.replace(/\0/g, '');
  }
  if (Array.isArray(value)) {
    return value.map(sanitizeValue);
  }
  if (value && typeof value === 'object') {
    const clean = {};
    for (const key of Object.keys(value)) {
      if (key.startsWith('$') || key.includes('.')) {
        continue;
      }
      clean[key] = sanitizeValue(value[key]);
    }
    return clean;
  }
  return value;
}

function sanitizeInput(req, res, next) {
  if (req.body && typeof req.body === 'object') {
    req.body = sanitizeValue(req.body);
  }
  if (req.query && typeof req.query === 'object') {
    req.query = sanitizeValue(req.query);
  }
  if (req.params && typeof req.params === 'object') {
    req.params = sanitizeValue(req.params);
  }
  next();
}

function createCorsMiddleware() {
  const raw = process.env.CORS_ORIGINS || 'http://localhost:3000,http://localhost:3001,http://localhost:5173';
  const allowlist = raw
    .split(',')
    .map((o) => o.trim())
    .filter(Boolean);

  return cors((req, callback) => {
    const origin = req.header('Origin');
    if (!origin || allowlist.includes('*') || allowlist.includes(origin)) {
      return callback(null, { origin: true, credentials: true });
    }
    try {
      const originHost = new URL(origin).host;
      const requestHost = req.header('X-Forwarded-Host') || req.header('Host');
      if (requestHost && originHost === requestHost) {
        return callback(null, { origin: true, credentials: true });
      }
    } catch (e) {}
    return callback(new Error('Origin not allowed by CORS policy'));
  });
}

const isTestMode = () => process.env.NODE_ENV === 'test' && process.env.ENABLE_RATE_LIMIT_TEST !== '1';

const apiLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 600,
  standardHeaders: true,
  legacyHeaders: false,
  skip: isTestMode,
  message: { message: 'Too many requests. Please try again later.' }
});

const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 60,
  standardHeaders: true,
  legacyHeaders: false,
  skip: isTestMode,
  message: { message: 'Too many authentication attempts. Please wait a few minutes.' }
});

module.exports = {
  sanitizeInput,
  createCorsMiddleware,
  apiLimiter,
  authLimiter
};
