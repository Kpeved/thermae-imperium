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
  accessRule?: 'public' | 'priests_only' | 'staff_only';
}

export interface WalkZone extends Box2D {
  roomId: RoomId;
  baseY: number;
  access?: 'public' | 'priest_threshold' | 'staff_only';
  ramp?: {
    axis: 'x' | 'z';
    fromCoord: number;
    toCoord: number;
    fromY: number;
    toY: number;
  };
}

// ==============================================================================
// VERIFIED 1:1 FLOOR ELEVATIONS (EXACT MIRROR OF blender_scripts/aquae_sulis_v3/spec.py)
// Digitized directly from W.H. Knowles (1926) Plate I (9.80 px/m), Cunliffe & Davenport,
// Eleri H. Cousins (2020), Official Roman Baths Museum Tactile Plan & BaNES HER!
// ==============================================================================
export const Y_TEMPLE_PODIUM = 3.35;  // >2.2 m above Temple Courtyard (+1.15 m)
export const Y_TEMPLE_COURT  = 1.15;  // Temple Precinct Courtyard, W. NE Plaza & Sacred Spring N. Ledge
export const Y_PLAZA_EAST    = 0.45;  // Lower East terrace of NE Civic Plaza
export const Y_HYP_FLOOR     = 0.65;  // Raised suspensura hypocaust floors (Rooms L, Oblong, M, O/P, F, E)
export const Y_SPRING_WATER  = 0.55;  // Sacred Spring 46C water surface (gravity head -> Great Bath)
export const UPPER_Y         = 0.00;  // Main Bath House Roman Pavement Datum Z
export const Y_LATRINE       = -0.76; // Knowles Plate I: "FLOOR 2'-6\" BELOW GENERAL LEVEL"
export const Y_FURNACE_W     = -1.30; // Exterior SW West Furnace Stoking Yard (S2)
export const Y_FURNACE_E     = -1.52; // Knowles Plate I: "STONE FL. 5'-0\" BELOW Z" (NE Furnace S1)
export const SUB_Y           = -2.00; // Real Walkable NORTH Great Drain Culvert (Z = -17.0 m, BaNES HER 67986)

export const ROOM_BOUNDS: Record<Exclude<RoomId, 'tunnel'>, Box2D & { yMin: number; yMax: number; label: string }> = {
  atrium: {
    minX: -16.8,
    maxX: 16.8,
    minZ: -13.6,
    maxZ: 13.6,
    yMin: -1.6,
    yMax: 18.0,
    label: 'The Great Bath Basilica Hall (Datum Z = 0.00m)',
  },
  sacred_spring: {
    minX: -33.7,
    maxX: -12.3,
    minZ: -24.6,
    maxZ: -6.3,
    yMin: -1.6,
    yMax: 15.0,
    label: "Sacred Spring Reservoir (46°C · Priests/Windows Only) & Viewing Passage",
  },
  temple_precinct: {
    minX: -56.0,
    maxX: -12.3,
    minZ: -56.0,
    maxZ: -24.6,
    yMin: 0.5,
    yMax: 17.5,
    label: 'Temple Sanctuary of Sulis Minerva (+1.15m · Sealed Temenos)',
  },
  north_plaza: {
    minX: -12.3,
    maxX: 45.0,
    minZ: -56.0,
    maxZ: -13.2,
    yMin: -0.5,
    yMax: 15.0,
    label: 'NE Tholos Civic Plaza & East Street Approach',
  },
  south_gym: {
    minX: -28.1,
    maxX: 45.0,
    minZ: 6.3,
    maxZ: 29.0,
    yMin: -1.0,
    yMax: 12.0,
    label: 'South Vestibule, Forecourt, Latrines (-0.76m) & Outdoor Roman Gym',
  },
  frigidarium: {
    minX: -28.1,
    maxX: -16.8,
    minZ: -6.3,
    maxZ: 6.3,
    yMin: -1.6,
    yMax: 14.0,
    label: "Men's Circular Bath (Frigidarium · 15°C)",
  },
  caldarium: {
    minX: -52.0,
    maxX: -28.1,
    minZ: -6.3,
    maxZ: 16.8,
    yMin: -1.5,
    yMax: 14.0,
    label: "Men's West Heated Suite (+0.65m Hypocausts) & Far-West Bath",
  },
  tepidarium: {
    minX: 16.8,
    maxX: 27.9,
    minZ: -13.6,
    maxZ: 13.6,
    yMin: -1.6,
    yMax: 14.5,
    label: "Women's Wing — East / Lucas Bath & Twin Domed Plunges",
  },
  east_womens: {
    minX: 27.9,
    maxX: 40.7,
    minZ: -13.2,
    maxZ: 22.5,
    yMin: -1.2,
    yMax: 14.0,
    label: "Women's East Heated Suite (Rooms D -> E -> F, +0.65m) & SE Entrance Hall",
  },
  praefurnium: {
    minX: -50.5,
    maxX: 38.5,
    minZ: -16.5,
    maxZ: 15.4,
    yMin: -2.4,
    yMax: -0.6,
    label: 'Staff-Only Exterior Sunken Furnaces (S1 NE -1.52m · S2 SW -1.30m)',
  },
};

