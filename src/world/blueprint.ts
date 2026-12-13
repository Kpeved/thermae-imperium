import { PoolState, RoomId } from '../types';

export interface Box2D {
  minX: number;
  maxX: number;
  minZ: number;
  maxZ: number;
}

export interface PoolRect extends Box2D {
  id: PoolState['id'];
  roomId: RoomId;
  name: string;
  floorY: number;
  waterY: number;
  stepSide: 'north' | 'south' | 'east' | 'west' | 'all';
  targetTemp: number;
  deepEnoughToDrown: boolean;
  circle?: { cx: number; cz: number; radius: number };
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
 * 1:1 4th-Century AD Roman Baths at Bath (Aquae Sulis) Master Spatial Blueprint.
 * Directly matched millimeter-for-millimeter with blender_scripts/aquae_sulis_v2/spec.py,
 * W.H. Knowles (1923/1926) Plate I, and the Roman Baths Museum 4th-century scale model:
 *
 *  - Great Bath Basilica Hall ('atrium'):           X [-14.0..+14.0], Z [-11.9..+11.9]
 *  - Sacred Spring Reservoir ('sacred_spring'):     X [-25.6..-13.6], Z [-24.2..-8.4]
 *  - Temple of Sulis Minerva ('temple_precinct'):   X [-54.0..-13.6], Z [-56.0..-24.2] (Outer U-Peristyle + Inner Courtyard + Flanking Chapels)
 *  - NE Civic Plaza & Tholos ('north_plaza'):       X [-13.6..+28.0], Z [-52.0..-11.9] (Freestanding Tholos + Colonnaded Market Shops)
 *  - Circular Bath ('frigidarium'):                 X [-24.6..-14.0], Z [-8.4..+4.8]
 *  - Men's West Heated Suite ('caldarium'):         X [-43.4..-24.6], Z [-11.0..+12.2] (Oblong Bath, Tepidarium L, SW Domed Laconicum M, Caldarium O/P, West Bath)
 *  - South Outdoor Roman Gym ('south_gym'):         X [-24.6..+25.0], Z [+4.8..+20.6]  (Palaestra Courtyard, Colonnaded Portico, Vestibule, Flushed Latrines)
 *  - East / Lucas Bath ('tepidarium'):              X [+14.0..+24.6], Z [-11.9..+11.9] (N-S Vault + North & South Domed Plunge Apses)
 *  - Women's East Heated Suite ('east_womens'):     X [+24.6..+36.4], Z [-11.4..+22.4] (NE Twin Domed Hot Plunges, Caldarium F, Tepidarium E w/ Hippocamp Mosaic, Changing Room D, SE Hall)
 *  - Subterranean Hypocausts ('praefurnium'):       West (X -39.6..-24.6) & East (X +24.6..+36.4) at Y = -4.0 + Vaulted Great Drain ('tunnel')
 */
export const ROOM_BOUNDS: Record<Exclude<RoomId, 'tunnel'>, Box2D & { yMin: number; yMax: number; label: string }> = {
  atrium: {
    minX: -14.0,
    maxX: 14.0,
    minZ: -11.9,
    maxZ: 11.9,
    yMin: -1.6,
    yMax: 16.5,
    label: 'The Great Bath Basilica Hall',
  },
  sacred_spring: {
    minX: -25.6,
    maxX: -13.6,
    minZ: -24.2,
    maxZ: -8.4,
    yMin: -1.9,
    yMax: 13.5,
    label: "The Sacred Spring (King's Spring · 46°C)",
  },
  temple_precinct: {
    minX: -54.0,
    maxX: -13.6,
    minZ: -56.0,
    maxZ: -24.2,
    yMin: -0.5,
    yMax: 15.5,
    label: 'Sanctuary & Temple of Sulis Minerva',
  },
  north_plaza: {
    minX: -13.6,
    maxX: 28.0,
    minZ: -52.0,
    maxZ: -11.9,
    yMin: -0.5,
    yMax: 14.0,
    label: 'North-East Tholos Plaza & Market Portico',
  },
  south_gym: {
    minX: -24.6,
    maxX: 25.0,
    minZ: 4.8,
    maxZ: 20.6,
    yMin: -0.6,
    yMax: 12.0,
    label: 'Outdoor Roman Gym (Palaestra) & Latrines',
  },
  frigidarium: {
    minX: -24.6,
    maxX: -14.0,
    minZ: -8.4,
    maxZ: 4.8,
    yMin: -1.7,
    yMax: 12.5,
    label: "Men's Circular Bath (Frigidarium)",
  },
  caldarium: {
    minX: -43.4,
    maxX: -24.6,
    minZ: -11.0,
    maxZ: 12.2,
    yMin: -1.6,
    yMax: 12.0,
    label: "Men's West Heated Suite & Domed Laconicum",
  },
  tepidarium: {
    minX: 14.0,
    maxX: 24.6,
    minZ: -11.9,
    maxZ: 11.9,
    yMin: -1.6,
    yMax: 13.5,
    label: "Women's Wing — East / Lucas Bath",
  },
  east_womens: {
    minX: 24.6,
    maxX: 36.4,
    minZ: -11.4,
    maxZ: 22.4,
    yMin: -1.6,
    yMax: 12.0,
    label: "Women's East Heated Suite & Changing Rooms",
  },
  praefurnium: {
    minX: -39.6,
    maxX: 36.4,
    minZ: -11.4,
    maxZ: 12.2,
    yMin: -4.4,
    yMax: -1.3,
    label: 'Subterranean Hypocausts & Praefurnium Furnaces',
  },
};

export const POOLS: PoolRect[] = [
  {
    id: 'impluvium',
    roomId: 'atrium',
    name: 'The Great Bath (45 Mendip Lead Sheets)',
    minX: -10.0,
    maxX: 10.0,
    minZ: -5.0,
    maxZ: 5.0,
    floorY: -1.45,
    waterY: -0.18,
    stepSide: 'all',
    targetTemp: 38,
    deepEnoughToDrown: true,
    waterStyle: 'great_bath_emerald',
  },
  {
    id: 'frigidarium',
    roomId: 'frigidarium',
    name: 'Circular Cold Plunge (1.6 m)',
    minX: -22.75,
    maxX: -15.85,
    minZ: -4.85,
    maxZ: 2.05,
    floorY: -1.40,
    waterY: -0.16,
    stepSide: 'east',
    targetTemp: 15,
    deepEnoughToDrown: true,
    circle: { cx: -19.3, cz: -1.4, radius: 3.45 },
    waterStyle: 'circular_aqua',
  },
  {
    id: 'tepidarium',
    roomId: 'tepidarium',
    name: 'The Lucas Bath (East Warm Pool)',
    minX: 16.8,
    maxX: 21.8,
    minZ: -5.2,
    maxZ: 5.2,
    floorY: -1.10,
    waterY: -0.16,
    stepSide: 'west',
    targetTemp: 34,
    deepEnoughToDrown: false,
    waterStyle: 'lucas_warm',
  },
  {
    id: 'caldarium_west',
    roomId: 'caldarium',
    name: "Men's Oblong Hot Immersion Bath",
    minX: -31.2,
    maxX: -25.8,
    minZ: -6.8,
    maxZ: -2.8,
    floorY: -1.05,
    waterY: -0.16,
    stepSide: 'south',
    targetTemp: 43,
    deepEnoughToDrown: true,
    waterStyle: 'caldarium_steam',
  },
  {
    id: 'caldarium_east',
    roomId: 'caldarium',
    name: "Men's Far-West Warm Plunge Bath",
    minX: -42.0,
    maxX: -38.0,
    minZ: -2.8,
    maxZ: 2.8,
    floorY: -1.10,
    waterY: -0.16,
    stepSide: 'east',
    targetTemp: 40,
    deepEnoughToDrown: true,
    waterStyle: 'caldarium_steam',
  },
  {
    id: 'east_womens_north',
    roomId: 'tepidarium',
    name: "Women's Lucas North Domed Plunge",
    minX: 17.1,
    maxX: 21.5,
    minZ: -11.2,
    maxZ: -8.6,
    floorY: -1.05,
    waterY: -0.16,
    stepSide: 'south',
    targetTemp: 36,
    deepEnoughToDrown: false,
    circle: { cx: 19.3, cz: -9.0, radius: 2.35 },
    waterStyle: 'lucas_warm',
  },
  {
    id: 'east_womens_south',
    roomId: 'east_womens',
    name: "Women's East Caldarium Hot Plunge",
    minX: 25.4,
    maxX: 28.6,
    minZ: -10.4,
    maxZ: -7.2,
    floorY: -1.00,
    waterY: -0.16,
    stepSide: 'south',
    targetTemp: 43,
    deepEnoughToDrown: true,
    circle: { cx: 27.0, cz: -8.6, radius: 1.75 },
    waterStyle: 'caldarium_steam',
  },
];

export const DOORS: DoorSpec[] = [
  {
    id: 'door_caldarium',
    label: "Men's West Heated Suite Steam Door",
    x: -24.6,
    y: 0.0,
    z: 1.8,
    rotY: Math.PI / 2,
    width: 1.9,
    isServiceDoor: false,
    barrable: true,
  },
  {
    id: 'door_womens_caldarium',
    label: "Women's East Caldarium Steam Door",
    x: 24.6,
    y: 0.0,
    z: -2.9,
    rotY: Math.PI / 2,
    width: 2.0,
    isServiceDoor: false,
    barrable: true,
  },
  {
    id: 'door_staff_atrium',
    label: 'Great Bath SW Hypocaust Service Door',
    x: -12.7,
    y: 0.0,
    z: 9.0,
    rotY: 0,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_staff_caldarium',
    label: 'West Hypocaust Stairway Door',
    x: -34.0,
    y: 0.0,
    z: 12.2,
    rotY: 0,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_staff_tepidarium',
    label: 'East Hypocaust & Great Drain Door',
    x: 26.2,
    y: 0.0,
    z: 12.8,
    rotY: 0,
    width: 1.56,
    isServiceDoor: true,
    barrable: false,
  },
  {
    id: 'door_entrance',
    label: 'Aquae Sulis Precinct Sanctuary Gate',
    x: -13.6,
    y: 0.0,
    z: -38.0,
    rotY: Math.PI / 2,
    width: 3.4,
    isServiceDoor: false,
    barrable: false,
    isEntranceGate: true,
  },
];

/** Gaius's Bathmaster Desk in the Great Bath North-Central Rectangular Exedra (overlooking the whole pool) */
export const GAIUS_DAIS: Box2D & { topY: number } = {
  minX: -2.4,
  maxX: 2.4,
  minZ: -11.3,
  maxZ: -9.1,
  topY: 0.24,
};

/**
 * 100% Continuous Walkable Zones matching every room, doorway, stair, courtyard, and hypocaust
 * defined in blender_scripts/aquae_sulis_v2/spec.py!
 */
export const WALK_ZONES: WalkZone[] = [
  // === 1. GREAT BATH BASILICA HALL & 6 EXEDRAE ===
  { roomId: 'atrium', minX: -13.65, maxX: 13.65, minZ: -8.65, maxZ: 8.65, baseY: UPPER_Y },
  // North & South Central Rectangular Exedrae
  { roomId: 'atrium', minX: -2.6, maxX: 2.6, minZ: -11.3, maxZ: -8.4, baseY: UPPER_Y },
  { roomId: 'atrium', minX: -2.6, maxX: 2.6, minZ: 8.4, maxZ: 12.2, baseY: UPPER_Y }, // opens directly to South Gym!
  // 4 Semicircular Apsidal Exedrae (W=-9.0, E=+9.0)
  { roomId: 'atrium', minX: -11.2, maxX: -6.8, minZ: -11.1, maxZ: -8.4, baseY: UPPER_Y },
  { roomId: 'atrium', minX: 6.8, maxX: 11.2, minZ: -11.1, maxZ: -8.4, baseY: UPPER_Y },
  { roomId: 'atrium', minX: -11.2, maxX: -6.8, minZ: 8.4, maxZ: 11.1, baseY: UPPER_Y },
  { roomId: 'atrium', minX: 6.8, maxX: 11.2, minZ: 8.4, maxZ: 11.1, baseY: UPPER_Y },

  // === 2. SACRED SPRING RESERVOIR GALLERY & VAULTED PASSAGE ===
  // Vaulted Passage directly South of Sacred Spring & North of Circular Bath (connects NW Great Bath <-> Circular Bath)
  { roomId: 'sacred_spring', minX: -24.2, maxX: -13.4, minZ: -12.0, maxZ: -8.2, baseY: UPPER_Y },
  // Archway from Great Bath NW -> Vaulted Passage
  { roomId: 'sacred_spring', minX: -14.6, maxX: -13.4, minZ: -8.2, maxZ: -6.4, baseY: UPPER_Y },
  // Sacred Spring North Viewing Gallery (facing Temple Monumental Entrance)
  { roomId: 'sacred_spring', minX: -24.2, maxX: -15.0, minZ: -24.5, maxZ: -22.2, baseY: UPPER_Y },
  // Sacred Spring East Viewing Ambulatory (beside the lead sluice & Great Drain overflow)
  { roomId: 'sacred_spring', minX: -15.6, maxX: -13.9, minZ: -24.2, maxZ: -11.8, baseY: UPPER_Y },

  // === 3. TEMPLE SANCTUARY OF SULIS MINERVA (OUTER U-PERISTYLE + INNER COURTYARD) ===
  // Inner Courtyard East of Temple Steps (X=-28.0..-13.8, Z=-51.2..-24.4)
  { roomId: 'temple_precinct', minX: -28.0, maxX: -13.8, minZ: -51.2, maxZ: -24.4, baseY: UPPER_Y },
  // Inner Courtyard North & South of Temple Podium + West Outer Peristyle Ambulatory!
  { roomId: 'temple_precinct', minX: -53.2, maxX: -13.8, minZ: -55.2, maxZ: -44.0, baseY: UPPER_Y },
  { roomId: 'temple_precinct', minX: -53.2, maxX: -25.8, minZ: -31.8, maxZ: -24.6, baseY: UPPER_Y },
  { roomId: 'temple_precinct', minX: -53.2, maxX: -43.6, minZ: -55.2, maxZ: -24.6, baseY: UPPER_Y },
  // Broad 10-step Bath-stone Temple Front Stairway ascending West X=-28.0 (Y=0) -> X=-31.2 (Y=2.2m)
  {
    roomId: 'temple_precinct',
    minX: -31.3,
    maxX: -27.9,
    minZ: -42.0,
    maxZ: -34.0,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: -28.0, toCoord: -31.2, fromY: UPPER_Y, toY: 2.2 },
  },
  // Temple Pronaos Portico & Open Cella Interior (Y = 2.2m!)
  { roomId: 'temple_precinct', minX: -34.8, maxX: -31.1, minZ: -42.2, maxZ: -33.8, baseY: 2.2 },
  { roomId: 'temple_precinct', minX: -39.2, maxX: -34.5, minZ: -39.5, maxZ: -36.5, baseY: 2.2 },
  // East Precinct Gateway -> North-East Tholos Plaza
  { roomId: 'temple_precinct', minX: -14.4, maxX: -12.8, minZ: -40.2, maxZ: -35.8, baseY: UPPER_Y },

