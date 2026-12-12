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
  stepSide: 'north' | 'south' | 'east' | 'west';
  targetTemp: number;
  deepEnoughToDrown: boolean;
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
  /** Optional smooth ramp interpolation between startZ/endZ or startX/endX */
  ramp?: {
    axis: 'x' | 'z';
    fromCoord: number;
    toCoord: number;
    fromY: number;
    toY: number;
  };
}

export const UPPER_Y = 0.0;
export const SUB_Y = -3.8;

/**
 * Multi-level connected Roman bath complex layout (meters).
 * - Atrium & Apodyterium: X [-9, +9], Z [-5, +11]
 * - Frigidarium (West):   X [-21, -9], Z [-5, +5]
 * - Tepidarium (East):    X [+9, +21], Z [-5, +5]
 * - Caldarium (North):    X [-7.2, +7.2], Z [-17.5, -5]
 * - Praefurnium (Below):  X [-6.5, +6.5], Z [-16.8, -8.5], Y = -3.8
 * - 3 Hidden Staff Tunnels descending from Atrium NW, Tepidarium NE, and Caldarium NE into Praefurnium
 */
export const ROOM_BOUNDS: Record<Exclude<RoomId, 'tunnel'>, Box2D & { yMin: number; yMax: number; label: string }> = {
  atrium: { minX: -9.0, maxX: 9.0, minZ: -5.0, maxZ: 11.0, yMin: -1.3, yMax: 7.5, label: 'Grand Atrium & Apodyterium' },
  frigidarium: { minX: -21.0, maxX: -9.0, minZ: -5.0, maxZ: 5.0, yMin: -1.5, yMax: 7.0, label: 'Frigidarium (Cold Plunge)' },
  tepidarium: { minX: 9.0, maxX: 21.0, minZ: -5.0, maxZ: 5.0, yMin: -1.3, yMax: 7.0, label: 'Tepidarium (Warm Lounge)' },
  caldarium: { minX: -7.2, maxX: 7.2, minZ: -17.5, maxZ: -5.0, yMin: -1.4, yMax: 7.0, label: 'Caldarium (Steam Chamber)' },
  praefurnium: { minX: -6.5, maxX: 6.5, minZ: -16.8, maxZ: -8.5, yMin: -4.2, yMax: -1.1, label: 'Praefurnium & Hypocaust' },
};

export const POOLS: PoolRect[] = [
  {
    id: 'impluvium',
    roomId: 'atrium',
    name: 'Atrium Impluvium',
    minX: -2.8,
    maxX: 2.8,
    minZ: 0.6,
    maxZ: 6.2,
    floorY: -0.9,
    waterY: -0.18,
    stepSide: 'south',
    targetTemp: 24,
    deepEnoughToDrown: false,
  },
  {
    id: 'frigidarium',
    roomId: 'frigidarium',
    name: 'Frigidarium Cold Plunge',
    minX: -18.6,
    maxX: -12.4,
    minZ: -2.7,
    maxZ: 2.7,
    floorY: -1.18,
    waterY: -0.16,
    stepSide: 'east',
    targetTemp: 15,
    deepEnoughToDrown: true,
  },
  {
    id: 'tepidarium',
    roomId: 'tepidarium',
    name: 'Tepidarium Warm Basin',
    minX: 12.6,
    maxX: 17.6,
    minZ: -2.0,
    maxZ: 2.0,
    floorY: -0.86,
    waterY: -0.16,
    stepSide: 'west',
    targetTemp: 34,
    deepEnoughToDrown: false,
  },
  {
    id: 'caldarium_west',
    roomId: 'caldarium',
    name: 'Caldarium West Basin',
    minX: -6.0,
    maxX: -1.5,
    minZ: -14.2,
    maxZ: -9.4,
    floorY: -0.96,
    waterY: -0.16,
    stepSide: 'south',
    targetTemp: 44,
    deepEnoughToDrown: true,
  },
  {
    id: 'caldarium_east',
    roomId: 'caldarium',
    name: 'Caldarium East Basin',
    minX: 1.5,
    maxX: 6.0,
    minZ: -14.2,
    maxZ: -9.4,
    floorY: -0.96,
    waterY: -0.16,
    stepSide: 'south',
    targetTemp: 44,
    deepEnoughToDrown: true,
  },
];