export const POOLS: PoolRect[] = [
  {
    id: 'impluvium',
    roomId: 'atrium',
    name: 'The Great Bath (45 Mendip Lead Sheets · 38°C)',
    minX: -11.8,
    maxX: 11.8,
    minZ: -5.4,
    maxZ: 5.4,
    floorY: -1.50,
    waterY: -0.18,
    stepSide: 'all',
    targetTemp: 38,
    deepEnoughToDrown: true,
    waterStyle: 'great_bath_emerald',
  },
  {
    id: 'frigidarium',
    roomId: 'frigidarium',
    name: 'Circular Cold Plunge (15°C · 1.45m)',
    minX: -26.7,
    maxX: -18.2,
    minZ: -4.25,
    maxZ: 4.25,
    floorY: -1.45,
    waterY: -0.16,
    stepSide: 'east',
    targetTemp: 15,
    deepEnoughToDrown: true,
    circle: { cx: -22.45, cz: 0.0, radius: 4.25 },
    waterStyle: 'circular_aqua',
  },
  {
    id: 'tepidarium',
    roomId: 'tepidarium',
    name: 'The Lucas Bath (East Warm Pool · 34°C)',
    minX: 19.6,
    maxX: 25.1,
    minZ: -5.5,
    maxZ: 5.5,
    floorY: -1.15,
    waterY: -0.16,
    stepSide: 'west',
    targetTemp: 34,
    deepEnoughToDrown: false,
    waterStyle: 'lucas_warm',
  },
  {
    id: 'caldarium_west',
    roomId: 'caldarium',
    name: "Men's Oblong Hot Immersion Bath (43°C)",
    minX: -36.5,
    maxX: -29.6,
    minZ: -5.0,
    maxZ: -1.2,
    floorY: Y_HYP_FLOOR - 1.05,
    waterY: Y_HYP_FLOOR - 0.16,
    stepSide: 'south',
    targetTemp: 43,
    deepEnoughToDrown: true,
    waterStyle: 'caldarium_steam',
  },
  {
    id: 'caldarium_east',
    roomId: 'caldarium',
    name: "Men's Far-West Rectangular Bath (40°C)",
    minX: -50.8,
    maxX: -46.1,
    minZ: -3.1,
    maxZ: 5.6,
    floorY: -1.15,
    waterY: -0.16,
    stepSide: 'east',
    targetTemp: 40,
    deepEnoughToDrown: true,
    waterStyle: 'caldarium_steam',
  },
  {
    id: 'east_womens_north',
    roomId: 'tepidarium',
    name: "Women's Lucas North & South Domed Plunges (5'-0\" Deep)",
    minX: 19.4,
    maxX: 25.3,
    minZ: -13.4,
    maxZ: -10.5,
    floorY: -1.52,
    waterY: -0.16,
    stepSide: 'south',
    targetTemp: 36,
    deepEnoughToDrown: true,
    circle: { cx: 22.35, cz: -10.5, radius: 2.95 },
    waterStyle: 'lucas_warm',
  },
  {
    id: 'east_womens_south',
    roomId: 'east_womens',
    name: "Women's East Caldarium Twin Hot Plunges (43°C)",
    minX: 28.25,
    maxX: 32.15,
    minZ: -11.75,
    maxZ: -7.85,
    floorY: Y_HYP_FLOOR - 1.05,
    waterY: Y_HYP_FLOOR - 0.15,
    stepSide: 'south',
    targetTemp: 43,
    deepEnoughToDrown: true,
    circle: { cx: 30.2, cz: -9.8, radius: 1.95 },
    waterStyle: 'caldarium_steam',
  },
];

