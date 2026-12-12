import { RoomId } from '../types';

export interface Box2D {
  minX: number;
  maxX: number;
  minZ: number;
  maxZ: number;
}

export interface PoolRect extends Box2D {
  id: 'impluvium' | 'frigidarium' | 'tepidarium' | 'caldarium_west' | 'caldarium_east';
  roomId: RoomId;
  name: string;
  floorY: number;
  waterY: number;
  stepSide: 'north' | 'south' | 'east' | 'west' | 'all';
  targetTemp: number;
  deepEnoughToDrown: boolean;
  /** Optional circular basin geometry (used by Aquae Sulis's Circular Bath / Frigidarium!) */
  circle?: { cx: number; cz: number; radius: number };
  /** Authentic Aquae Sulis mineral water palette preset */
  waterStyle: 'great_bath_emerald' | 'circular_aqua' | 'lucas_warm' | 'caldarium_steam';
}

export interface DoorSpec {
  id: string;
  label: string;
  x: number;
  y: number;
  z: number;
  rotY: number; // 0 = spans X facing +Z, Math.PI/2 = spans Z facing +X
  width: number;
  isServiceDoor: boolean;
  barrable: boolean;
  isEntranceGate?: boolean;
}

export interface WalkZone extends Box2D {
  roomId: RoomId;
  baseY: number;
  /** Optional smooth ramp/stair interpolation along X or Z */
  ramp?: {
    axis: 'x' | 'z';
    fromCoord: number;
    toCoord: number;
    fromY: number;
    toY: number;
  };
}

export const UPPER_Y = 0.0;
export const SUB_Y = -4.0;

/**
 * Historically accurate Bath Roman Baths (Aquae Sulis, c. 3rd–4th c. AD) spatial layout (meters).
 * Matches our 6 Blender 4.0 .glb architectural wings down to exact door & step coordinates:
 *  - Great Bath Basilica Hall ('atrium'):       X [-14.0, +14.0], Z [-8.8, +8.8] (+ 6 exedrae to Z ±11.0)
 *  - Sacred Spring Enclosure ('sacred_spring'): X [-17.5, -5.2],  Z [-24.0, -12.0] (+ NW connector)
 *  - Temple of Sulis Precinct ('temple_precinct'): X [-24.0, +8.0], Z [-40.0, -23.8]
 *  - Circular Bath ('frigidarium', West):       X [-24.4, -14.0], Z [-5.6, +5.6]
 *  - West Caldarium & Laconicum ('caldarium'):  X [-41.2, -24.4], Z [-6.2, +8.6]
 *  - East Baths & Lucas Bath ('tepidarium'):    X [+14.0, +30.2], Z [-9.0, +6.6]
 *  - Subterranean Hypocaust & Praefurnium:      X [-35.2, -24.4], Z [-5.8, +5.8], Y = -4.0
 *  - 3 Hidden Staff Tunnels & the Roman Great Drain Culvert connecting East Baths, Great Bath & Caldarium to Praefurnium!
 */
export const ROOM_BOUNDS: Record<Exclude<RoomId, 'tunnel'>, Box2D & { yMin: number; yMax: number; label: string }> = {
  atrium: {
    minX: -14.0,
    maxX: 14.0,
    minZ: -11.2,
    maxZ: 11.2,
    yMin: -1.6,
    yMax: 14.5,
    label: 'The Great Bath Basilica Hall',
  },
  sacred_spring: {
    minX: -17.8,
    maxX: -5.0,
    minZ: -24.0,
    maxZ: -11.8,
    yMin: -1.9,
    yMax: 10.0,
    label: 'The Sacred Spring (King\'s Spring)',
  },
  temple_precinct: {
    minX: -24.2,
    maxX: 8.2,
    minZ: -40.0,
    maxZ: -23.8,
    yMin: -0.5,
    yMax: 14.0,
    label: 'Temple Precinct of Sulis Minerva',
  },
  frigidarium: {
    minX: -24.4,
    maxX: -14.0,
    minZ: -5.6,
    maxZ: 5.6,
    yMin: -1.5,
    yMax: 11.0,
    label: 'Circular Bath (Frigidarium)',
  },
  tepidarium: {
    minX: 14.0,
    maxX: 30.2,
    minZ: -9.0,
    maxZ: 6.6,
    yMin: -1.4,
    yMax: 12.0,
    label: 'East Baths & Lucas Bath',
  },
  caldarium: {
    minX: -41.4,
    maxX: -24.4,
    minZ: -6.2,
    maxZ: 8.8,
    yMin: -1.4,
    yMax: 11.5,
    label: 'West Caldarium & Laconicum',
  },
  praefurnium: {
    minX: -35.2,
    maxX: -24.4,
    minZ: -5.8,
    maxZ: 5.8,
    yMin: -4.4,
    yMax: -1.3,
    label: 'West Hypocaust & Praefurnium',
  },
};