  // === 4. NORTH-EAST CIVIC PLAZA, FREESTANDING THOLOS & MARKET SHOPS ===
  { roomId: 'north_plaza', minX: -13.4, maxX: 27.6, minZ: -51.5, maxZ: -33.2, baseY: UPPER_Y },
  { roomId: 'north_plaza', minX: -5.4, maxX: 27.6, minZ: -33.4, maxZ: -12.2, baseY: UPPER_Y },
  // Market Shop Colonnaded Portico Walkway (West side of NE Plaza)
  { roomId: 'north_plaza', minX: -10.0, maxX: -5.2, minZ: -33.4, maxZ: -15.8, baseY: UPPER_Y },

  // === 5. MEN'S WEST BATHING SUITE ===
  // Open Grand West Archway Great Bath <-> Circular Bath
  { roomId: 'frigidarium', minX: -14.6, maxX: -13.4, minZ: -2.0, maxZ: 2.0, baseY: UPPER_Y },
  // Circular Bath (Frigidarium) Hall
  { roomId: 'frigidarium', minX: -24.25, maxX: -14.35, minZ: -8.1, maxZ: 4.45, baseY: UPPER_Y },
  // Portal Circular Bath <-> Sacred Spring Passage
  { roomId: 'frigidarium', minX: -21.0, maxX: -17.6, minZ: -8.8, maxZ: -7.9, baseY: UPPER_Y },
  // Portal Circular Bath <-> South Vestibule
  { roomId: 'frigidarium', minX: -21.2, maxX: -17.4, minZ: 4.2, maxZ: 5.3, baseY: UPPER_Y },