/** Interactive Doors aligned strictly to Verified v3 Knowles Plate I Openings */
export const DOORS: DoorSpec[] = [
  {
    id: 'door_entrance',
    label: 'Temple Precinct East Sanctuary Gate (T1)',
    x: -12.3,
    y: Y_TEMPLE_COURT,
    z: -38.0,
    rotY: Math.PI / 2,
    width: 3.8,
    isServiceDoor: false,
    barrable: false,
    isEntranceGate: true,
    accessRule: 'public',
  },
  {
    id: 'door_spring_priest',
    label: 'Sacred Spring Ceremonial North Door (P1 · Priests Only)',
    x: -23.1,
    y: Y_TEMPLE_COURT,
    z: -24.6,
    rotY: 0,
    width: 1.75,
    isServiceDoor: true,
    barrable: false,
    accessRule: 'priests_only',
  },
  {
    id: 'door_caldarium',
    label: "Men's West Heated Suite Steam Door (D7)",
    x: -28.1,
    y: UPPER_Y,
    z: 4.85,
    rotY: Math.PI / 2,
    width: 1.85,
    isServiceDoor: false,
    barrable: true,
    accessRule: 'public',
  },
  {
    id: 'door_womens_caldarium',
    label: "Women's East Caldarium Steam Door (D18: Room E -> F)",
    x: 34.4,
    y: Y_HYP_FLOOR,
    z: -0.4,
    rotY: 0,
    width: 2.2,
    isServiceDoor: false,
    barrable: true,
    accessRule: 'public',
  },
  {
    id: 'door_staff_ne_furnace',
    label: 'NE East Furnace Stoking Yard Door (S1 · Staff Only)',
    x: 34.2,
    y: Y_FURNACE_E,
    z: -13.2,
    rotY: 0,
    width: 2.2,
    isServiceDoor: true,
    barrable: false,
    accessRule: 'staff_only',
  },
  {
    id: 'door_staff_sw_furnace',
    label: 'SW West Furnace Stoking Yard Door (S2 · Staff Only)',
    x: -50.5,
    y: Y_FURNACE_W,
    z: 11.2,
    rotY: Math.PI / 2,
    width: 2.2,
    isServiceDoor: true,
    barrable: false,
    accessRule: 'staff_only',
  },
];

/** Gaius's Bathmaster Desk inside Great Bath North-Central Solid-Backed Alcove */
export const GAIUS_DAIS: Box2D & { topY: number } = {
  minX: -3.2,
  maxX: 3.2,
  minZ: -13.1,
  maxZ: -10.5,
  topY: 0.24,
};

/**
 * 100% Archaeologically Verified Walkable Zones & Stepped Elevation Ramps.
 * ZERO hallucinated corridors:
 *   - Temple Precinct has ZERO doorway into Sacred Spring East or Great Bath!
 *   - Sacred Spring North door (P1) opens ONLY onto a 1.3m offering ledge (no bathing / no loop)!
 *   - All 6 Great Bath exedrae are SOLID-BACKED (ZERO door through South Alcove)!
 *   - Great Bath West & East walls are SOLID opposite the pools; passage is ONLY via D1-D4 corner portals!
 *   - Circular Bath North & East walls are SOLID; access is via D5/D6 South Arcade & D7 SW door!
 *   - Lucas Bath East wall is SOLID along Rooms F & E; access to Women's East Suite is ONLY via D16 -> Room D -> D17 -> E -> D18 -> F!
 */