export const POOLS: PoolRect[] = [
  {
    id: 'impluvium',
    roomId: 'atrium',
    name: 'The Great Bath (Mendip Lead Basin)',
    minX: -10.0,
    maxX: 10.0,
    minZ: -4.9,
    maxZ: 4.9,
    floorY: -1.35,
    waterY: -0.18,
    stepSide: 'all',
    targetTemp: 38,
    deepEnoughToDrown: true,
    waterStyle: 'great_bath_emerald',
  },
  {
    id: 'frigidarium',
    roomId: 'frigidarium',
    name: 'Circular Cold Plunge',
    minX: -22.55,
    maxX: -15.85,
    minZ: -3.35,
    maxZ: 3.35,
    floorY: -1.20,
    waterY: -0.16,
    stepSide: 'east',
    targetTemp: 15,
    deepEnoughToDrown: true,
    circle: { cx: -19.2, cz: 0.0, radius: 3.35 },
    waterStyle: 'circular_aqua',
  },
  {
    id: 'tepidarium',
    roomId: 'tepidarium',
    name: 'The Lucas Bath (East Warm Pool)',
    minX: 17.6,
    maxX: 23.2,
    minZ: -3.8,
    maxZ: 3.8,
    floorY: -0.90,
    waterY: -0.16,
    stepSide: 'west',
    targetTemp: 34,
    deepEnoughToDrown: false,
    waterStyle: 'lucas_warm',
  },
  {
    id: 'caldarium_west',
    roomId: 'caldarium',
    name: 'West Caldarium Hot Plunge',
    minX: -34.2,
    maxX: -29.8,
    minZ: -5.2,
    maxZ: -1.2,
    floorY: -1.0,
    waterY: -0.16,
    stepSide: 'east',
    targetTemp: 44,
    deepEnoughToDrown: true,
    waterStyle: 'caldarium_steam',
  },
  {
    id: 'caldarium_east',
    roomId: 'caldarium',
    name: 'Apsidal Caldarium Steam Basin',
    minX: -31.4,
    maxX: -26.6,
    minZ: 2.2,
    maxZ: 6.2,
    floorY: -1.0,
    waterY: -0.16,
    stepSide: 'north',
    targetTemp: 45,
    deepEnoughToDrown: true,
    waterStyle: 'caldarium_steam',
  },
];

export const DOORS: DoorSpec[] = [
  {
    id: 'door_caldarium',
    label: 'West Caldarium Steam Door',
    x: -24.4,
    y: 0.0,
    z: 0.0,
    rotY: Math.PI / 2,
    width: 1.62,
    isServiceDoor: false,
    barrable: true,
  },
  {
    id: 'door_staff_atrium',
    label: 'Great Bath South-West Service Door',
    x: -12.8,
    y: 0.0,
    z: 8.8,
    rotY: 0,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_staff_caldarium',
    label: 'Caldarium Hypocaust Passage',
    x: -26.0,
    y: 0.0,
    z: -6.2,
    rotY: 0,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_staff_tepidarium',
    label: 'East Baths Great Drain Service Door',
    x: 15.8,
    y: 0.0,
    z: 6.6,
    rotY: 0,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_entrance',
    label: 'Aquae Sulis Precinct Archway',
    x: 7.8,
    y: 0.0,
    z: -32.0,
    rotY: Math.PI / 2,
    width: 1.62,
    isServiceDoor: false,
    barrable: false,
    isEntranceGate: true,
  },
];