  // Barrable Steam Door Circular Bath <-> Men's West Tepidarium (Room L)
  { roomId: 'caldarium', minX: -25.1, maxX: -24.0, minZ: 0.8, maxZ: 2.8, baseY: UPPER_Y },
  // Room L — Men's West Tepidarium
  { roomId: 'caldarium', minX: -32.25, maxX: -24.95, minZ: -1.1, maxZ: 5.05, baseY: UPPER_Y },
  // Portal Room L <-> Oblong Hot Bath
  { roomId: 'caldarium', minX: -29.6, maxX: -27.4, minZ: -2.0, maxZ: -0.9, baseY: UPPER_Y },
  // NW Oblong Hot Immersion Bath Hall
  { roomId: 'caldarium', minX: -32.25, maxX: -24.95, minZ: -8.05, maxZ: -1.75, baseY: UPPER_Y },
  // Portal Room L <-> Circular Domed Laconicum (Room M)
  { roomId: 'caldarium', minX: -30.0, maxX: -28.0, minZ: 4.9, maxZ: 6.2, baseY: UPPER_Y },
  // Room M — Circular Domed Laconicum (SW corner, opening East into Vestibule & Outdoor Gym!)
  { roomId: 'caldarium', minX: -31.7, maxX: -26.3, minZ: 6.1, maxZ: 11.5, baseY: UPPER_Y },
  // Preserved Roman Doorway: Laconicum (M) East -> South Vestibule / Gym Forecourt
  { roomId: 'caldarium', minX: -26.5, maxX: -24.1, minZ: 6.4, maxZ: 8.4, baseY: UPPER_Y },
  // Portal Room L <-> Ante Room N
  { roomId: 'caldarium', minX: -33.2, maxX: -32.1, minZ: 0.4, maxZ: 2.4, baseY: UPPER_Y },
  // Room N — Ante Room
  { roomId: 'caldarium', minX: -36.45, maxX: -32.95, minZ: -2.9, maxZ: 3.9, baseY: UPPER_Y },
  // Portal Ante N <-> Far-West Bath
  { roomId: 'caldarium', minX: -37.4, maxX: -36.3, minZ: -0.8, maxZ: 1.2, baseY: UPPER_Y },
  // Far-West Immersion Bath Hall (WEST BATH)
  { roomId: 'caldarium', minX: -43.0, maxX: -37.15, minZ: -3.85, maxZ: 3.85, baseY: UPPER_Y },
  // Portal Ante N <-> West Caldarium (O/P) & Portal West Caldarium <-> Laconicum (M)
  { roomId: 'caldarium', minX: -35.8, maxX: -33.6, minZ: 3.7, maxZ: 4.8, baseY: UPPER_Y },
  { roomId: 'caldarium', minX: -33.2, maxX: -31.5, minZ: 7.8, maxZ: 9.8, baseY: UPPER_Y },
  // Rooms O & P — Men's West Caldarium
  { roomId: 'caldarium', minX: -39.2, maxX: -32.95, minZ: 4.55, maxZ: 11.8, baseY: UPPER_Y },

