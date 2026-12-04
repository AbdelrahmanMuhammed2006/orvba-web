require('dotenv').config();
const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');
const Admin = require('../models/Admin');
const ServiceCategory = require('../models/ServiceCategory');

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
    const hashedPassword = await bcrypt.hash(process.env.ADMIN_PASSWORD || 'admin123', 10);
    await Admin.create({
      username: process.env.ADMIN_USERNAME || 'admin',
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
  getMongoUri,
  ensureCoreSeeds,
  DEFAULT_CATEGORIES
};