/** Gaius's raised Bath-stone Architect Dais in the Great Bath South-Central Exedra */
export const GAIUS_DAIS: Box2D & { topY: number } = {
  minX: -2.55,
  maxX: 2.55,
  minZ: 8.85,
  maxZ: 10.95,
  topY: 0.30,
};

/**
 * Walkable zones covering the entire multi-level Aquae Sulis complex:
 * Great Bath + 6 Exedrae, Sacred Spring Viewing Gallery, Temple Precinct + walkable Temple stairs & podium,
 * Circular Bath, West Caldarium + South Apse + Domed Laconicum, East Baths (Lucas Bath) + North & East Apses,
 * Subterranean Hypocaust & Praefurnium, and 3 Great Drain subterranean service stair tunnels!
 */
export const WALK_ZONES: WalkZone[] = [
  // === 1. GREAT BATH BASILICA HALL & 6 EXEDRAE ===
  { roomId: 'atrium', minX: -13.65, maxX: 13.65, minZ: -8.45, maxZ: 8.45, baseY: UPPER_Y },
  // North & South Central Rectangular Exedrae
  { roomId: 'atrium', minX: -2.4, maxX: 2.4, minZ: -10.7, maxZ: -8.3, baseY: UPPER_Y },
  { roomId: 'atrium', minX: -2.4, maxX: 2.4, minZ: 8.3, maxZ: 10.7, baseY: UPPER_Y },
  // 4 Semicircular Apsidal Exedrae (inset slightly from curved stone stibadium benches)
  { roomId: 'atrium', minX: -9.2, maxX: -6.0, minZ: -10.2, maxZ: -8.3, baseY: UPPER_Y },
  { roomId: 'atrium', minX: 6.0, maxX: 9.2, minZ: -10.2, maxZ: -8.3, baseY: UPPER_Y },
  { roomId: 'atrium', minX: -9.2, maxX: -6.0, minZ: 8.3, maxZ: 10.2, baseY: UPPER_Y },
  { roomId: 'atrium', minX: 6.0, maxX: 9.2, minZ: 8.3, maxZ: 10.2, baseY: UPPER_Y },

  // === 2. NW CORRIDOR & SACRED SPRING VIEWING AMBULATORIES ===
  // NW Portal passage out of Great Bath (X = -12.0, Z = -8.8) -> Sacred Spring South Gallery
  { roomId: 'sacred_spring', minX: -13.45, maxX: -10.7, minZ: -12.4, maxZ: -8.3, baseY: UPPER_Y },
  // Sacred Spring South viewing gallery (walks right alongside the arched viewing windows!)
  { roomId: 'sacred_spring', minX: -17.2, maxX: -5.5, minZ: -14.75, maxZ: -12.3, baseY: UPPER_Y },
  // Sacred Spring East viewing gallery (passes the arched Spring Overflow culvert!)
  { roomId: 'sacred_spring', minX: -7.65, maxX: -5.45, minZ: -24.1, maxZ: -12.3, baseY: UPPER_Y },
  // Sacred Spring North viewing portico opening into the Temple Precinct Courtyard
  { roomId: 'sacred_spring', minX: -17.2, maxX: -5.45, minZ: -24.2, maxZ: -22.5, baseY: UPPER_Y },

  // === 3. TEMPLE OF SULIS MINERVA & PRECINCT COURTYARD ===
  // Open flagstone courtyard (East of Temple stairs, plus North & South aisles around Temple podium)
  { roomId: 'temple_precinct', minX: -12.15, maxX: 7.4, minZ: -39.2, maxZ: -24.1, baseY: UPPER_Y },
  { roomId: 'temple_precinct', minX: -23.4, maxX: -12.0, minZ: -39.2, maxZ: -36.5, baseY: UPPER_Y },
  { roomId: 'temple_precinct', minX: -23.4, maxX: -12.0, minZ: -27.4, maxZ: -24.4, baseY: UPPER_Y },
  // Walkable broad Bath-stone Temple Front Steps ascending West from X=-12.2 (Y=0) to X=-14.6 (Y=2.0m)!
  {
    roomId: 'temple_precinct',
    minX: -14.7,
    maxX: -12.1,
    minZ: -35.4,
    maxZ: -28.6,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: -12.2, toCoord: -14.6, fromY: UPPER_Y, toY: 2.0 },
  },
  // Temple of Sulis Minerva Raised Portico Platform & Open Cella Entrance (Y = 2.0m!)
  { roomId: 'temple_precinct', minX: -17.5, maxX: -14.55, minZ: -35.2, maxZ: -28.8, baseY: 2.0 },
  { roomId: 'temple_precinct', minX: -19.5, maxX: -17.3, minZ: -33.0, maxZ: -31.0, baseY: 2.0 },

  // === 4. CIRCULAR BATH (FRIGIDARIUM, WEST OF GREAT BATH) ===
  { roomId: 'frigidarium', minX: -23.95, maxX: -14.35, minZ: -5.2, maxZ: 5.2, baseY: UPPER_Y },
  // Open Grand West Archway between Great Bath <-> Circular Bath
  { roomId: 'frigidarium', minX: -14.6, maxX: -13.4, minZ: -1.45, maxZ: 1.45, baseY: UPPER_Y },

  // === 5. WEST CALDARIUM & CIRCULAR DOMED LACONICUM ===
  // Barrable Steam Door threshold (gated by door_caldarium at X = -24.4, Z = 0.0!)
  { roomId: 'caldarium', minX: -24.9, maxX: -23.9, minZ: -0.75, maxZ: 0.75, baseY: UPPER_Y },
  // Main West Caldarium hall
  { roomId: 'caldarium', minX: -35.2, maxX: -24.75, minZ: -5.85, maxZ: 5.85, baseY: UPPER_Y },
  // South Apsidal Hot-Plunge Basin extension
  { roomId: 'caldarium', minX: -31.1, maxX: -26.9, minZ: 5.5, maxZ: 7.9, baseY: -1.0 },
  // Open archway from Caldarium West wall -> Circular Domed Laconicum
  { roomId: 'caldarium', minX: -36.2, maxX: -35.0, minZ: 0.7, maxZ: 2.9, baseY: UPPER_Y },
  // Circular Domed Laconicum floor (centered at -38.4, +1.8, inset from curved sweating bench)
  { roomId: 'caldarium', minX: -40.4, maxX: -36.1, minZ: -0.2, maxZ: 3.8, baseY: UPPER_Y },

  // === 6. EAST BATHS & LUCAS BATH ===
  // Open Grand East Archway between Great Bath <-> East Baths
  { roomId: 'tepidarium', minX: 13.4, maxX: 14.6, minZ: -1.45, maxZ: 1.45, baseY: UPPER_Y },
  // Main Lucas Bath Hall
  { roomId: 'tepidarium', minX: 14.35, maxX: 27.25, minZ: -6.2, maxZ: 6.2, baseY: UPPER_Y },
  // North Semicircular Bath Alcove
  { roomId: 'tepidarium', minX: 18.6, maxX: 22.2, minZ: -8.1, maxZ: -6.0, baseY: UPPER_Y },
  // East Semicircular Lounging Apse
  { roomId: 'tepidarium', minX: 27.0, maxX: 29.3, minZ: -2.0, maxZ: 2.0, baseY: UPPER_Y },

  // === 7. SUBTERRANEAN WEST HYPOCAUST & PRAEFURNIUM (Y = -4.0) ===
  { roomId: 'praefurnium', minX: -34.7, maxX: -24.75, minZ: -5.45, maxZ: 5.45, baseY: SUB_Y },

  // === 8. TUNNEL A: Great Bath SW Door (-12.8, +8.8) -> Ramp West -> Praefurnium SE ===
  { roomId: 'tunnel', minX: -13.6, maxX: -12.0, minZ: 8.3, maxZ: 11.4, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: -21.9,
    maxX: -13.5,
    minZ: 9.95,
    maxZ: 11.45,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: -13.8, toCoord: -21.8, fromY: UPPER_Y, toY: SUB_Y },
  },
  { roomId: 'tunnel', minX: -26.55, maxX: -21.6, minZ: 9.95, maxZ: 11.45, baseY: SUB_Y },
  { roomId: 'tunnel', minX: -26.55, maxX: -25.05, minZ: 5.3, maxZ: 13.6, baseY: SUB_Y },

  // === 9. TUNNEL B: East Baths South Door (+15.8, +6.6) -> ROMAN GREAT DRAIN (Z = +12.9) -> Praefurnium SE ===
  { roomId: 'tunnel', minX: 15.0, maxX: 16.55, minZ: 6.1, maxZ: 13.6, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: 6.7,
    maxX: 15.1,
    minZ: 12.15,
    maxZ: 13.65,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: 14.8, toCoord: 6.8, fromY: UPPER_Y, toY: SUB_Y },
  },
  // Vaulted Roman Great Drain culvert running West beneath the Great Bath's South Terrace!
  { roomId: 'tunnel', minX: -26.55, maxX: 7.0, minZ: 12.15, maxZ: 13.65, baseY: SUB_Y },

  // === 10. TUNNEL C: Caldarium North Door (-26.0, -6.2) -> Ramp West -> Praefurnium NW ===
  { roomId: 'tunnel', minX: -26.8, maxX: -25.2, minZ: -8.25, maxZ: -5.8, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: -33.2,
    maxX: -26.7,
    minZ: -8.25,
    maxZ: -6.75,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: -27.0, toCoord: -33.0, fromY: UPPER_Y, toY: SUB_Y },
  },
  { roomId: 'tunnel', minX: -34.55, maxX: -33.0, minZ: -8.25, maxZ: -5.3, baseY: SUB_Y },
];