export const WALK_ZONES: WalkZone[] = [
  // === 1. GREAT BATH BASILICA HALL & 6 SOLID-BACKED EXEDRAE (Y = 0.00) ===
  { roomId: 'atrium', minX: -16.4, maxX: 16.4, minZ: -10.1, maxZ: 10.1, baseY: UPPER_Y },
  // 2 Rectangular Solid-Backed Alcoves (STOP at Z = +/-13.2!)
  { roomId: 'atrium', minX: -3.4, maxX: 3.4, minZ: -13.2, maxZ: -9.8, baseY: UPPER_Y },
  { roomId: 'atrium', minX: -3.4, maxX: 3.4, minZ: 9.8, maxZ: 13.2, baseY: UPPER_Y },
  // 4 Semicircular Solid-Backed Apses (CX = +/-10.8)
  { roomId: 'atrium', minX: -13.3, maxX: -8.3, minZ: -13.0, maxZ: -9.8, baseY: UPPER_Y },
  { roomId: 'atrium', minX: 8.3, maxX: 13.3, minZ: -13.0, maxZ: -9.8, baseY: UPPER_Y },
  { roomId: 'atrium', minX: -13.3, maxX: -8.3, minZ: 9.8, maxZ: 13.0, baseY: UPPER_Y },
  { roomId: 'atrium', minX: 8.3, maxX: 13.3, minZ: 9.8, maxZ: 13.0, baseY: UPPER_Y },

  // === 2. GREAT BATH 4 SYMMETRICAL CORNER AISLE PORTALS (D1, D2, D3, D4) ===
  { roomId: 'sacred_spring', minX: -17.5, maxX: -16.1, minZ: -9.6, maxZ: -6.8, baseY: UPPER_Y }, // D1: GB NW -> Viewing Passage
  { roomId: 'south_gym',     minX: -17.5, maxX: -16.1, minZ:  6.8, maxZ:  9.6, baseY: UPPER_Y }, // D2: GB SW -> Vestibule
  { roomId: 'tepidarium',    minX:  16.1, maxX:  17.5, minZ: -9.6, maxZ: -6.8, baseY: UPPER_Y }, // D3: GB NE -> Lucas North
  { roomId: 'tepidarium',    minX:  16.1, maxX:  17.5, minZ:  6.8, maxZ:  9.6, baseY: UPPER_Y }, // D4: GB SE -> Lucas South

  // === 3. SACRED SPRING VIEWING PASSAGE (DEAD-END! 3 N. WINDOWS W3 -> SPRING) ===
  { roomId: 'sacred_spring', minX: -27.7, maxX: -16.5, minZ: -10.1, maxZ: -6.7, baseY: UPPER_Y },
  // Sacred Spring North Ceremonial Door P1 -> Narrow Priest Offering Ledge ONLY (Y = +1.15m, NO exit/bathing!)
  { roomId: 'sacred_spring', minX: -24.0, maxX: -22.2, minZ: -25.1, maxZ: -24.1, baseY: Y_TEMPLE_COURT, access: 'priest_threshold' },
  { roomId: 'sacred_spring', minX: -24.6, maxX: -21.6, minZ: -24.3, maxZ: -23.3, baseY: Y_TEMPLE_COURT, access: 'priest_threshold' },

  // === 4. TEMPLE PRECINCT OF SULIS MINERVA (Y = +1.15m, SEALED FROM BATHS!) ===
  { roomId: 'temple_precinct', minX: -28.6, maxX: -12.6, minZ: -51.4, maxZ: -25.0, baseY: Y_TEMPLE_COURT },
  { roomId: 'temple_precinct', minX: -55.2, maxX: -12.6, minZ: -55.2, maxZ: -44.2, baseY: Y_TEMPLE_COURT },
  { roomId: 'temple_precinct', minX: -55.2, maxX: -28.0, minZ: -31.8, maxZ: -25.0, baseY: Y_TEMPLE_COURT },
  { roomId: 'temple_precinct', minX: -55.2, maxX: -45.2, minZ: -55.2, maxZ: -25.0, baseY: Y_TEMPLE_COURT },
  // Temple East Stairs ascending West (-28.5 -> -32.0, Y = +1.15m -> +3.35m)
  {
    roomId: 'temple_precinct',
    minX: -32.1,
    maxX: -28.4,
    minZ: -42.4,
    maxZ: -33.6,
    baseY: Y_TEMPLE_COURT,
    ramp: { axis: 'x', fromCoord: -28.5, toCoord: -32.0, fromY: Y_TEMPLE_COURT, toY: Y_TEMPLE_PODIUM },
  },
  // Temple Pronaos Portico (+3.35m) & Cella Threshold (P0)
  { roomId: 'temple_precinct', minX: -35.0, maxX: -31.9, minZ: -42.8, maxZ: -33.2, baseY: Y_TEMPLE_PODIUM },
  { roomId: 'temple_precinct', minX: -36.5, maxX: -34.6, minZ: -39.2, maxZ: -36.8, baseY: Y_TEMPLE_PODIUM, access: 'priest_threshold' },
  // Temple Precinct East Gateway (T1: ONLY connection between Temple Precinct & NE Civic Plaza!)
  { roomId: 'temple_precinct', minX: -13.0, maxX: -11.6, minZ: -40.0, maxZ: -36.0, baseY: Y_TEMPLE_COURT },

  // === 5. NE CIVIC PLAZA, THOLOS, MARKET PORTICO & EXTERIOR STREETS (CIRCLING TO BATHS!) ===
  // Upper West NE Plaza around Tholos & Market Portico (Y = +1.15m)
  { roomId: 'north_plaza', minX: -12.0, maxX: 15.8, minZ: -54.5, maxZ: -18.4, baseY: Y_TEMPLE_COURT },
  // Monumental 4-step N-S Plaza Stairway descending East (X = 15.5 -> 17.8, +1.15m -> +0.45m)
  {
    roomId: 'north_plaza',
    minX: 15.5,
    maxX: 17.8,
    minZ: -54.5,
    maxZ: -18.4,
    baseY: Y_TEMPLE_COURT,
    ramp: { axis: 'x', fromCoord: 15.6, toCoord: 17.7, fromY: Y_TEMPLE_COURT, toY: Y_PLAZA_EAST },
  },
  // Lower East NE Plaza (Y = +0.45m)
  { roomId: 'north_plaza', minX: 17.6, maxX: 44.5, minZ: -54.5, maxZ: -18.4, baseY: Y_PLAZA_EAST },
  // Exterior East Street descending smoothly South from NE Plaza (+0.45m) to South Street (0.00m)!
  {
    roomId: 'north_plaza',
    minX: 41.0,
    maxX: 44.6,
    minZ: -18.6,
    maxZ: -12.0,
    baseY: Y_PLAZA_EAST,
    ramp: { axis: 'z', fromCoord: -18.5, toCoord: -12.2, fromY: Y_PLAZA_EAST, toY: UPPER_Y },
  },
  { roomId: 'south_gym', minX: 41.0, maxX: 44.6, minZ: -12.4, maxZ: 28.5, baseY: UPPER_Y },
  // Exterior Roman South Street (York St. / Stall St. connecting E2 SE Entrance <-> E0 SW Entrance <-> SW Furnace!)
  { roomId: 'south_gym', minX: -53.8, maxX: 44.6, minZ: 23.6, maxZ: 28.5, baseY: UPPER_Y },
  // West Service Approach Lane from South Street North to SW Furnace S2
  { roomId: 'south_gym', minX: -53.8, maxX: -50.8, minZ: 8.5, maxZ: 24.0, baseY: UPPER_Y },

  // === 6. CIRCULAR BATH (FRIGIDARIUM), VESTIBULE, FORECOURT, LATRINE & SOUTH GYM ===
  { roomId: 'frigidarium', minX: -27.7, maxX: -17.2, minZ: -5.9, maxZ: 5.9, baseY: UPPER_Y },
  // South Arcade Portals D5 (West) & D6 (East) into Vestibule
  { roomId: 'frigidarium', minX: -27.2, maxX: -24.2, minZ: 5.7, maxZ: 6.9, baseY: UPPER_Y },
  { roomId: 'frigidarium', minX: -20.5, maxX: -17.6, minZ: 5.7, maxZ: 6.9, baseY: UPPER_Y },
  // South Vestibule (Y = 0.00)
  { roomId: 'south_gym', minX: -27.7, maxX: -17.2, minZ: 6.7, maxZ: 10.1, baseY: UPPER_Y },
  // Main SW Entrance E1 (Vestibule <-> Paved Forecourt) & E0 (Paved Forecourt <-> South Street)
  { roomId: 'south_gym', minX: -24.6, maxX: -22.0, minZ: 9.9, maxZ: 11.1, baseY: UPPER_Y },
  { roomId: 'south_gym', minX: -27.7, maxX: -19.9, minZ: 10.9, maxZ: 23.0, baseY: UPPER_Y },
  { roomId: 'south_gym', minX: -25.4, maxX: -22.2, minZ: 22.8, maxZ: 24.0, baseY: UPPER_Y },
  // Door D9 (Vestibule SE -> Latrine Passage) & Latrine Passage (Y = 0.00)
  { roomId: 'south_gym', minX: -18.8, maxX: -16.6, minZ: 9.9, maxZ: 11.1, baseY: UPPER_Y },
  { roomId: 'south_gym', minX: -19.1, maxX: -14.1, minZ: 10.9, maxZ: 16.8, baseY: UPPER_Y },
  // 4 Stone Steps Descending from Latrine Passage (0.00m) -> Sunken Flushed Latrine (-0.76m!)
  {
    roomId: 'south_gym',
    minX: -18.2,
    maxX: -15.6,
    minZ: 16.5,
    maxZ: 18.2,
    baseY: UPPER_Y,
    ramp: { axis: 'z', fromCoord: 16.6, toCoord: 18.1, fromY: UPPER_Y, toY: Y_LATRINE },
  },
  { roomId: 'south_gym', minX: -19.1, maxX: -14.1, minZ: 18.0, maxZ: 23.0, baseY: Y_LATRINE },
  // Portal G1 (Latrine Passage -> South Outdoor Gym West!)
  { roomId: 'south_gym', minX: -14.3, maxX: -13.1, minZ: 13.8, maxZ: 16.4, baseY: UPPER_Y },
  // Main South Outdoor Roman Gym (Palaestra) & South Colonnaded Portico (Y = 0.00)
  { roomId: 'south_gym', minX: -13.5, maxX: 31.6, minZ: 13.8, maxZ: 22.1, baseY: UPPER_Y },
  // Portal G2 (South Gym East <-> Women's SE Entrance Hall!)
  { roomId: 'south_gym', minX: 31.4, maxX: 32.6, minZ: 15.0, maxZ: 17.8, baseY: UPPER_Y },

  // === 7. MEN'S WEST SUITE (RAISED +0.65m HYPOCAUSTS + 0.00m ROOM N & WEST BATH!) ===
  // Door D7 (Circular Bath SW -> Room L: 3 steps ascending West from 0.00m -> +0.65m!)
  {
    roomId: 'caldarium',
    minX: -29.2,
    maxX: -27.4,
    minZ: 3.9,
    maxZ: 5.8,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: -27.5, toCoord: -29.1, fromY: UPPER_Y, toY: Y_HYP_FLOOR },
  },
  // Room L (Men's West Tepidarium, Y = +0.65m)
  { roomId: 'caldarium', minX: -37.6, maxX: -28.5, minZ: 0.5, maxZ: 5.9, baseY: Y_HYP_FLOOR },
  // Door D11 (Room L -> Oblong Hot Bath, Y = +0.65m)
  { roomId: 'caldarium', minX: -33.2, maxX: -31.0, minZ: -0.5, maxZ: 0.7, baseY: Y_HYP_FLOOR },
  { roomId: 'caldarium', minX: -37.6, maxX: -28.5, minZ: -5.9, maxZ: -0.3, baseY: Y_HYP_FLOOR },
  // Door D10 (Vestibule West "B" -> Attendant/Laconicum Ante: 3 steps up 0.00m -> +0.65m!)
  {
    roomId: 'caldarium',
    minX: -29.2,
    maxX: -27.4,
    minZ: 7.2,
    maxZ: 9.2,
    baseY: UPPER_Y,
    ramp: { axis: 'x', fromCoord: -27.5, toCoord: -29.1, fromY: UPPER_Y, toY: Y_HYP_FLOOR },
  },
  // Door D13 (Room L South "C" -> Laconicum Ante, Y = +0.65m) + Attendant & Laconicum Ante + Laconicum M!
  { roomId: 'caldarium', minX: -34.2, maxX: -32.2, minZ: 5.7, maxZ: 6.9, baseY: Y_HYP_FLOOR },
  { roomId: 'caldarium', minX: -37.6, maxX: -28.5, minZ: 6.7, maxZ: 10.5, baseY: Y_HYP_FLOOR },
  { roomId: 'caldarium', minX: -37.8, maxX: -32.6, minZ: 10.3, maxZ: 16.2, baseY: Y_HYP_FLOOR }, // Circular Laconicum M
  // Door D12 (Room L NW -> Ante Room N: 3 steps descending West from +0.65m -> 0.00m!)
  {
    roomId: 'caldarium',
    minX: -39.0,
    maxX: -37.3,
    minZ: 0.4,
    maxZ: 2.4,
    baseY: Y_HYP_FLOOR,
    ramp: { axis: 'x', fromCoord: -37.4, toCoord: -38.9, fromY: Y_HYP_FLOOR, toY: UPPER_Y },
  },
  // Room N (Ante Room & Passage, Y = 0.00m)
  { roomId: 'caldarium', minX: -44.5, maxX: -38.4, minZ: 0.0, maxZ: 5.9, baseY: UPPER_Y },
  // Door D14 (Room N SW -> Far-West Bath SE Steps, Y = 0.00m)
  { roomId: 'caldarium', minX: -45.6, maxX: -44.3, minZ: 3.4, maxZ: 5.6, baseY: UPPER_Y },
  { roomId: 'caldarium', minX: -51.6, maxX: -45.3, minZ: -3.9, maxZ: 6.4, baseY: UPPER_Y },
  // Door D15 (Room N South -> Caldarium O/P: 3 steps ascending South 0.00m -> +0.65m!)
  {
    roomId: 'caldarium',
    minX: -43.0,
    maxX: -40.8,
    minZ: 5.7,
    maxZ: 7.3,
    baseY: UPPER_Y,
    ramp: { axis: 'z', fromCoord: 5.8, toCoord: 7.2, fromY: UPPER_Y, toY: Y_HYP_FLOOR },
  },
  // Rooms O & P (West Caldarium, Y = +0.65m) + East connector into Laconicum Ante
  { roomId: 'caldarium', minX: -44.5, maxX: -38.4, minZ: 6.7, maxZ: 15.0, baseY: Y_HYP_FLOOR },
  { roomId: 'caldarium', minX: -38.7, maxX: -37.3, minZ: 7.6, maxZ: 9.8, baseY: Y_HYP_FLOOR },

  // === 8. EAST / LUCAS BATH & WOMEN'S EAST SUITE (SEQUENTIAL D -> E -> F!) ===
  { roomId: 'tepidarium', minX: 17.2, maxX: 27.5, minZ: -10.1, maxZ: 10.1, baseY: UPPER_Y },
  { roomId: 'tepidarium', minX: 19.5, maxX: 25.2, minZ: -13.3, maxZ: -9.8, baseY: UPPER_Y }, // Lucas N. Plunge
  { roomId: 'tepidarium', minX: 19.5, maxX: 25.2, minZ:  9.8, maxZ: 13.3, baseY: UPPER_Y }, // Lucas S. Plunge
  // Door D16 (ONLY connection from Lucas Bath -> Women's East Suite: SE corner into Room D!)
  { roomId: 'east_womens', minX: 27.3, maxX: 28.6, minZ: 7.2, maxZ: 9.6, baseY: UPPER_Y },
  // Room D (Women's Apodyterium / Changing Room, Y = 0.00m)
  { roomId: 'east_womens', minX: 28.3, maxX: 40.3, minZ: 6.9, maxZ: 11.1, baseY: UPPER_Y },
  // Door D19 (Room D -> SE Entrance Hall) & SE Entrance Hall (Y = 0.00m) & Street Entry E2!
  { roomId: 'east_womens', minX: 34.2, maxX: 36.8, minZ: 10.9, maxZ: 12.1, baseY: UPPER_Y },
  { roomId: 'east_womens', minX: 32.4, maxX: 40.3, minZ: 11.9, maxZ: 22.1, baseY: UPPER_Y },
  { roomId: 'east_womens', minX: 34.8, maxX: 38.0, minZ: 21.9, maxZ: 23.8, baseY: UPPER_Y }, // E2 Street Entry
  // Door D17 (Room D -> Room E: 3 stone steps ascending North 0.00m -> +0.65m!)
  {
    roomId: 'east_womens',
    minX: 31.2,
    maxX: 33.6,
    minZ: 5.5,
    maxZ: 7.1,
    baseY: UPPER_Y,
    ramp: { axis: 'z', fromCoord: 7.0, toCoord: 5.6, fromY: UPPER_Y, toY: Y_HYP_FLOOR },
  },
  // Room E (Women's Tepidarium & Hippocamp Mosaic, Y = +0.65m)
  { roomId: 'east_womens', minX: 28.3, maxX: 40.3, minZ: 0.0, maxZ: 6.1, baseY: Y_HYP_FLOOR },
  // Door D18 (Room E -> Room F, Y = +0.65m)
  { roomId: 'east_womens', minX: 33.2, maxX: 35.6, minZ: -1.0, maxZ: 0.2, baseY: Y_HYP_FLOOR },
  // Room F (Women's Caldarium, Y = +0.65m) + Twin NE Domed Hot Plunges (West & East of Furnace!)
  { roomId: 'east_womens', minX: 28.3, maxX: 40.3, minZ: -7.4, maxZ: -0.8, baseY: Y_HYP_FLOOR },
  { roomId: 'east_womens', minX: 28.4, maxX: 32.0, minZ: -11.6, maxZ: -7.2, baseY: Y_HYP_FLOOR },
  { roomId: 'east_womens', minX: 36.6, maxX: 40.2, minZ: -11.6, maxZ: -7.2, baseY: Y_HYP_FLOOR },

  // === 9. STAFF-ONLY EXTERIOR SUNKEN FURNACES (S1 NE, S2 SW) & REAL NORTH GREAT DRAIN! ===
  // SW Furnace Stoking Pit (S2: Y = -1.30m) + Exterior Staff Steps down from West Service Lane!
  {
    roomId: 'praefurnium',
    minX: -53.2,
    maxX: -50.2,
    minZ: 10.0,
    maxZ: 12.4,
    baseY: UPPER_Y,
    access: 'staff_only',
    ramp: { axis: 'x', fromCoord: -53.1, toCoord: -50.3, fromY: UPPER_Y, toY: Y_FURNACE_W },
  },
  { roomId: 'praefurnium', minX: -50.3, maxX: -45.3, minZ: 7.9, maxZ: 15.0, baseY: Y_FURNACE_W, access: 'staff_only' },

  // NE Furnace Stoking Yard (S1: Y = -1.52m) + Exterior Staff Steps down from East Street!
  {
    roomId: 'praefurnium',
    minX: 38.2,
    maxX: 41.8,
    minZ: -15.6,
    maxZ: -13.4,
    baseY: Y_PLAZA_EAST,
    access: 'staff_only',
    ramp: { axis: 'x', fromCoord: 41.7, toCoord: 38.3, fromY: Y_PLAZA_EAST, toY: Y_FURNACE_E },
  },
  { roomId: 'praefurnium', minX: 28.5, maxX: 38.5, minZ: -15.8, maxZ: -13.0, baseY: Y_FURNACE_E, access: 'staff_only' },
  { roomId: 'praefurnium', minX: 32.8, maxX: 35.8, minZ: -13.4, maxZ: -8.3, baseY: Y_FURNACE_E, access: 'staff_only' },

  // Real Walkable NORTH Great Drain Culvert (Z = -17.0 m, Y = -2.00 m!) + Inspection Steps from NE Furnace Yard!
  {
    roomId: 'tunnel',
    minX: 33.0,
    maxX: 35.4,
    minZ: -17.5,
    maxZ: -15.4,
    baseY: Y_FURNACE_E,
    access: 'staff_only',
    ramp: { axis: 'z', fromCoord: -15.5, toCoord: -17.0, fromY: Y_FURNACE_E, toY: SUB_Y },
  },
  { roomId: 'tunnel', minX: -12.2, maxX: 35.6, minZ: -17.65, maxZ: -16.35, baseY: SUB_Y, access: 'staff_only' },
];