  // === 6. SOUTH OUTDOOR ROMAN GYM (PALAESTRA), VESTIBULE & FLUSHED LATRINES ===
  // South Vestibule (South of Circular Bath)
  { roomId: 'south_gym', minX: -24.25, maxX: -14.35, minZ: 5.15, maxZ: 8.65, baseY: UPPER_Y },
  // Portal Vestibule <-> SW Paved Forecourt
  { roomId: 'south_gym', minX: -22.6, maxX: -20.0, minZ: 8.4, maxZ: 9.5, baseY: UPPER_Y },
  // SW Paved Forecourt
  { roomId: 'south_gym', minX: -24.2, maxX: -19.1, minZ: 9.2, maxZ: 17.0, baseY: UPPER_Y },
  // Connector Passage between SW Forecourt, Vestibule & Main Outdoor Roman Gym (North of Latrines)
  { roomId: 'south_gym', minX: -19.2, maxX: -13.6, minZ: 9.2, maxZ: 12.1, baseY: UPPER_Y },
  // Flushed Roman Latrines + doorway from SW Forecourt
  { roomId: 'south_gym', minX: -19.2, maxX: -18.3, minZ: 13.6, maxZ: 15.6, baseY: UPPER_Y },
  { roomId: 'south_gym', minX: -18.4, maxX: -14.35, minZ: 12.8, maxZ: 17.0, baseY: UPPER_Y },
  // MAIN OUTDOOR ROMAN GYM / EXERCISE COURTYARD (PALAESTRA) + SOUTH COLONNADED PORTICO (39 m long!)
  { roomId: 'south_gym', minX: -13.8, maxX: 25.0, minZ: 12.0, maxZ: 20.1, baseY: UPPER_Y },
  // Walkable aprons between the Great Bath's South Domed Exedrae
  { roomId: 'south_gym', minX: -6.0, maxX: -3.2, minZ: 9.3, maxZ: 12.2, baseY: UPPER_Y },
  { roomId: 'south_gym', minX: 3.2, maxX: 6.0, minZ: 9.3, maxZ: 12.2, baseY: UPPER_Y },
  { roomId: 'south_gym', minX: 12.0, maxX: 16.2, minZ: 9.3, maxZ: 12.2, baseY: UPPER_Y },
  // East Connector Porch from South Gym -> Women's SE Vaulted Hall
  { roomId: 'south_gym', minX: 24.8, maxX: 28.8, minZ: 14.4, maxZ: 17.2, baseY: UPPER_Y },