export const DOORS: DoorSpec[] = [
  {
    id: 'door_caldarium',
    label: 'Caldarium Steam Door',
    x: 0.0,
    y: 0.0,
    z: -5.0,
    rotY: 0,
    width: 1.62,
    isServiceDoor: false,
    barrable: true,
  },
  {
    id: 'door_staff_atrium',
    label: 'Apodyterium Service Door',
    x: -8.1,
    y: 0.0,
    z: -5.0,
    rotY: 0,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_staff_caldarium',
    label: 'Caldarium Furnace Passage',
    x: 7.2,
    y: 0.0,
    z: -15.3,
    rotY: Math.PI / 2,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_staff_tepidarium',
    label: 'Tepidarium Service Door',
    x: 15.5,
    y: 0.0,
    z: -5.0,
    rotY: 0,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_entrance',
    label: 'Imperial Entrance Gate',
    x: 0.0,
    y: 0.0,
    z: 11.0,
    rotY: 0,
    width: 1.62,
    isServiceDoor: false,
    barrable: false,
    isEntranceGate: true,
  },
];

/** Gaius's raised marble dais in Atrium NE */
export const GAIUS_DAIS: Box2D & { topY: number } = {
  minX: 4.8,
  maxX: 8.6,
  minZ: -4.6,
  maxZ: -1.0,
  topY: 0.36,
};

/**
 * Walkable zones (rooms + arched connectors + 3 smooth subterranean ramps/tunnels).
 * Player and NPC physics clamp strictly inside the union of these zones and respect closed/barred doors!
 */
export const WALK_ZONES: WalkZone[] = [
  // Upper rooms (inset slightly from 0.35m wall margins)
  { roomId: 'atrium', minX: -8.65, maxX: 8.65, minZ: -4.65, maxZ: 10.65, baseY: UPPER_Y },
  { roomId: 'frigidarium', minX: -20.6, maxX: -9.35, minZ: -4.65, maxZ: 4.65, baseY: UPPER_Y },
  { roomId: 'tepidarium', minX: 9.35, maxX: 20.6, minZ: -4.65, maxZ: 4.65, baseY: UPPER_Y },
  { roomId: 'caldarium', minX: -6.85, maxX: 6.85, minZ: -17.15, maxZ: -5.35, baseY: UPPER_Y },

  // Open arched colonnade passages between Atrium <-> Frigidarium and Atrium <-> Tepidarium
  { roomId: 'atrium', minX: -9.6, maxX: -8.4, minZ: -1.5, maxZ: 1.5, baseY: UPPER_Y },
  { roomId: 'atrium', minX: 8.4, maxX: 9.6, minZ: -1.5, maxZ: 1.5, baseY: UPPER_Y },

  // Caldarium doorway threshold (gated by door_caldarium when closed/barred)
  { roomId: 'caldarium', minX: -0.78, maxX: 0.78, minZ: -5.5, maxZ: -4.5, baseY: UPPER_Y },

  // --- SUBTERRANEAN PRAEFURNIUM ---
  { roomId: 'praefurnium', minX: -6.15, maxX: 6.15, minZ: -16.2, maxZ: -8.85, baseY: SUB_Y },

  // --- TUNNEL A: Atrium NW Service Door (-8.1, -5.0) -> Ramp North to Z=-11.6 -> East into Praefurnium ---
  { roomId: 'tunnel', minX: -9.1, maxX: -7.5, minZ: -5.6, maxZ: -4.4, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: -9.2,
    maxX: -7.5,
    minZ: -12.3,
    maxZ: -5.5,
    baseY: UPPER_Y,
    ramp: { axis: 'z', fromCoord: -5.6, toCoord: -11.4, fromY: UPPER_Y, toY: SUB_Y },
  },
  { roomId: 'tunnel', minX: -9.2, maxX: -6.0, minZ: -12.4, maxZ: -10.8, baseY: SUB_Y },

  // --- TUNNEL C: Caldarium NE Service Door (7.2, -15.3) -> Ramp South to Z=-9.8 -> West into Praefurnium ---
  { roomId: 'tunnel', minX: 6.6, maxX: 9.5, minZ: -16.2, maxZ: -14.4, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: 7.8,
    maxX: 9.5,
    minZ: -14.6,
    maxZ: -9.1,
    baseY: UPPER_Y,
    ramp: { axis: 'z', fromCoord: -14.5, toCoord: -10.1, fromY: UPPER_Y, toY: SUB_Y },
  },
  { roomId: 'tunnel', minX: 6.0, maxX: 9.5, minZ: -10.6, maxZ: -9.0, baseY: SUB_Y },

  // --- TUNNEL B: Tepidarium NE Service Door (15.5, -5.0) -> Ramp North to Z=-9.8 -> West to Tunnel C landing ---
  { roomId: 'tunnel', minX: 14.6, maxX: 16.4, minZ: -5.6, maxZ: -4.4, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: 14.6,
    maxX: 16.4,
    minZ: -10.6,
    maxZ: -5.5,
    baseY: UPPER_Y,
    ramp: { axis: 'z', fromCoord: -5.6, toCoord: -9.7, fromY: UPPER_Y, toY: SUB_Y },
  },
  { roomId: 'tunnel', minX: 9.0, maxX: 16.4, minZ: -10.6, maxZ: -9.0, baseY: SUB_Y },
];