export interface CircleCollider {
  x: number;
  z: number;
  r: number;
  yMin: number;
  yMax: number;
}

/** Structural piers, Temple columns, Tholos columns & Altar colliders matching our Blender .glb models! */
export const COLUMN_POSITIONS: Array<[number, number]> = [
  // Great Bath 16 stepped masonry piers (6 North, 6 South, 4 intermediate East/West end piers)
  [-10.0, -5.15],
  [-6.0, -5.15],
  [-2.0, -5.15],
  [2.0, -5.15],
  [6.0, -5.15],
  [10.0, -5.15],
  [-10.0, 5.15],
  [-6.0, 5.15],
  [-2.0, 5.15],
  [2.0, 5.15],
  [6.0, 5.15],
  [10.0, 5.15],
  [-10.0, -1.75],
  [-10.0, 1.75],
  [10.0, -1.75],
  [10.0, 1.75],
  // Great Bath North Central Drinking Pedestal
  [0.0, -5.15],
  // Temple Precinct Sacrificial Altar & Tholos center
  [-7.2, -32.0],
  [1.5, -32.0],
];

/** East Baths (Lucas Bath) Campanian Oil & Strigil Grooming Alcoves */
export const OIL_ALCOVES = [
  { id: 'alcove_oil_1', x: 24.4, z: -5.2, rotY: 0, benchX: 24.4, benchZ: -4.2 },
  { id: 'alcove_oil_2', x: 26.6, z: 0.0, rotY: -Math.PI / 2, benchX: 25.6, benchZ: 0.0 },
  { id: 'alcove_oil_3', x: 24.4, z: 5.2, rotY: Math.PI, benchX: 24.4, benchZ: 4.2 },
];