  // === 7. WOMEN'S EAST BATHING SUITE (LUCAS BATH + ROOMS F, E, D + SE HALL) ===
  // Open Grand East Archway Great Bath <-> Lucas Bath
  { roomId: 'tepidarium', minX: 13.4, maxX: 14.6, minZ: -2.0, maxZ: 2.0, baseY: UPPER_Y },
  // Lucas Bath Hall (N-S vaulted pool hall)
  { roomId: 'tepidarium', minX: 14.35, maxX: 24.25, minZ: -8.65, maxZ: 8.65, baseY: UPPER_Y },
  // Lucas Bath North & South Semicircular Domed Plunge Apses
  { roomId: 'tepidarium', minX: 17.0, maxX: 21.6, minZ: -11.3, maxZ: -8.4, baseY: UPPER_Y },
  { roomId: 'tepidarium', minX: 17.0, maxX: 21.6, minZ: 8.4, maxZ: 11.3, baseY: UPPER_Y },

  // Portals Lucas Bath -> Women's East Heated Suite (Caldarium F & Tepidarium E)
  { roomId: 'east_womens', minX: 24.0, maxX: 25.1, minZ: -4.0, maxZ: -1.8, baseY: UPPER_Y },
  { roomId: 'east_womens', minX: 24.0, maxX: 25.1, minZ: 3.0, maxZ: 5.2, baseY: UPPER_Y },
  // Room F — Women's East Caldarium (Paired E-W Barrel Vaults) + NE Hot Plunge Access
  { roomId: 'east_womens', minX: 24.95, maxX: 36.0, minZ: -6.05, maxZ: 0.25, baseY: UPPER_Y },
  { roomId: 'east_womens', minX: 25.2, maxX: 28.8, minZ: -10.6, maxZ: -5.8, baseY: UPPER_Y },
  { roomId: 'east_womens', minX: 32.4, maxX: 35.6, minZ: -10.4, maxZ: -5.8, baseY: UPPER_Y },
  // Portal Room F <-> Room E
  { roomId: 'east_womens', minX: 29.2, maxX: 31.6, minZ: 0.0, maxZ: 1.2, baseY: UPPER_Y },
  // Room E — Women's East Tepidarium & Hippocamp Mosaic Massage Hall
  { roomId: 'east_womens', minX: 24.95, maxX: 36.0, minZ: 0.95, maxZ: 7.25, baseY: UPPER_Y },
  // Portal Room E <-> Room D (Women's Changing Room)
  { roomId: 'east_womens', minX: 29.2, maxX: 31.6, minZ: 7.0, maxZ: 8.2, baseY: UPPER_Y },
  // Room D — Women's East Apodyterium (Changing Room) & Cistern
  { roomId: 'east_womens', minX: 24.95, maxX: 36.0, minZ: 7.95, maxZ: 13.25, baseY: UPPER_Y },
  // Portal Room D <-> SE Vaulted Hall
  { roomId: 'east_womens', minX: 31.2, maxX: 33.6, minZ: 13.0, maxZ: 14.2, baseY: UPPER_Y },
  // SE Vaulted Reception / Changing Hall
  { roomId: 'east_womens', minX: 28.75, maxX: 36.0, minZ: 13.95, maxZ: 22.0, baseY: UPPER_Y },