/** Solid structural obstacles (columns, furnace body, cubby racks, benches) as 2D circles/boxes */
export interface CircleCollider {
  x: number;
  z: number;
  r: number;
  yMin: number;
  yMax: number;
}

export const COLUMN_POSITIONS: Array<[number, number]> = [
  // Atrium peristyle colonnade around impluvium
  [-4.2, -1.0],
  [-4.2, 2.2],
  [-4.2, 5.4],
  [-4.2, 8.4],
  [4.2, -1.0],
  [4.2, 2.2],
  [4.2, 5.4],
  [4.2, 8.4],
  // Frigidarium flanking columns
  [-11.0, -3.8],
  [-11.0, 3.8],
  [-19.8, -3.8],
  [-19.8, 3.8],
  // Tepidarium flanking columns
  [11.0, -3.8],
  [11.0, 3.8],
  [19.8, -3.8],
  [19.8, 3.8],
];

export const OIL_ALCOVES = [
  { id: 'alcove_oil_1', x: 13.0, z: -4.1, rotY: 0, benchX: 13.0, benchZ: -3.2 },
  { id: 'alcove_oil_2', x: 17.5, z: -4.1, rotY: 0, benchX: 17.5, benchZ: -3.2 },
  { id: 'alcove_oil_3', x: 15.2, z: 4.1, rotY: Math.PI, benchX: 15.2, benchZ: 3.2 },
];

export const CUBBY_RACKS = [
  { index: 0, x: -8.35, z: 3.4, rotY: Math.PI / 2 },
  { index: 1, x: -8.35, z: 6.0, rotY: Math.PI / 2 },
  { index: 2, x: -8.35, z: 8.6, rotY: Math.PI / 2 },
];

export function evaluateZoneFloorY(zone: WalkZone, x: number, z: number): number {
  let y = zone.baseY;
  if (zone.ramp) {
    const r = zone.ramp;
    const coord = r.axis === 'z' ? z : x;
    const t = Math.min(1, Math.max(0, (coord - r.fromCoord) / (r.toCoord - r.fromCoord)));
    y = r.fromY + (r.toY - r.fromY) * t;
  }
  if (zone.roomId === 'atrium' && y > -0.5) {
    // Check Gaius dais
    if (x >= GAIUS_DAIS.minX && x <= GAIUS_DAIS.maxX && z >= GAIUS_DAIS.minZ && z <= GAIUS_DAIS.maxZ) {
      return GAIUS_DAIS.topY;
    }
  }
  // Check sunken pools on upper floor
  if (y > -0.5) {
    for (const p of POOLS) {
      if (x >= p.minX && x <= p.maxX && z >= p.minZ && z <= p.maxZ) {
        // Gentle entry steps on stepSide
        const margin = 0.9;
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
      // Allow smooth floor/pool/dais/ramp transitions up to 1.35m height delta, prevent snapping through ceilings to subterranean floor!
      if (diff < 1.45 && diff < bestDiff) {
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
  if (y < -1.5) {
    const p = ROOM_BOUNDS.praefurnium;
    if (x >= p.minX && x <= p.maxX && z >= p.minZ && z <= p.maxZ) return 'praefurnium';
    return 'tunnel';
  }
  for (const [id, b] of Object.entries(ROOM_BOUNDS)) {
    if (id === 'praefurnium') continue;
    if (x >= b.minX && x <= b.maxX && z >= b.minZ && z <= b.maxZ) {
      return id as RoomId;
    }
  }
  return 'tunnel';
}

export function getPoolAt(x: number, y: number, z: number): PoolRect | null {
  if (y < -1.6) return null;
  for (const p of POOLS) {
    if (x >= p.minX && x <= p.maxX && z >= p.minZ && z <= p.maxZ) return p;
  }
  return null;
}
