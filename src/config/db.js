require('dotenv').config();
const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');
const Admin = require('../models/Admin');
const ServiceCategory = require('../models/ServiceCategory');

function validateProductionConfig() {
  if (process.env.NODE_ENV !== 'production') {
    return;
  }

  const required = ['MONGO_URI', 'JWT_SECRET', 'JWT_REFRESH_SECRET', 'ADMIN_PASSWORD', 'CORS_ORIGINS'];
  const missing = required.filter((key) => !process.env[key] || !process.env[key].trim());
  if (missing.length) {
    throw new Error(`Missing required production environment variable(s): ${missing.join(', ')}`);
  }

  if (process.env.JWT_SECRET.length < 32 || process.env.JWT_REFRESH_SECRET.length < 32) {
    throw new Error('Production JWT_SECRET and JWT_REFRESH_SECRET must each be at least 32 characters.');
  }
  if (process.env.ADMIN_PASSWORD.length < 12) {
    throw new Error('Production ADMIN_PASSWORD must be at least 12 characters.');
  }

  let mongoUrl;
  try {
    mongoUrl = new URL(process.env.MONGO_URI);
  } catch (error) {
    throw new Error('Production MONGO_URI must be a valid MongoDB connection string.');
  }
  if (!['mongodb:', 'mongodb+srv:'].includes(mongoUrl.protocol)) {
    throw new Error('Production MONGO_URI must use the mongodb or mongodb+srv protocol.');
  }
  if (['localhost', '127.0.0.1', '::1'].includes(mongoUrl.hostname)) {
    throw new Error('Production MONGO_URI must point to a managed or remote MongoDB deployment.');
  }

  const origins = process.env.CORS_ORIGINS.split(',').map((origin) => origin.trim()).filter(Boolean);
  if (!origins.length || origins.includes('*')) {
    throw new Error('Production CORS_ORIGINS must list explicit trusted HTTPS origins; wildcards are not allowed.');
  }
  for (const origin of origins) {
    let parsedOrigin;
    try {
      parsedOrigin = new URL(origin);
    } catch (error) {
      throw new Error('Each production CORS_ORIGINS entry must be a valid HTTPS origin.');
    }
    if (parsedOrigin.protocol !== 'https:' || parsedOrigin.origin !== origin) {
      throw new Error('Each production CORS_ORIGINS entry must be an HTTPS origin without a path.');
    }
  }
}

const DEFAULT_CATEGORIES = [
  {
    name: 'Battery & Electrical',
    slug: 'battery-electrical',
    description: 'Jump-starts, alternator checks, and battery replacement.',
    baseEstimate: 30,
    icon: 'fa-car-battery'
  },
  {
    name: 'Tire & Wheel Rescue',
    slug: 'tire-wheel',
    description: 'Flat tire change, puncture plug, and wheel torque check.',
    baseEstimate: 25,
    icon: 'fa-circle-dot'
  },
  {
    name: 'Engine & Diagnostics',
    slug: 'engine-diagnostics',
    description: 'OBD scanning, overheating, belt and starter repairs.',
    baseEstimate: 45,
    icon: 'fa-gears'
  },
  {
    name: 'Towing & Recovery',
    slug: 'towing-recovery',
    description: 'Flatbed towing and roadside vehicle extraction.',
    baseEstimate: 65,
    icon: 'fa-truck-pickup'
  },
  {
    name: 'Fuel & Lockout',
    slug: 'fuel-lockout',
    description: 'Emergency fuel delivery and non-destructive door unlock.',
    baseEstimate: 20,
    icon: 'fa-gas-pump'
  }
];

function getMongoUri() {
  return process.env.MONGO_URI || 'mongodb://127.0.0.1:27017/orvba_db';
}

async function ensureCoreSeeds() {
  const adminCount = await Admin.countDocuments();
  if (adminCount === 0) {
    const username = process.env.ADMIN_USERNAME;
    const password = process.env.ADMIN_PASSWORD;
    if (!username || !password || password.length < 12) {
      throw new Error('Set ADMIN_USERNAME and an ADMIN_PASSWORD of at least 12 characters before initializing the database.');
    }
    const hashedPassword = await bcrypt.hash(password, 10);
    await Admin.create({
      username,
      password: hashedPassword,
      name: 'Administrator'
    });
  }

  for (const cat of DEFAULT_CATEGORIES) {
    await ServiceCategory.updateOne(
      { slug: cat.slug },
      { $setOnInsert: cat },
      { upsert: true }
    );
  }
}

async function connectDB() {
  validateProductionConfig();
  if (mongoose.connection.readyState === 1) {
    await ensureCoreSeeds();
    return mongoose.connection;
  }
  await mongoose.connect(getMongoUri());
  await ensureCoreSeeds();
  return mongoose.connection;
}

module.exports = {
  connectDB,
  validateProductionConfig,
  getMongoUri,
  ensureCoreSeeds,
  DEFAULT_CATEGORIES
};