  // === 8. SUBTERRANEAN HYPOCAUSTS & VAULTED GREAT DRAIN (Y = -4.0) ===
  // West Hypocaust & SW Furnace (beneath Men's West Suite)
  { roomId: 'praefurnium', minX: -39.0, maxX: -25.0, minZ: -1.0, maxZ: 11.6, baseY: SUB_Y },
  // East Hypocaust & NE Furnace (beneath Women's East Suite)
  { roomId: 'praefurnium', minX: 25.0, maxX: 35.8, minZ: -9.5, maxZ: 7.0, baseY: SUB_Y },
  // Vaulted Subterranean Service Corridor & Great Drain Culvert (Z = +10.2 .. +12.6, connecting West & East Hypocausts!)
  { roomId: 'tunnel', minX: -26.0, maxX: 26.5, minZ: 10.4, maxZ: 12.2, baseY: SUB_Y },
  { roomId: 'tunnel', minX: 25.0, maxX: 27.0, minZ: 6.5, maxZ: 12.2, baseY: SUB_Y },

  // Staff Stair A: Great Bath SW (-12.7, +9.0) -> descends West to Z=11.3 Subterranean Corridor
  { roomId: 'tunnel', minX: -13.5, maxX: -11.9, minZ: 8.4, maxZ: 12.0, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: -21.5,
    maxX: -13.4,
    minZ: 10.4,
    maxZ: 12.0,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: -13.6, toCoord: -21.4, fromY: UPPER_Y, toY: SUB_Y },
  },
  // Staff Stair B: Women's East Room D (+26.2, +12.8) -> descends West to Z=11.3 Subterranean Corridor
  { roomId: 'tunnel', minX: 25.4, maxX: 27.0, minZ: 11.8, maxZ: 13.4, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: 17.5,
    maxX: 25.5,
    minZ: 10.4,
    maxZ: 12.0,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: 25.3, toCoord: 17.6, fromY: UPPER_Y, toY: SUB_Y },
  },
  // Staff Stair C: Men's West Caldarium South (-34.0, +12.2) -> descends East to West Hypocaust
  { roomId: 'tunnel', minX: -34.8, maxX: -33.2, minZ: 11.6, maxZ: 14.2, baseY: UPPER_Y },
  {
    roomId: 'tunnel',
    minX: -33.3,
    maxX: -26.0,
    minZ: 12.6,
    maxZ: 14.2,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: -33.1, toCoord: -26.2, fromY: UPPER_Y, toY: SUB_Y },
  },
  { roomId: 'tunnel', minX: -27.2, maxX: -25.4, minZ: 10.4, maxZ: 14.2, baseY: SUB_Y },
];