/**
 * Apodyterium Wooden Changing Cubby Racks inside the Great Bath North-Central Rectangular Exedra
 * (inspired by Charles E. Davis's 1884 discovery of timber clothes-rail slots in that exact exedra!)
 */
export const CUBBY_RACKS = [
  { index: 0, x: -1.7, z: -10.35, rotY: 0 },
  { index: 1, x: 0.0, z: -10.35, rotY: 0 },
  { index: 2, x: 1.7, z: -10.35, rotY: 0 },
];

export function isInsidePool2D(p: PoolRect, x: number, z: number): boolean {
  if (p.circle) {
    return Math.hypot(x - p.circle.cx, z - p.circle.cz) <= p.circle.radius;
  }
  return x >= p.minX && x <= p.maxX && z >= p.minZ && z <= p.maxZ;
}

export function evaluateZoneFloorY(zone: WalkZone, x: number, z: number): number {
  let y = zone.baseY;
  if (zone.ramp) {
    const r = zone.ramp;
    const coord = r.axis === 'z' ? z : x;
    const t = Math.min(1, Math.max(0, (coord - r.fromCoord) / (r.toCoord - r.fromCoord)));
    y = r.fromY + (r.toY - r.fromY) * t;
  }

  // Gaius raised Bath-stone dais inside Great Bath South-Central exedra
  if (zone.roomId === 'atrium' && y > -0.5) {
    if (x >= GAIUS_DAIS.minX && x <= GAIUS_DAIS.maxX && z >= GAIUS_DAIS.minZ && z <= GAIUS_DAIS.maxZ) {
      return GAIUS_DAIS.topY;
    }
  }

  // Sunken thermal pools on the upper Roman pavement level
  if (y > -0.5 && y < 0.5) {
    for (const p of POOLS) {
      if (!isInsidePool2D(p, x, z)) continue;

      if (p.circle) {
        const dist = Math.hypot(x - p.circle.cx, z - p.circle.cz);
        const edgeDist = p.circle.radius - dist;
        const margin = 1.05;
        const depthFrac = Math.min(1.0, Math.max(0.22, edgeDist / margin));
        return p.floorY * depthFrac;
      }

      if (p.stepSide === 'all') {
        // Great Bath: 6 continuous Bath-stone steps descending on ALL four sides!
        const edgeDist = Math.min(x - p.minX, p.maxX - x, z - p.minZ, p.maxZ - z);
        const margin = 1.32;
        const depthFrac = Math.min(1.0, Math.max(0.18, edgeDist / margin));
        return p.floorY * depthFrac;
      }

      const margin = 0.95;
      let depthFrac = 1.0;
      if (p.stepSide === 'south' && z > p.maxZ - margin) {
        depthFrac = Math.max(0.25, (p.maxZ - z) / margin);
      } else if (p.stepSide === 'north' && z < p.minZ + margin) {
        depthFrac = Math.max(0.25, (z - p.minZ) / margin);
      } else if (p.stepSide === 'east' && x > p.maxX - margin) {
        depthFrac = Math.max(0.25, (p.maxX - x) / margin);
      } else if (p.stepSide === 'west' && x < p.minX + margin) {
        depthFrac = Math.max(0.25, (x - p.minX) / margin);
      }
      return p.floorY * depthFrac;
    }
  }
  return y;
}