export interface CircleCollider {
  x: number;
  z: number;
  r: number;
  yMin: number;
  yMax: number;
}

/** Structural piers, Temple Sacrificial Altar & Tholos center colliders (1:1 Knowles Plate I) */
export const COLUMN_POSITIONS: Array<[number, number]> = [
  // Great Bath 12 stepped masonry piers (6 North, 6 South)
  [-12.2, -5.85], [-7.32, -5.85], [-2.44, -5.85], [2.44, -5.85], [7.32, -5.85], [12.2, -5.85],
  [-12.2,  5.85], [-7.32,  5.85], [-2.44,  5.85], [2.44,  5.85], [7.32,  5.85], [12.2,  5.85],
  // Temple Precinct Great Sacrificial Altar
  [-22.0, -38.0],
  // Freestanding Corinthian Tholos center in NE Civic Plaza
  [9.5, -32.0],
];

/** Oil & Strigil Grooming Alcoves inside Men's Room L (+0.65m) & Women's Room E (+0.65m) */
export const OIL_ALCOVES = [
  { id: 'alcove_oil_1', x: 38.8, z: 1.5,  y: Y_HYP_FLOOR, rotY: -Math.PI / 2, benchX: 37.6, benchZ: 1.5 },
  { id: 'alcove_oil_2', x: 38.8, z: 4.8,  y: Y_HYP_FLOOR, rotY: -Math.PI / 2, benchX: 37.6, benchZ: 4.8 },
  { id: 'alcove_oil_3', x: -36.0, z: 3.8, y: Y_HYP_FLOOR, rotY: Math.PI / 2,  benchX: -34.8, benchZ: 3.8 },
];