export interface CircleCollider {
  x: number;
  z: number;
  r: number;
  yMin: number;
  yMax: number;
}

/** Structural piers, Temple Sacrificial Altar, Tholos center & Gym colonnade colliders */
export const COLUMN_POSITIONS: Array<[number, number]> = [
  // Great Bath 12 stepped masonry piers (6 North, 6 South)
  [-10.35, -5.35],
  [-6.21, -5.35],
  [-2.07, -5.35],
  [2.07, -5.35],
  [6.21, -5.35],
  [10.35, -5.35],
  [-10.35, 5.35],
  [-6.21, 5.35],
  [-2.07, 5.35],
  [2.07, 5.35],
  [6.21, 5.35],
  [10.35, 5.35],
  // Temple Precinct Great Sacrificial Altar & Quadrangular Monument center
  [-21.5, -38.0],
  [-16.8, -31.6],
  // Freestanding Corinthian Tholos center in NE Civic Plaza
  [6.5, -26.5],
];

/** Oil & Strigil Grooming Alcoves inside BOTH Men's West Suite (Tepidarium L) & Women's East Suite (Tepidarium E) */
export const OIL_ALCOVES = [
  { id: 'alcove_oil_1', x: 34.4, z: 2.2, rotY: -Math.PI / 2, benchX: 33.3, benchZ: 2.2 },  // Women's East Tepidarium E
  { id: 'alcove_oil_2', x: 34.4, z: 5.8, rotY: -Math.PI / 2, benchX: 33.3, benchZ: 5.8 },  // Women's East Tepidarium E
  { id: 'alcove_oil_3', x: -31.0, z: 3.4, rotY: Math.PI / 2, benchX: -29.9, benchZ: 3.4 }, // Men's West Tepidarium L
];

