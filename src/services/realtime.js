const { Server } = require('socket.io');
const { verifyToken } = require('../middleware/auth');

const clients = new Set();
let io = null;

function initSocketServer(httpServer, corsOrigins) {
  io = new Server(httpServer, {
    cors: {
      origin: corsOrigins || '*',
      methods: ['GET', 'POST']
    }
  });

  io.use((socket, next) => {
    const token = socket.handshake.auth && socket.handshake.auth.token;
    if (!token) {
      return next(new Error('Authentication token required'));
    }
    try {
      const decoded = verifyToken(token);
      socket.auth = decoded;
      return next();
    } catch (err) {
      return next(new Error('Invalid token'));
    }
  });

  io.on('connection', (socket) => {
    const { id, role } = socket.auth;
    socket.join(`role:${role}`);
    socket.join(`${role}:${id}`);

    socket.on('request:join', (requestId) => {
      if (requestId) {
        socket.join(`request:${String(requestId)}`);
      }
    });

    socket.on('request:leave', (requestId) => {
      if (requestId) {
        socket.leave(`request:${String(requestId)}`);
      }
    });
  });

  return io;
}

function addClient(role, id, req, res) {
  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache');
  res.setHeader('Connection', 'keep-alive');
  res.flushHeaders && res.flushHeaders();

  const client = { role, id: String(id), res };
  clients.add(client);

  sendEvent(res, 'connected', { role, id: String(id), timestamp: Date.now() });

  const heartbeat = setInterval(() => {
    try {
      res.write(': ping\n\n');
    } catch (err) {
      clearInterval(heartbeat);
      clients.delete(client);
    }
  }, 25000);

  req.on('close', () => {
    clearInterval(heartbeat);
    clients.delete(client);
  });
}

function sendEvent(res, event, data) {
  try {
    res.write(`event: ${event}\n`);
    res.write(`data: ${JSON.stringify(data)}\n\n`);
  } catch (err) {
  }
}

function emitToUser(userId, event, data) {
  const target = String(userId);
  for (const client of clients) {
    if (client.role === 'user' && client.id === target) {
      sendEvent(client.res, event, data);
    }
  }
  if (io) {
    io.to(`user:${target}`).emit(event, data);
  }
}

function emitToAllUsers(event, data) {
  for (const client of clients) {
    if (client.role === 'user') {
      sendEvent(client.res, event, data);
    }
  }
  if (io) {
    io.to('role:user').emit(event, data);
  }
}

function emitToMechanic(mechanicId, event, data) {
  const target = String(mechanicId);
  for (const client of clients) {
    if (client.role === 'mechanic' && client.id === target) {
      sendEvent(client.res, event, data);
    }
  }
  if (io) {
    io.to(`mechanic:${target}`).emit(event, data);
  }
}

function emitToMechanics(mechanicIds, event, data) {
  const allowedSet =
    Array.isArray(mechanicIds) && mechanicIds.length > 0
      ? new Set(mechanicIds.map((id) => String(id)))
      : null;

  for (const client of clients) {
    if (client.role === 'mechanic') {
      if (!allowedSet || allowedSet.has(client.id)) {
        sendEvent(client.res, event, data);
      }
    }
  }

  if (io) {
    if (!allowedSet) {
      io.to('role:mechanic').emit(event, data);
    } else {
      for (const id of allowedSet) {
        io.to(`mechanic:${id}`).emit(event, data);
      }
    }
  }
}

function emitToAllMechanics(event, data) {
  for (const client of clients) {
    if (client.role === 'mechanic') {
      sendEvent(client.res, event, data);
    }
  }
  if (io) {
    io.to('role:mechanic').emit(event, data);
  }
}

function emitToAdmins(event, data) {
  for (const client of clients) {
    if (client.role === 'admin') {
      sendEvent(client.res, event, data);
    }
  }
  if (io) {
    io.to('role:admin').emit(event, data);
  }
}

function emitToRequestRoom(requestId, event, data) {
  if (io) {
    io.to(`request:${String(requestId)}`).emit(event, data);
  }
}

module.exports = {
  initSocketServer,
  addClient,
  emitToUser,
  emitToAllUsers,
  emitToMechanic,
  emitToMechanics,
  emitToAllMechanics,
  emitToAdmins,
  emitToRequestRoom
};