export function findWalkableFloor(
  x: number,
  z: number,
  currentY: number
): { valid: boolean; y: number; roomId: RoomId } {
  let bestY = currentY;
  let bestRoom: RoomId = 'atrium';
  let bestDiff = Infinity;
  let found = false;

  for (const zone of WALK_ZONES) {
    if (x >= zone.minX && x <= zone.maxX && z >= zone.minZ && z <= zone.maxZ) {
      const zy = evaluateZoneFloorY(zone, x, z);
      const diff = Math.abs(zy - currentY);
      // Smooth floor, pool step, temple stair & subterranean ramp transitions without snapping across floors!
      if (diff < 1.55 && diff < bestDiff) {
        bestDiff = diff;
        bestY = zy;
        bestRoom = zone.roomId;
        found = true;
      }
    }
  }
  return { valid: found, y: bestY, roomId: bestRoom };
}

export function getRoomAt(x: number, y: number, z: number): RoomId {
  if (y < -1.7) {
    const p = ROOM_BOUNDS.praefurnium;
    if (x >= p.minX && x <= p.maxX && z >= p.minZ && z <= p.maxZ) return 'praefurnium';
    return 'tunnel';
  }
  if (z <= -23.8) return 'temple_precinct';
  if (z <= -11.6 && x <= -4.5 && x >= -18.2) return 'sacred_spring';
  if (x >= -14.0 && x <= 14.0 && z >= -11.6 && z <= 11.4) return 'atrium';
  if (x < -14.0 && x >= -24.4 && z >= -5.8 && z <= 5.8) return 'frigidarium';
  if (x < -24.4 && z >= -6.4 && z <= 9.2) return 'caldarium';
  if (x > 14.0 && z >= -9.2 && z <= 6.8) return 'tepidarium';
  return 'tunnel';
}

export function getPoolAt(x: number, y: number, z: number): PoolRect | null {
  if (y < -1.7) return null;
  for (const p of POOLS) {
    if (isInsidePool2D(p, x, z)) return p;
  }
  return null;
}
