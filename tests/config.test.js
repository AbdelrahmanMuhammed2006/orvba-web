const { test } = require('node:test');
const assert = require('node:assert/strict');
const { validateProductionConfig } = require('../src/config/db');
const { signToken } = require('../src/middleware/auth');
const { runSeed } = require('../src/db/seed');

const productionConfig = {
  NODE_ENV: 'production',
  MONGO_URI: 'mongodb+srv://user:password@cluster.example.mongodb.net/orvba',
  JWT_SECRET: 'a'.repeat(40),
  JWT_REFRESH_SECRET: 'b'.repeat(40),
  ADMIN_PASSWORD: 'a-secure-production-password',
  CORS_ORIGINS: 'https://orvba.example.com'
};

function withEnvironment(values, callback) {
  const previous = {};
  for (const key of Object.keys(values)) {
    previous[key] = process.env[key];
    if (values[key] === undefined) {
      delete process.env[key];
    } else {
      process.env[key] = values[key];
    }
  }
  try {
    callback();
  } finally {
    for (const key of Object.keys(values)) {
      if (previous[key] === undefined) {
        delete process.env[key];
      } else {
        process.env[key] = previous[key];
      }
    }
  }
}

async function withEnvironmentAsync(values, callback) {
  const previous = {};
  for (const key of Object.keys(values)) {
    previous[key] = process.env[key];
    if (values[key] === undefined) {
      delete process.env[key];
    } else {
      process.env[key] = values[key];
    }
  }
  try {
    await callback();
  } finally {
    for (const key of Object.keys(values)) {
      if (previous[key] === undefined) {
        delete process.env[key];
      } else {
        process.env[key] = previous[key];
      }
    }
  }
}

test('production configuration accepts managed MongoDB and explicit HTTPS origins', () => {
  withEnvironment(productionConfig, () => {
    assert.doesNotThrow(validateProductionConfig);
  });
});

test('production configuration rejects missing secrets and local databases', () => {
  withEnvironment({ ...productionConfig, JWT_SECRET: undefined }, () => {
    assert.throws(validateProductionConfig, /JWT_SECRET/);
  });

  withEnvironment({ ...productionConfig, MONGO_URI: 'mongodb://127.0.0.1:27017/orvba' }, () => {
    assert.throws(validateProductionConfig, /managed or remote MongoDB/);
  });
});

test('production configuration rejects weak admin passwords and unsafe CORS origins', () => {
  withEnvironment({ ...productionConfig, ADMIN_PASSWORD: 'admin123' }, () => {
    assert.throws(validateProductionConfig, /ADMIN_PASSWORD/);
  });

  withEnvironment({ ...productionConfig, CORS_ORIGINS: '*' }, () => {
    assert.throws(validateProductionConfig, /wildcards/);
  });

  withEnvironment({ ...productionConfig, CORS_ORIGINS: 'http://orvba.example.com' }, () => {
    assert.throws(validateProductionConfig, /HTTPS origin/);
  });
});

test('JWT signing does not fall back to the development key in production', () => {
  withEnvironment({ NODE_ENV: 'production', JWT_SECRET: undefined }, () => {
    assert.throws(() => signToken({ id: 'test' }), /JWT_SECRET/);
  });
});

test('demo seeding rejects production and requires configured local passwords', async () => {
  await withEnvironmentAsync({ NODE_ENV: 'production' }, async () => {
    await assert.rejects(runSeed(), /disabled in production/);
  });

  await withEnvironmentAsync({
    NODE_ENV: 'development',
    DEMO_USER_PASSWORD: undefined,
    DEMO_MECHANIC_PASSWORD: undefined
  }, async () => {
    await assert.rejects(runSeed(), /DEMO_USER_PASSWORD and DEMO_MECHANIC_PASSWORD/);
  });
});