/** Changing Cubby Racks in BOTH Great Bath North Exedra & Women's East Changing Room (Room D) */
export const CUBBY_RACKS = [
  { index: 0, x: -1.6, z: -10.9, rotY: 0 },
  { index: 1, x: 26.2, z: 10.6, rotY: Math.PI / 2 }, // Women's East Changing Room D
  { index: 2, x: 34.8, z: 10.6, rotY: -Math.PI / 2 }, // Women's East Changing Room D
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

  // Gaius Bathmaster Dais inside Great Bath North-Central Exedra
  if (zone.roomId === 'atrium' && y > -0.5) {
    if (x >= GAIUS_DAIS.minX && x <= GAIUS_DAIS.maxX && z >= GAIUS_DAIS.minZ && z <= GAIUS_DAIS.maxZ) {
      return GAIUS_DAIS.topY;
    }
  }

  // Sunken thermal pools on the main Roman pavement level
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
    if ((x <= -24.6 && x >= -39.6 && z >= -1.5 && z <= 12.2) || (x >= 24.6 && x <= 36.4 && z >= -11.4 && z <= 7.6)) {
      return 'praefurnium';
    }
    return 'tunnel';
  }
  if (z <= -24.2 && x <= -13.6) return 'temple_precinct';
  if (z <= -11.9 && x > -13.6) return 'north_plaza';
  if (z <= -8.4 && x >= -25.6 && x <= -13.6) return 'sacred_spring';
  if (z >= 11.6 && x >= -24.6 && x <= 25.0) return 'south_gym';
  if (z >= 4.8 && x >= -24.6 && x <= -14.0) return 'south_gym';
  if (x >= -14.0 && x <= 14.0 && z >= -11.9 && z <= 11.9) return 'atrium';
  if (x < -14.0 && x >= -24.6 && z >= -8.4 && z <= 4.8) return 'frigidarium';
  if (x < -24.6) return 'caldarium';
  if (x > 14.0 && x <= 24.6 && z >= -11.9 && z <= 11.9) return 'tepidarium';
  if (x > 24.6) return 'east_womens';
  return 'atrium';
}

export function getPoolAt(x: number, y: number, z: number): PoolRect | null {
  if (y < -1.7) return null;
  for (const p of POOLS) {
    if (isInsidePool2D(p, x, z)) return p;
  }
  return null;
}
