function toRadians(deg) {
  return (deg * Math.PI) / 180;
}

function hasValidCoords(coords) {
  return (
    coords &&
    typeof coords.lat === 'number' &&
    typeof coords.lng === 'number' &&
    Number.isFinite(coords.lat) &&
    Number.isFinite(coords.lng)
  );
}

function haversineKm(lat1, lng1, lat2, lng2) {
  const R = 6371;
  const dLat = toRadians(lat2 - lat1);
  const dLng = toRadians(lng2 - lng1);
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRadians(lat1)) *
      Math.cos(toRadians(lat2)) *
      Math.sin(dLng / 2) *
      Math.sin(dLng / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return Math.round(R * c * 10) / 10;
}

function tokenizeLocation(text) {
  if (!text || typeof text !== 'string') return [];
  return text
    .toLowerCase()
    .replace(/[^a-z0-9\u0600-\u06ff\s]/g, ' ')
    .split(/\s+/)
    .filter((token) => token.length >= 2);
}

function locationsOverlap(locA, locB) {
  const tokensA = tokenizeLocation(locA);
  const tokensB = tokenizeLocation(locB);
  if (tokensA.length === 0 || tokensB.length === 0) return false;
  const setB = new Set(tokensB);
  return tokensA.some((t) => setB.has(t));
}

function matchNearbyMechanics(mechanics, requestLocation, requestCoords, radiusKm = 25) {
  const reqHasCoords = hasValidCoords(requestCoords);
  const effectiveRadius = Number(radiusKm) > 0 ? Number(radiusKm) : 25;

  const scored = mechanics.map((m) => {
    const mechHasCoords = hasValidCoords(m.coordinates);
    let distanceKm = null;
    if (reqHasCoords && mechHasCoords) {
      distanceKm = haversineKm(
        requestCoords.lat,
        requestCoords.lng,
        m.coordinates.lat,
        m.coordinates.lng
      );
    }
    const textMatched = locationsOverlap(requestLocation, m.location);
    const withinRadius = distanceKm !== null && distanceKm <= effectiveRadius;
    return {
      mechanic: m,
      distanceKm,
      textMatched,
      withinRadius,
      isNearbyMatch: withinRadius || textMatched
    };
  });

  let matched = scored.filter((item) => item.isNearbyMatch);
  let scope = 'nearby';

  if (matched.length === 0) {
    matched = scored;
    scope = 'all_online';
  }

  matched.sort((a, b) => {
    if (a.distanceKm !== null && b.distanceKm !== null) {
      return a.distanceKm - b.distanceKm;
    }
    if (a.distanceKm !== null) return -1;
    if (b.distanceKm !== null) return 1;
    if (a.textMatched !== b.textMatched) return a.textMatched ? -1 : 1;
    return (b.mechanic.averageRating || 0) - (a.mechanic.averageRating || 0);
  });

  return {
    scope,
    matches: matched
  };
}

module.exports = {
  hasValidCoords,
  haversineKm,
  locationsOverlap,
  matchNearbyMechanics
};