/** Changing Cubby Racks in Great Bath North Exedra & Women's East Apodyterium Room D */
export const CUBBY_RACKS = [
  { index: 0, x: -2.0, z: -12.5, rotY: 0 },
  { index: 1, x: 29.4, z: 9.2,   rotY: Math.PI / 2 },
  { index: 2, x: 39.2, z: 9.2,   rotY: -Math.PI / 2 },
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

  // Gaius Bathmaster Dais inside Great Bath North-Central Solid Alcove
  if (zone.roomId === 'atrium' && y > -0.4 && y < 0.4) {
    if (x >= GAIUS_DAIS.minX && x <= GAIUS_DAIS.maxX && z >= GAIUS_DAIS.minZ && z <= GAIUS_DAIS.maxZ) {
      return GAIUS_DAIS.topY;
    }
  }

  // Sunken thermal pools relative to their local room rim elevation
  if (zone.roomId !== 'praefurnium' && zone.roomId !== 'tunnel' && zone.roomId !== 'temple_precinct' && zone.roomId !== 'north_plaza') {
    for (const p of POOLS) {
      if (!isInsidePool2D(p, x, z)) continue;
      const rimY = p.roomId === 'caldarium' && p.id === 'caldarium_west' ? Y_HYP_FLOOR
        : p.roomId === 'east_womens' ? Y_HYP_FLOOR : UPPER_Y;
      const depth = rimY - p.floorY;

      if (p.circle) {
        const dist = Math.hypot(x - p.circle.cx, z - p.circle.cz);
        const edgeDist = p.circle.radius - dist;
        const margin = 1.05;
        const depthFrac = Math.min(1.0, Math.max(0.22, edgeDist / margin));
        return rimY - depth * depthFrac;
      }
      if (p.stepSide === 'all') {
        const edgeDist = Math.min(x - p.minX, p.maxX - x, z - p.minZ, p.maxZ - z);
        const margin = 1.35;
        const depthFrac = Math.min(1.0, Math.max(0.18, edgeDist / margin));
        return rimY - depth * depthFrac;
      }
      const margin = 0.95;
      let depthFrac = 1.0;
      if (p.stepSide === 'south' && z > p.maxZ - margin) depthFrac = Math.max(0.25, (p.maxZ - z) / margin);
      else if (p.stepSide === 'north' && z < p.minZ + margin) depthFrac = Math.max(0.25, (z - p.minZ) / margin);
      else if (p.stepSide === 'east' && x > p.maxX - margin) depthFrac = Math.max(0.25, (p.maxX - x) / margin);
      else if (p.stepSide === 'west' && x < p.minX + margin) depthFrac = Math.max(0.25, (x - p.minX) / margin);
      return rimY - depth * depthFrac;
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
      if (diff < 1.35 && diff < bestDiff) {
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
  // Real Walkable North Great Drain Culvert
  if (y < -1.65 && z >= -18.0 && z <= -16.0 && x >= -13.0 && x <= 36.5) return 'tunnel';
  // Exterior Sunken Staff Furnaces (S1 NE & S2 SW)
  if (y < -0.9 && ((x >= 27.5 && x <= 42.0 && z >= -16.5 && z <= -7.7) || (x >= -53.5 && x <= -44.9 && z >= 7.5 && z <= 15.5))) {
    return 'praefurnium';
  }
  if (z <= -24.6 && x <= -12.3) return 'temple_precinct';
  if (z <= -16.8 && x > -12.3) return 'north_plaza';
  if (z >= -24.6 && z <= -6.3 && x >= -33.7 && x <= -12.3) return 'sacred_spring';
  if (x >= -16.8 && x <= 16.8 && z >= -13.6 && z <= 13.6) return 'atrium';
  if (x >= -28.1 && x < -16.8 && z >= -6.3 && z <= 6.3) return 'frigidarium';
  if (x < -28.1 && z > -7.0 && z <= 17.5) return 'caldarium';
  if (x > 16.8 && x <= 27.9 && z >= -13.6 && z <= 13.6) return 'tepidarium';
  if (x > 27.9 && x <= 40.7 && z >= -13.2 && z <= 22.5) return 'east_womens';
  if (z >= 6.3 || x > 40.7) return 'south_gym';
  return 'atrium';
}

export function getPoolAt(x: number, y: number, z: number): PoolRect | null {
  if (y < -1.6) return null;
  for (const p of POOLS) {
    if (isInsidePool2D(p, x, z)) return p;
  }
  return null;
}
