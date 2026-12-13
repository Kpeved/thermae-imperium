import * as THREE from 'three';
import { AssetBank, CharModelName } from '../core/assets';
import { SoundEngine } from '../core/audio';
import { NpcGender, NpcRole, NpcState, RoomId, ServusOrder } from '../types';
import {
  evaluateZoneFloorY,
  findWalkableFloor,
  GAIUS_DAIS,
  getRoomAt,
  isInsidePool2D,
  OIL_ALCOVES,
  POOLS,
  SUB_Y,
  UPPER_Y,
  WALK_ZONES,
  Y_FURNACE_E,
  Y_FURNACE_W,
  Y_HYP_FLOOR,
  Y_LATRINE,
  Y_PLAZA_EAST,
  Y_TEMPLE_COURT,
  Y_TEMPLE_PODIUM,
} from '../world/blueprint';
import { BathhouseWorld } from '../world/bathhouse';
import { PlayerController } from './player';

export interface WitnessEvent {
  npc: RomanNpc;
  reason: string;
  severity: 'minor' | 'major';
}

export type NpcActivityFocus = 'bath' | 'gym' | 'worship' | 'priest' | 'plaza' | 'spring_view';
export type NavAccessLevel = 'public' | 'priest' | 'staff';

export interface RomanNpc {
  id: string;
  name: string;
  role: NpcRole;
  gender: NpcGender;
  activityFocus?: NpcActivityFocus;
  modelName: CharModelName;
  root: THREE.Object3D;
  visualRoot: THREE.Object3D;
  contactShadow: THREE.Mesh;
  headBone?: THREE.Object3D;
  mixer: THREE.AnimationMixer;
  actions: Map<string, THREE.AnimationAction>;
  currentClip: string;

  position: THREE.Vector3;
  yaw: number;
  roomId: RoomId;
  state: NpcState;
  stateTimer: number;
  exercisePhase: number;
  exerciseStation?: 'trigon' | 'wrestle' | 'portico';

  // Waypoint navigation
  path: THREE.Vector3[];
  moveSpeed: number;

  // Bathing / VIP / Health / Poison / Heat
  satisfaction: number; // 0..100
  heatStress: number;   // 0..100 (>=100 -> heatstroke collapse & death!)
  poisonTimer: number;  // >0 ticking down to silent poison collapse
  poisoned: boolean;
  entryFeePaid: boolean;
  groomed: boolean;
  wantsGrooming: boolean;
  assignedCubbyId: string | null;
  targetPoolId: string | null;
  targetAlcoveId: string | null;
  targetActivity: 'bath' | 'gym' | 'worship' | 'priest' | 'plaza' | 'spring_view' | null;
  purseValue: number;
  corpseLooted: boolean;
  deathCause: 'none' | 'blade' | 'overheat' | 'drown' | 'poison';

  // Stealth & Witness AI
  awareness: number; // 0..100
  witnessedCrime: string | null;
  discoveredEvidence: Set<string>;
  servusOrder?: ServusOrder;
  servusIndex?: number;
  isContractTarget?: boolean;
  isAmbient?: boolean;
  guardInspectPoints?: THREE.Vector3[];
  guardFoundMinor?: boolean;
  guardBribed?: boolean;
}

const PLEBEIAN_NAMES = [
  'Marcus Fabius',
  'Lucius Valerius',
  'Titus Claudius',
  'Publius Cornelius',
  'Quintus Horatius',
  'Sextus Aurelius',
  'Gnaeus Domitius',
  'Decimus Junius',
];

const FEMALE_NAMES = [
  'Aurelia Severa',
  'Claudia Antonia',
  'Flavia Domitilla',
  'Julia Crispina',
  'Valeria Prisca',
  'Cornelia Sabina',
  'Livia Drusilla',
  'Octavia Minor',
];

const MERCHANT_NAMES = [
  'Aulus Vettius (Silk Merchant)',
  'Cassius Longinus (Wine Trader)',
  'Numerius Popidius (Olive Magnate)',
  'Flavius Sabinus (Spice Importer)',
];

// Rich Roman matron stola dye palettes (deep crimson, saffron gold, teal, plum)
const FEMALE_STOLA_PALETTES: Array<{ main: number; accent: number }> = [
  { main: 0x9b2234, accent: 0xd6a957 }, // Deep crimson & gold trim
  { main: 0xd89a2c, accent: 0x7b1e2c }, // Saffron gold & wine trim
  { main: 0x1e6f78, accent: 0xd4a85a }, // Imperial teal & ochre trim
  { main: 0x6c2b5e, accent: 0xd7ae64 }, // Roman plum & gold trim
];

// ==============================================================================
// TRUE 1:1 AQUAE SULIS v3 NAVIGATION GRAPH (STRICTLY ALONG 29 VERIFIED OPENINGS!)
//   - ZERO edge between Temple Precinct & Sacred Spring East or Great Bath!
//   - ZERO edge through Great Bath South Alcove, W/E center walls, CB North wall, or Lucas E. center wall!
//   - Priests ONLY cross P0 (Temple Cella) & P1 (Sacred Spring N. Offering Ledge)!
//   - Staff ONLY enter Exterior Sunken Furnaces (S1 NE, S2 SW) & North Great Drain!
// ==============================================================================
export const NAV_NODES: Record<string, THREE.Vector3> = {
  // Temple Precinct (Y = +1.15m) & Temple Podium (Y = +3.35m) — SEALED from Baths except via T1!
  gate: new THREE.Vector3(-12.3, Y_TEMPLE_COURT, -38.0), // T1 East Sanctuary Gate
  precinct_e: new THREE.Vector3(-16.5, Y_TEMPLE_COURT, -38.0),
  precinct_altar: new THREE.Vector3(-19.5, Y_TEMPLE_COURT, -38.0),
  precinct_pronaos: new THREE.Vector3(-33.4, Y_TEMPLE_PODIUM, -38.0),
  temple_cella_p0: new THREE.Vector3(-35.4, Y_TEMPLE_PODIUM, -38.0), // Priests only (P0)
  precinct_s: new THREE.Vector3(-23.1, Y_TEMPLE_COURT, -26.2),
  spring_priest_p1: new THREE.Vector3(-23.1, Y_TEMPLE_COURT, -23.7), // Priests only (P1, dead-end!)

  // NE Tholos Civic Plaza (+1.15m West -> +0.45m East) & Exterior Connecting Streets (0.00m)
  plaza_gate: new THREE.Vector3(-9.5, Y_TEMPLE_COURT, -38.0),
  plaza_tholos_w: new THREE.Vector3(3.5, Y_TEMPLE_COURT, -32.0),
  plaza_tholos_s: new THREE.Vector3(9.5, Y_TEMPLE_COURT, -24.5),
  plaza_market: new THREE.Vector3(-5.0, Y_TEMPLE_COURT, -24.5),
  plaza_e_mid: new THREE.Vector3(30.0, Y_PLAZA_EAST, -24.5),
  east_street_n: new THREE.Vector3(42.6, Y_PLAZA_EAST, -14.5),
  east_street_se: new THREE.Vector3(42.6, UPPER_Y, 25.8),
  south_street_e2: new THREE.Vector3(36.4, UPPER_Y, 25.8), // Outside E2 SE Entrance Hall
  south_street_e0: new THREE.Vector3(-23.8, UPPER_Y, 25.8), // Outside E0 SW Paved Forecourt

  // Sacred Spring Dead-End South Viewing Passage (Y = 0.00m, entered ONLY via D1 -> 3 Windows W3!)
  spring_pass_e: new THREE.Vector3(-18.8, UPPER_Y, -8.2),
  spring_pass_w: new THREE.Vector3(-23.2, UPPER_Y, -8.8),

  // Great Bath Basilica Hall Perimeter Ambulatory (Y = 0.00m, 4 Corner Portals D1-D4 ONLY!)
  great_nw: new THREE.Vector3(-14.4, UPPER_Y, -8.2),
  great_n: new THREE.Vector3(0.0, UPPER_Y, -8.2),
  great_ne: new THREE.Vector3(14.4, UPPER_Y, -8.2),
  great_w: new THREE.Vector3(-14.4, UPPER_Y, 0.0),
  great_e: new THREE.Vector3(14.4, UPPER_Y, 0.0),
  great_sw: new THREE.Vector3(-14.4, UPPER_Y, 8.2),
  great_s: new THREE.Vector3(0.0, UPPER_Y, 8.2),
  great_se: new THREE.Vector3(14.4, UPPER_Y, 8.2),

  // SW Forecourt (E0->E1), Vestibule, Latrine (-0.76m) & South Outdoor Roman Gym (G1->G2)
  forecourt_n: new THREE.Vector3(-23.3, UPPER_Y, 12.2),
  vest_c: new THREE.Vector3(-23.3, UPPER_Y, 8.4),
  vest_w: new THREE.Vector3(-26.0, UPPER_Y, 8.2),
  vest_e: new THREE.Vector3(-18.6, UPPER_Y, 8.2),
  latrine_pass: new THREE.Vector3(-17.4, UPPER_Y, 14.8),
  latrine_floor: new THREE.Vector3(-16.6, Y_LATRINE, 19.8),
  gym_trigon: new THREE.Vector3(-5.0, UPPER_Y, 15.8),
  gym_c: new THREE.Vector3(7.2, UPPER_Y, 15.8),
  gym_wrestle: new THREE.Vector3(18.0, UPPER_Y, 15.8),
  gym_portico: new THREE.Vector3(7.2, UPPER_Y, 20.4),

  // Men's Circular Bath (0.00m) & West Heated Suite (+0.65m Hypocausts & 0.00m Room N/Far-West Bath)
  frig_sw: new THREE.Vector3(-26.0, UPPER_Y, 4.85),
  frig_se: new THREE.Vector3(-18.6, UPPER_Y, 4.85),
  frig_e: new THREE.Vector3(-17.8, UPPER_Y, 0.0),
  cald_door_e: new THREE.Vector3(-26.8, UPPER_Y, 4.85), // East of D7 (door_caldarium)
  cald_door_w: new THREE.Vector3(-29.4, Y_HYP_FLOOR, 4.85), // West of D7 inside Room L
  west_l: new THREE.Vector3(-32.8, Y_HYP_FLOOR, 3.2),
  west_oblong: new THREE.Vector3(-32.1, Y_HYP_FLOOR, -0.8),
  west_lac_ante: new THREE.Vector3(-33.2, Y_HYP_FLOOR, 8.4),
  west_lac: new THREE.Vector3(-35.2, Y_HYP_FLOOR, 11.8),
  west_ante: new THREE.Vector3(-41.8, UPPER_Y, 3.2),
  west_bath: new THREE.Vector3(-45.7, UPPER_Y, 4.5),
  west_cald: new THREE.Vector3(-41.5, Y_HYP_FLOOR, 8.8),

  // Women's Wing — East / Lucas Bath (0.00m) & Sequential Suite (D 0.00m -> E +0.65m -> F +0.65m)
  tep_nw: new THREE.Vector3(18.2, UPPER_Y, -8.2),
  tep_w: new THREE.Vector3(18.2, UPPER_Y, 0.0),
  tep_sw: new THREE.Vector3(18.2, UPPER_Y, 8.2),
  tep_n: new THREE.Vector3(22.35, UPPER_Y, -8.2),
  tep_s: new THREE.Vector3(22.35, UPPER_Y, 8.2),
  womens_d: new THREE.Vector3(32.4, UPPER_Y, 8.4),
  womens_se: new THREE.Vector3(36.4, UPPER_Y, 16.4),
  womens_e: new THREE.Vector3(32.4, Y_HYP_FLOOR, 3.2),
  womens_door_s: new THREE.Vector3(34.4, Y_HYP_FLOOR, 0.8), // South of D18 (door_womens_caldarium)
  womens_door_n: new THREE.Vector3(34.4, Y_HYP_FLOOR, -1.6), // North of D18 inside Room F
  womens_f: new THREE.Vector3(34.4, Y_HYP_FLOOR, -5.4),

  // Staff-Only Exterior Sunken Furnaces (S2 SW -1.30m, S1 NE -1.52m) & North Great Drain (-2.00m)
  praef_w: new THREE.Vector3(-48.4, Y_FURNACE_W, 11.2),
  praef_e_yard: new THREE.Vector3(34.3, Y_FURNACE_E, -14.5),
  praef_e: new THREE.Vector3(34.3, Y_FURNACE_E, -11.2),
  drain_e: new THREE.Vector3(34.3, SUB_Y, -17.0),
  drain_w: new THREE.Vector3(-10.5, SUB_Y, -17.0),
};

// Internal doorway & monument-clearance helper nodes for 100% wall-free Dijkstra routing
const EXTRA_NAV_NODES: Record<string, THREE.Vector3> = {
  precinct_altar_s: new THREE.Vector3(-20.0, Y_TEMPLE_COURT, -34.8),
  precinct_altar_sw: new THREE.Vector3(-25.6, Y_TEMPLE_COURT, -34.8),
  precinct_steps_bot: new THREE.Vector3(-27.8, Y_TEMPLE_COURT, -38.0),
  plaza_nw: new THREE.Vector3(-4.0, Y_TEMPLE_COURT, -38.0),
  plaza_tholos_n: new THREE.Vector3(9.5, Y_TEMPLE_COURT, -40.0),
  plaza_steps_nw: new THREE.Vector3(15.0, Y_TEMPLE_COURT, -39.0),
  plaza_steps_w: new THREE.Vector3(15.0, Y_TEMPLE_COURT, -24.5),
  plaza_steps_e: new THREE.Vector3(18.5, Y_PLAZA_EAST, -24.5),
  plaza_se: new THREE.Vector3(42.6, Y_PLAZA_EAST, -20.0),
  east_street_mid: new THREE.Vector3(42.6, UPPER_Y, 4.0),
  south_street_mid: new THREE.Vector3(8.0, UPPER_Y, 25.8),
  south_street_sw: new THREE.Vector3(-52.2, UPPER_Y, 25.8),
  west_lane_s2: new THREE.Vector3(-52.2, UPPER_Y, 11.2),
  forecourt_s: new THREE.Vector3(-23.8, UPPER_Y, 21.8),
  gym_w: new THREE.Vector3(-11.5, UPPER_Y, 15.6),
  gym_e: new THREE.Vector3(29.5, UPPER_Y, 16.2),
  west_att_e: new THREE.Vector3(-29.6, Y_HYP_FLOOR, 8.2),
  west_oblong_door: new THREE.Vector3(-32.1, Y_HYP_FLOOR, 0.1),
  west_ante_door: new THREE.Vector3(-38.0, 0.32, 1.4),
  west_bath_door: new THREE.Vector3(-45.2, UPPER_Y, 4.5),
  west_cald_door: new THREE.Vector3(-41.9, 0.32, 6.3),
  tep_se: new THREE.Vector3(26.4, UPPER_Y, 8.4),
  womens_d_w: new THREE.Vector3(29.8, UPPER_Y, 8.4),
  womens_d_e: new THREE.Vector3(35.5, UPPER_Y, 9.2),
  womens_f_plunge_w: new THREE.Vector3(30.2, Y_HYP_FLOOR, -7.2),
  womens_f_plunge_e: new THREE.Vector3(38.4, Y_HYP_FLOOR, -7.2),
};

const ALL_NAV_NODES: Record<string, THREE.Vector3> = {
  ...NAV_NODES,
  ...EXTRA_NAV_NODES,
};

type EdgeAccessRule = 'public' | 'priests_only' | 'staff_only';

// Every single edge verified against the 29 Knowles Plate I openings & WALK_ZONES in blueprint.ts!
const NAV_EDGES: Array<[string, string, number?, EdgeAccessRule?]> = [
  // 1. Temple Precinct (SEALED from Baths! ONLY exits East via T1 'gate'!)
  ['gate', 'precinct_e'],
  ['precinct_e', 'precinct_altar'],
  ['precinct_altar', 'precinct_altar_s'],
  ['precinct_altar_s', 'precinct_altar_sw'],
  ['precinct_altar_sw', 'precinct_steps_bot'],
  ['precinct_steps_bot', 'precinct_pronaos'],
  ['precinct_pronaos', 'temple_cella_p0', 1.0, 'priests_only'], // P0 Temple Cella
  ['precinct_altar_s', 'precinct_s'],
  ['precinct_s', 'spring_priest_p1', 1.0, 'priests_only'], // P1 Sacred Spring Priest Offering Ledge (DEAD-END!)

  // 2. NE Civic Plaza -> Monumental Stairs -> East Street -> South Street (Public perimeter route T1 <-> E2 <-> E0!)
  ['gate', 'plaza_gate'],
  ['plaza_gate', 'plaza_nw'],
  ['plaza_nw', 'plaza_market'],
  ['plaza_market', 'plaza_tholos_s'],
  ['plaza_nw', 'plaza_tholos_w'],
  ['plaza_tholos_w', 'plaza_tholos_s'],
  ['plaza_nw', 'plaza_tholos_n'],
  ['plaza_tholos_n', 'plaza_steps_nw'],
  ['plaza_steps_nw', 'plaza_steps_w'],
  ['plaza_tholos_s', 'plaza_steps_w'],
  ['plaza_steps_w', 'plaza_steps_e'],
  ['plaza_steps_e', 'plaza_e_mid'],
  ['plaza_e_mid', 'plaza_se'],
  ['plaza_se', 'east_street_n'],
  ['east_street_n', 'east_street_mid'],
  ['east_street_mid', 'east_street_se'],
  ['east_street_se', 'south_street_e2'],
  ['south_street_e2', 'south_street_mid'],
  ['south_street_mid', 'south_street_e0'],
  ['south_street_e0', 'south_street_sw'],
  ['south_street_sw', 'west_lane_s2'],

  // 3. Main Bath House Entrances (E0 -> E1 SW Forecourt & E2 SE Hall), Vestibule, Latrine & South Gym (G1, G2)
  ['south_street_e0', 'forecourt_s'], // E0
  ['forecourt_s', 'forecourt_n'],
  ['forecourt_n', 'vest_c'], // E1
  ['vest_c', 'vest_w'],
  ['vest_c', 'vest_e'],
  ['vest_e', 'latrine_pass'], // D9
  ['latrine_pass', 'latrine_floor'], // 4 Latrine steps
  ['latrine_pass', 'gym_w'], // G1
  ['gym_w', 'gym_trigon'],
  ['gym_trigon', 'gym_c'],
  ['gym_c', 'gym_wrestle'],
  ['gym_wrestle', 'gym_e'],
  ['gym_c', 'gym_portico'], // Clear span between dwarf-wall columns
  ['gym_e', 'womens_se'], // G2
  ['south_street_e2', 'womens_se'], // E2

  // 4. Great Bath Perimeter Ambulatory & 4 Corner Portals (D1, D2, D3, D4 ONLY — all 6 exedrae & center W/E walls SOLID!)
  ['great_nw', 'great_n'],
  ['great_n', 'great_ne'],
  ['great_nw', 'great_w'],
  ['great_w', 'great_sw'],
  ['great_ne', 'great_e'],
  ['great_e', 'great_se'],
  ['great_sw', 'great_s'],
  ['great_s', 'great_se'],
  ['great_nw', 'spring_pass_e'], // D1 -> Dead-End Sacred Spring Viewing Passage (3 Windows W3!)
  ['spring_pass_e', 'spring_pass_w'],
  ['great_sw', 'vest_e'], // D2 -> South Vestibule
  ['great_ne', 'tep_nw'], // D3 -> Lucas North
  ['great_se', 'tep_sw'], // D4 -> Lucas South

  // 5. Circular Bath (D5, D6 South Arcade ONLY — North & East walls SOLID!) & Men's West Suite (D7, D10-D15)
  ['vest_w', 'frig_sw'], // D5
  ['vest_e', 'frig_se'], // D6
  ['frig_se', 'frig_e'],
  ['frig_sw', 'cald_door_e'],
  ['cald_door_e', 'cald_door_w'], // D7 (door_caldarium: 3 steps up 0.00m -> +0.65m!)
  ['cald_door_w', 'west_l'],
  ['vest_w', 'west_att_e'], // D10 (3 steps up 0.00m -> +0.65m)
  ['west_att_e', 'west_lac_ante'],
  ['west_l', 'west_oblong_door'], // D11
  ['west_oblong_door', 'west_oblong'],
  ['west_l', 'west_lac_ante'], // D13
  ['west_lac_ante', 'west_lac'], // Circular Domed Laconicum M
  ['west_l', 'west_ante_door'], // D12 (3 steps down +0.65m -> 0.00m)
  ['west_ante_door', 'west_ante'],
  ['west_ante', 'west_bath_door'], // D14
  ['west_bath_door', 'west_bath'],
  ['west_ante', 'west_cald_door'], // D15 (3 steps up 0.00m -> +0.65m)
  ['west_cald_door', 'west_cald'],
  ['west_cald', 'west_lac_ante'], // East connector between O/P & Laconicum Ante

  // 6. East / Lucas Bath & Women's East Suite (STRICT SEQUENTIAL D16 -> D -> D17 -> E -> D18 -> F; Lucas East wall SOLID!)
  ['tep_nw', 'tep_w'],
  ['tep_w', 'tep_sw'],
  ['tep_nw', 'tep_n'],
  ['tep_sw', 'tep_s'],
  ['tep_s', 'tep_se'],
  ['tep_se', 'womens_d_w'], // D16 (ONLY connection from Lucas Bath into Women's East Suite!)
  ['womens_d_w', 'womens_d'],
  ['womens_d', 'womens_d_e'],
  ['womens_d_e', 'womens_se'], // D19
  ['womens_d', 'womens_e'], // D17 (3 steps up 0.00m -> +0.65m!)
  ['womens_e', 'womens_door_s'],
  ['womens_door_s', 'womens_door_n'], // D18 (door_womens_caldarium!)
  ['womens_door_n', 'womens_f'],
  ['womens_f', 'womens_f_plunge_w'],
  ['womens_f', 'womens_f_plunge_e'],

  // 7. Staff-Only Exterior Sunken Furnaces (S2 SW, S1 NE) & Real North Great Drain Culvert!
  ['west_lane_s2', 'praef_w', 1.0, 'staff_only'], // S2 SW Furnace
  ['east_street_n', 'praef_e_yard', 1.0, 'staff_only'], // NE Furnace Yard steps
  ['praef_e_yard', 'praef_e', 1.0, 'staff_only'], // S1 NE Furnace
  ['praef_e_yard', 'drain_e', 1.0, 'staff_only'], // Drain inspection steps
  ['drain_e', 'drain_w', 1.0, 'staff_only'], // North Great Drain Culvert (Z = -17.0, Y = -2.00)
];

const NAV_ADJ: Map<string, Array<{ to: string; cost: number; access: EdgeAccessRule }>> = new Map();
for (const key of Object.keys(ALL_NAV_NODES)) {
  NAV_ADJ.set(key, []);
}
for (const [a, b, mult, access] of NAV_EDGES) {
  const va = ALL_NAV_NODES[a];
  const vb = ALL_NAV_NODES[b];
  if (!va || !vb) continue;
  const dist = va.distanceTo(vb) * (mult ?? 1.0);
  const rule: EdgeAccessRule = access ?? 'public';
  NAV_ADJ.get(a)!.push({ to: b, cost: dist, access: rule });
  NAV_ADJ.get(b)!.push({ to: a, cost: dist, access: rule });
}

function canUseEdge(edgeAccess: EdgeAccessRule, actorAccess: NavAccessLevel): boolean {
  if (edgeAccess === 'public') return true;
  if (edgeAccess === 'priests_only') return actorAccess === 'priest';
  if (edgeAccess === 'staff_only') return actorAccess === 'staff';
  return false;
}

function getNavZoneAndCandidates(pos: THREE.Vector3): { zone: string; candidates: string[] } {
  const { x, y, z } = pos;
  const room = getRoomAt(x, y, z);

  if (room === 'tunnel' || y < -1.65) {
    return { zone: 'north_drain', candidates: ['drain_e', 'drain_w'] };
  }
  if (room === 'praefurnium') {
    if (x < 0) return { zone: 'praef_sw', candidates: ['praef_w'] };
    return { zone: 'praef_ne', candidates: ['praef_e_yard', 'praef_e'] };
  }

  switch (room) {
    case 'temple_precinct':
      if (x < -34.7) return { zone: 'temple_cella', candidates: ['temple_cella_p0'] };
      if (x < -31.5 && y > 2.0) return { zone: 'temple_pronaos', candidates: ['precinct_pronaos'] };
      if (z > -29.0) return { zone: 'temple_south', candidates: ['precinct_s', 'precinct_altar_s'] };
      return {
        zone: 'temple_court',
        candidates: ['gate', 'precinct_e', 'precinct_altar', 'precinct_altar_s', 'precinct_altar_sw', 'precinct_steps_bot'],
      };
    case 'north_plaza':
      if (x > 40.7 && z > -18.5) return { zone: 'east_street_n', candidates: ['east_street_n', 'plaza_se'] };
      if (x > 16.8) return { zone: 'plaza_east', candidates: ['plaza_steps_e', 'plaza_e_mid', 'plaza_se'] };
      if (x < -1.0) return { zone: 'plaza_west', candidates: ['plaza_gate', 'plaza_nw', 'plaza_market'] };
      return {
        zone: 'plaza_tholos',
        candidates: ['plaza_tholos_w', 'plaza_tholos_s', 'plaza_tholos_n', 'plaza_steps_nw', 'plaza_steps_w'],
      };
    case 'sacred_spring':
      if (z < -15.0) return { zone: 'spring_priest_ledge', candidates: ['spring_priest_p1'] };
      return { zone: 'spring_passage', candidates: ['spring_pass_e', 'spring_pass_w'] };
    case 'atrium':
      return {
        zone: 'atrium_main',
        candidates: ['great_nw', 'great_n', 'great_ne', 'great_w', 'great_e', 'great_sw', 'great_s', 'great_se'],
      };
    case 'frigidarium':
      return { zone: 'frig_main', candidates: ['frig_sw', 'frig_se', 'frig_e', 'cald_door_e'] };
    case 'caldarium':
      if (x < -44.9) return { zone: 'west_bath', candidates: ['west_bath', 'west_bath_door'] };
      if (x <= -38.0 && z >= 6.3) return { zone: 'west_cald', candidates: ['west_cald', 'west_cald_door'] };
      if (x <= -38.0) return { zone: 'west_ante', candidates: ['west_ante', 'west_ante_door', 'west_bath_door', 'west_cald_door'] };
      if (z < 0.1) return { zone: 'west_oblong', candidates: ['west_oblong', 'west_oblong_door'] };
      if (z >= 10.5) return { zone: 'west_lac', candidates: ['west_lac', 'west_lac_ante'] };
      if (z >= 6.3) return { zone: 'west_lac_ante', candidates: ['west_lac_ante', 'west_att_e'] };
      return { zone: 'west_l', candidates: ['cald_door_w', 'west_l', 'west_oblong_door', 'west_ante_door'] };
    case 'south_gym':
      if (x > 40.7) return { zone: 'east_street', candidates: ['east_street_n', 'east_street_mid', 'east_street_se'] };
      if (x < -50.6) return { zone: 'west_lane', candidates: ['west_lane_s2', 'south_street_sw'] };
      if (z > 23.4) return { zone: 'south_street', candidates: ['south_street_e2', 'south_street_mid', 'south_street_e0', 'south_street_sw'] };
      if (x < -16.8 && z < 10.5) return { zone: 'vestibule', candidates: ['vest_c', 'vest_w', 'vest_e'] };
      if (x < -19.5) return { zone: 'forecourt', candidates: ['forecourt_n', 'forecourt_s'] };
      if (x < -13.7 && z > 17.5) return { zone: 'latrine_floor', candidates: ['latrine_floor', 'latrine_pass'] };
      if (x < -13.7) return { zone: 'latrine_pass', candidates: ['latrine_pass'] };
      if (z > 18.3) return { zone: 'gym_portico', candidates: ['gym_portico'] };
      return { zone: 'gym_yard', candidates: ['gym_w', 'gym_trigon', 'gym_c', 'gym_wrestle', 'gym_e'] };
    case 'tepidarium':
      return {
        zone: 'tepidarium',
        candidates: ['tep_nw', 'tep_w', 'tep_sw', 'tep_n', 'tep_s', 'tep_se'],
      };
    case 'east_womens':
      if (z < -0.4) return { zone: 'womens_f', candidates: ['womens_door_n', 'womens_f', 'womens_f_plunge_w', 'womens_f_plunge_e'] };
      if (z < 6.5) return { zone: 'womens_e', candidates: ['womens_e', 'womens_door_s'] };
      if (z < 11.5) return { zone: 'womens_d', candidates: ['womens_d_w', 'womens_d', 'womens_d_e'] };
      return { zone: 'womens_se', candidates: ['womens_se'] };
    default:
      return { zone: 'atrium_main', candidates: ['great_n', 'great_s', 'great_w', 'great_e'] };
  }
}

export class NpcManager {
  public npcs: RomanNpc[] = [];
  private assets: AssetBank;
  private world: BathhouseWorld;
  private sound: SoundEngine;
  private scene: THREE.Scene;
  private idCounter = 1;
  private nameIdx = 0;
  private femaleNameIdx = 0;

  // Callbacks to main controller
  public onGuestPaid?: (amount: number, tip: number, guestName: string) => void;
  public onWitnessEscaped?: (npc: RomanNpc, reason: string) => void;
  public onNpcDied?: (npc: RomanNpc) => void;
  public onGuardCaughtRedHanded?: (reason: string) => void;
  public onGuardFoundMinor?: (guard: RomanNpc, clue: string) => void;
  public onToast?: (msg: string, tone?: 'normal' | 'warn' | 'danger' | 'skill') => void;

  constructor(scene: THREE.Scene, assets: AssetBank, world: BathhouseWorld, sound: SoundEngine) {
    this.scene = scene;
    this.assets = assets;
    this.world = world;
    this.sound = sound;
  }

  public clearAllExceptPermanent(): void {
    const keep: RomanNpc[] = [];
    for (const n of this.npcs) {
      if (n.role === 'gaius') {
        keep.push(n);
      } else {
        this.scene.remove(n.root);
      }
    }
    this.npcs = keep;
  }

  private applyFemaleStyling(sceneObj: THREE.Object3D, paletteIdx: number): void {
    sceneObj.scale.set(0.94, 0.93, 0.94);
    const palette = FEMALE_STOLA_PALETTES[paletteIdx % FEMALE_STOLA_PALETTES.length];

    const tintMaterial = (mat: THREE.Material): THREE.Material => {
      if (!(mat instanceof THREE.MeshStandardMaterial)) return mat;
      const mName = (mat.name || '').toLowerCase();
      // Keep skin, hair, leather, bronze/gold/steel metals & wood 100% intact!
      if (
        mName.includes('skin') ||
        mName.includes('hair') ||
        mName.includes('leather') ||
        mName.includes('bronze') ||
        mName.includes('brass') ||
        mName.includes('gold') ||
        mName.includes('wood') ||
        mName.includes('parchment') ||
        mName.includes('steel') ||
        mName.includes('lorica') ||
        mName.includes('crest') ||
        mName.includes('carnelian') ||
        mName.includes('eye')
      ) {
        return mat;
      }
      const isCloth =
        mName.includes('linen') ||
        mName.includes('sash') ||
        mName.includes('saffron') ||
        mName.includes('ochre') ||
        mName.includes('burgundy') ||
        mName.includes('wool') ||
        mName.includes('tunic') ||
        mName.includes('purple') ||
        mName.includes('mantle') ||
        mName.includes('apron') ||
        mName.includes('cloth') ||
        mName.includes('toga') ||
        mName.includes('stola');
      if (!isCloth) return mat;

      const cloned = mat.clone();
      const isAccent =
        mName.includes('sash') ||
        mName.includes('burgundy') ||
        mName.includes('purple') ||
        mName.includes('mantle') ||
        mName.includes('apron');
      cloned.color.setHex(isAccent ? palette.accent : palette.main);
      return cloned;
    };

    sceneObj.traverse((obj) => {
      if (!(obj instanceof THREE.Mesh)) return;
      if (Array.isArray(obj.material)) {
        obj.material = obj.material.map(tintMaterial);
      } else if (obj.material) {
        obj.material = tintMaterial(obj.material);
      }
    });
  }

  public spawnNpc(
    role: NpcRole,
    x: number,
    y: number,
    z: number,
    opts?: {
      name?: string;
      gender?: NpcGender;
      activityFocus?: NpcActivityFocus;
      servusOrder?: ServusOrder;
      servusIndex?: number;
      isContractTarget?: boolean;
      isAmbient?: boolean;
      yaw?: number;
    }
  ): RomanNpc {
    const modelMap: Record<NpcRole, CharModelName> = {
      gaius: 'char_gaius',
      plebeian: 'char_plebeian',
      merchant: 'char_merchant',
      senator: 'char_senator',
      servus: 'char_servus',
      guard: 'char_guard',
    };
    const gender: NpcGender =
      opts?.gender ??
      (role === 'gaius' || role === 'senator' || role === 'guard' || role === 'servus' ? 'male' : 'male');

    const modelName: CharModelName =
      gender === 'female' && role === 'plebeian' ? 'char_merchant' : modelMap[role];
    const loaded = this.assets.cloneCharacter(modelName);

    if (gender === 'female') {
      this.applyFemaleStyling(loaded.scene, this.femaleNameIdx);
    }

    const root = new THREE.Group();
    root.add(loaded.scene);

    // Grounded soft ambient occlusion shadow disc directly under feet so characters never look floating!
    const shadowMat = new THREE.MeshBasicMaterial({
      map: this.assets.contactShadowTex,
      transparent: true,
      opacity: 0.85,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
    });
    const contactShadow = new THREE.Mesh(new THREE.PlaneGeometry(0.92, 0.92), shadowMat);
    contactShadow.rotation.x = -Math.PI / 2;
    contactShadow.position.y = 0.016;
    root.add(contactShadow);

    const headBone = loaded.scene.getObjectByName('Head') ?? undefined;

    root.position.set(x, y, z);
    this.scene.add(root);

    const mixer = new THREE.AnimationMixer(loaded.scene);
    const actions = new Map<string, THREE.AnimationAction>();
    for (const clip of loaded.animations) {
      const action = mixer.clipAction(clip);
      if (clip.name === 'collapse') {
        action.setLoop(THREE.LoopOnce, 1);
        action.clampWhenFinished = true;
      }
      actions.set(clip.name, action);
    }

    const defaultName =
      role === 'gaius'
        ? 'Gaius the Architect'
        : role === 'senator'
          ? 'Senator Marcus Crassus'
          : role === 'servus'
            ? `Servus ${opts?.servusIndex === 1 ? 'Tiro' : 'Felix'}`
            : role === 'guard'
              ? `Watch Optio ${this.idCounter}`
              : gender === 'female'
                ? FEMALE_NAMES[this.femaleNameIdx++ % FEMALE_NAMES.length]
                : role === 'merchant'
                  ? MERCHANT_NAMES[this.nameIdx++ % MERCHANT_NAMES.length]
                  : PLEBEIAN_NAMES[this.nameIdx++ % PLEBEIAN_NAMES.length];

    const npc: RomanNpc = {
      id: `npc_${this.idCounter++}`,
      name: opts?.name ?? defaultName,
      role,
      gender,
      activityFocus: opts?.activityFocus,
      modelName,
      root,
      visualRoot: loaded.scene,
      contactShadow,
      headBone,
      mixer,
      actions,
      currentClip: '',
      position: new THREE.Vector3(x, y, z),
      yaw: opts?.yaw ?? (role === 'gaius' ? 0 : -Math.PI / 2),
      roomId: getRoomAt(x, y, z),
      state: role === 'gaius' ? 'idle' : role === 'servus' ? 'working' : role === 'guard' ? 'inspecting' : 'walking',
      stateTimer: 4 + Math.random() * 5,
      exercisePhase: Math.random() * Math.PI * 2,
      path: [],
      moveSpeed: role === 'guard' ? 2.55 : role === 'servus' ? 2.7 : 2.1,
      satisfaction: role === 'senator' ? 72 : role === 'merchant' ? 76 : 82,
      heatStress: 0,
      poisonTimer: 0,
      poisoned: false,
      entryFeePaid: Boolean(opts?.isAmbient),
      groomed: false,
      wantsGrooming: role === 'merchant' || role === 'senator' || Math.random() < 0.48,
      assignedCubbyId: null,
      targetPoolId: null,
      targetAlcoveId: null,
      targetActivity: null,
      purseValue: role === 'senator' ? 140 : role === 'merchant' ? 55 : role === 'plebeian' ? 22 : 12,
      corpseLooted: false,
      deathCause: 'none',
      awareness: 0,
      witnessedCrime: null,
      discoveredEvidence: new Set<string>(),
      servusOrder: opts?.servusOrder,
      servusIndex: opts?.servusIndex,
      isContractTarget: opts?.isContractTarget,
      isAmbient: opts?.isAmbient,
    };

    root.rotation.y = npc.yaw;
    this.playClip(npc, 'idle');
    this.npcs.push(npc);

    if (role === 'plebeian' || role === 'merchant' || role === 'senator') {
      this.assignGuestInitialPlan(npc);
    } else if (role === 'guard') {
      this.assignGuardPatrol(npc);
    } else if (role === 'servus') {
      this.sendServusToOrder(npc, npc.servusOrder ?? 'atrium');
    }

    return npc;
  }

  public playClip(npc: RomanNpc, name: string): void {
    if (npc.currentClip === name) return;
    const next = npc.actions.get(name) ?? npc.actions.get('idle');
    if (!next) return;
    const prev = npc.actions.get(npc.currentClip);
    next.reset().fadeIn(0.22).play();
    if (prev && prev !== next) prev.fadeOut(0.22);
    npc.currentClip = name;
  }

  public getAccessLevel(npc: RomanNpc): NavAccessLevel {
    if (npc.role === 'servus') return 'staff';
    if (npc.activityFocus === 'priest') return 'priest';
    return 'public';
  }

  public getNearestPublicExit(pos: THREE.Vector3): THREE.Vector3 {
    const room = getRoomAt(pos.x, pos.y, pos.z);
    if (room === 'temple_precinct' || room === 'north_plaza') {
      return NAV_NODES.gate.clone();
    }
    if (pos.x > 16.0) {
      return NAV_NODES.south_street_e2.clone();
    }
    return NAV_NODES.south_street_e0.clone();
  }

  private assignGuestInitialPlan(npc: RomanNpc): void {
    // Immediate specialized ambient plans for South Gym athletes, Temple worshippers, Temple Priests, and NE Plaza merchants
    if (npc.activityFocus === 'gym') {
      this.sendToGymActivity(npc, true);
      return;
    }
    if (npc.activityFocus === 'priest') {
      this.sendToPriestDuty(npc, true);
      return;
    }
    if (npc.activityFocus === 'worship') {
      this.sendToTempleWorship(npc, true);
      return;
    }
    if (npc.activityFocus === 'plaza') {
      this.sendToPlazaStroll(npc, true);
      return;
    }
    if (npc.activityFocus === 'spring_view') {
      this.sendToSpringViewing(npc, true);
      return;
    }

    // Pay entry fee on arrival during Open Hours (ambient Dawn bathers already settled inside don't double-pay!)
    if (!npc.isAmbient) {
      const fee = npc.role === 'senator' ? 40 : npc.role === 'merchant' ? 24 : 12;
      npc.entryFeePaid = true;
      this.onGuestPaid?.(fee, 0, npc.name);
    }

    // Ambient bathers already spawned inside their suite go straight into bathing/grooming
    if (npc.isAmbient) {
      this.pickNextBathingActivity(npc);
      return;
    }

    // Gendered Apodyterium cubby selection:
    //  - Female guests -> Women's East Apodyterium Room D cubbies (rackIndex >= 1)
    //  - Male guests   -> Great Bath North Alcove cubbies (rackIndex === 0)
    const preferredCubby = this.world.cubbies.find(
      (c) =>
        !c.state.ownerNpcId &&
        !c.state.hasLoot &&
        (npc.gender === 'female' ? c.state.rackIndex >= 1 : c.state.rackIndex === 0)
    );
    const freeCubby = preferredCubby ?? this.world.cubbies.find((c) => !c.state.ownerNpcId && !c.state.hasLoot);

    if (freeCubby) {
      freeCubby.state.ownerNpcId = npc.id;
      npc.assignedCubbyId = freeCubby.state.id;
      npc.state = 'changing';
      let cubbySpot: THREE.Vector3;
      if (freeCubby.state.rackIndex === 1) {
        cubbySpot = new THREE.Vector3(30.6, UPPER_Y, freeCubby.worldPos.z);
      } else if (freeCubby.state.rackIndex === 2) {
        cubbySpot = new THREE.Vector3(38.0, UPPER_Y, freeCubby.worldPos.z);
      } else {
        cubbySpot = new THREE.Vector3(freeCubby.worldPos.x, GAIUS_DAIS.topY, -11.25);
      }
      npc.path = this.buildPathTo(npc.position, cubbySpot, this.getAccessLevel(npc));
    } else {
      this.pickNextBathingActivity(npc);
    }
  }

  private sendToGymActivity(npc: RomanNpc, immediateIfClose = false): void {
    npc.targetPoolId = null;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'gym';

    // Alternate cleanly among Trigon Ball Court, Sand Wrestling Ring, and South Colonnaded Portico (X=-10..+28, Z=15..20)
    const stations: Array<'trigon' | 'wrestle' | 'portico'> = ['trigon', 'wrestle', 'portico'];
    let station: 'trigon' | 'wrestle' | 'portico';
    if (immediateIfClose) {
      if (npc.position.x > 8.0 && npc.position.z > 13.8) {
        station = 'wrestle';
      } else if (npc.position.x < 4.0 && npc.position.z > 13.8) {
        station = 'trigon';
      } else {
        station = stations[Math.floor(Math.random() * stations.length)];
      }
    } else {
      const others = stations.filter((s) => s !== npc.exerciseStation);
      station = others[Math.floor(Math.random() * others.length)];
    }
    npc.exerciseStation = station;

    let dest: THREE.Vector3;
    if (station === 'trigon') {
      dest = new THREE.Vector3(-5.0 + (Math.random() - 0.5) * 6.0, UPPER_Y, 15.8 + (Math.random() - 0.5) * 1.6);
    } else if (station === 'wrestle') {
      dest = new THREE.Vector3(18.0 + (Math.random() - 0.5) * 9.0, UPPER_Y, 15.8 + (Math.random() - 0.5) * 1.6);
    } else {
      dest = new THREE.Vector3(7.2 + (Math.random() - 0.5) * 16.0, UPPER_Y, 20.2 + (Math.random() - 0.5) * 0.8);
    }

    if (immediateIfClose && npc.position.distanceTo(dest) < 4.0) {
      npc.path = [];
      npc.state = 'exercising';
      npc.stateTimer = 16 + Math.random() * 10;
      this.playClip(npc, station === 'portico' ? 'idle' : 'work_chore');
    } else {
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, dest, this.getAccessLevel(npc));
      npc.stateTimer = 16 + Math.random() * 10;
    }
  }

  private sendToTempleWorship(npc: RomanNpc, immediateIfClose = false): void {
    npc.targetPoolId = null;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'worship';

    // Public worshippers gather in the Temple Courtyard near the Great Sacrificial Altar (-22.0, Y_TEMPLE_COURT, -38.0)
    // General worshippers NEVER cross P0 (Temple Cella) or P1 (Sacred Spring Priest Door)!
    const spots = [
      new THREE.Vector3(-19.5, Y_TEMPLE_COURT, -37.2),
      new THREE.Vector3(-19.5, Y_TEMPLE_COURT, -38.8),
      new THREE.Vector3(-18.4, Y_TEMPLE_COURT, -36.2),
      new THREE.Vector3(-18.4, Y_TEMPLE_COURT, -39.8),
    ];
    const dest = spots[Math.floor(Math.random() * spots.length)].clone();
    dest.x += (Math.random() - 0.5) * 0.6;
    dest.z += (Math.random() - 0.5) * 0.6;

    if (immediateIfClose && npc.position.distanceTo(dest) < 3.4) {
      npc.path = [];
      npc.state = 'worshipping';
      npc.yaw = -Math.PI / 2; // Face West (-X) toward the Temple of Sulis Minerva & Sacrificial Altar
      npc.stateTimer = 18 + Math.random() * 12;
      this.playClip(npc, 'idle');
    } else {
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, dest, 'public');
      npc.stateTimer = 18 + Math.random() * 12;
    }
  }

  private sendToPriestDuty(npc: RomanNpc, immediateIfClose = false): void {
    npc.targetPoolId = null;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'priest';

    // Dedicated Temple Priest / Sacerdos Sulis ONLY: tends Temple Altar, Pronaos/Cella threshold (P0) & Sacred Spring N. Offering Ledge (P1)!
    const priestStations = [
      new THREE.Vector3(-23.1, Y_TEMPLE_COURT, -23.7),  // Sacred Spring North Door P1 offering ledge (gazing South over 46°C spring!)
      new THREE.Vector3(-19.8, Y_TEMPLE_COURT, -38.0),  // Great Sacrificial Altar East apron
      new THREE.Vector3(-34.8, Y_TEMPLE_PODIUM, -38.0), // Temple Pronaos / Cella threshold P0 (+3.35m!)
    ];
    const dest = priestStations[Math.floor(Math.random() * priestStations.length)].clone();

    if (immediateIfClose && npc.position.distanceTo(dest) < 3.0) {
      npc.path = [];
      npc.state = 'worshipping';
      npc.yaw = dest.z > -25.0 ? 0 : -Math.PI / 2;
      npc.stateTimer = 18 + Math.random() * 12;
      this.playClip(npc, 'idle');
    } else {
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, dest, 'priest');
      npc.stateTimer = 18 + Math.random() * 12;
    }
  }

  private sendToSpringViewing(npc: RomanNpc, immediateIfClose = false): void {
    npc.targetPoolId = null;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'spring_view';

    // Public bathers enter via D1 into the dead-end Viewing Passage to gaze North through the 3 elevated Viewing Windows (W3)!
    const windowSpots = [
      new THREE.Vector3(-24.4, UPPER_Y, -9.2), // West window W3
      new THREE.Vector3(-22.1, UPPER_Y, -9.2), // Center window W3
      new THREE.Vector3(-19.8, UPPER_Y, -9.2), // East window W3
    ];
    const dest = windowSpots[Math.floor(Math.random() * windowSpots.length)].clone();
    dest.x += (Math.random() - 0.5) * 0.4;

    if (immediateIfClose && npc.position.distanceTo(dest) < 2.6) {
      npc.path = [];
      npc.state = 'worshipping';
      npc.yaw = Math.PI; // Face North (-Z) through viewing windows W3 toward the steaming 46°C Sacred Spring!
      npc.stateTimer = 14 + Math.random() * 8;
      this.playClip(npc, 'idle');
    } else {
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, dest, 'public');
      npc.stateTimer = 14 + Math.random() * 8;
    }
  }

  private sendToPlazaStroll(npc: RomanNpc, immediateIfClose = false): void {
    npc.targetPoolId = null;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'plaza';

    const plazaSpots = [
      new THREE.Vector3(3.5, Y_TEMPLE_COURT, -32.0),   // West apron of Corinthian Tholos (9.5, -32.0)
      new THREE.Vector3(9.5, Y_TEMPLE_COURT, -24.5),   // South of Tholos
      new THREE.Vector3(9.5, Y_TEMPLE_COURT, -40.0),   // North of Tholos
      new THREE.Vector3(-5.0, Y_TEMPLE_COURT, -24.5),  // Market Portico South bay
      new THREE.Vector3(-6.0, Y_TEMPLE_COURT, -34.0),  // Market Portico North bay
      new THREE.Vector3(24.0, Y_PLAZA_EAST, -26.0),    // Lower East Civic Plaza terrace
      new THREE.Vector3(-9.5, Y_TEMPLE_COURT, -37.2),  // East outside Temple Precinct Gate T1
    ];
    const dest = plazaSpots[Math.floor(Math.random() * plazaSpots.length)].clone();
    dest.x += (Math.random() - 0.5) * 1.0;
    dest.z += (Math.random() - 0.5) * 1.0;

    if (immediateIfClose && npc.position.distanceTo(dest) < 3.0) {
      npc.path = [];
      npc.state = 'worshipping';
      npc.yaw = Math.atan2(9.5 - npc.position.x, -32.0 - npc.position.z); // Admire the Corinthian Tholos
      npc.stateTimer = 14 + Math.random() * 10;
      this.playClip(npc, 'idle');
    } else {
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, dest, this.getAccessLevel(npc));
      npc.stateTimer = 14 + Math.random() * 10;
    }
  }

  private samplePoolTarget(pool: (typeof POOLS)[number]): THREE.Vector3 {
    let sx: number;
    let sz: number;

    if (pool.id === 'east_womens_north' && pool.circle) {
      // Semicircular Lucas North Domed Plunge bulges North (-Z): constrain angle strictly inside North semicircle!
      const ang = -Math.PI + 0.35 + Math.random() * (Math.PI - 0.70);
      const rad = 0.65 + Math.random() * (pool.circle.radius - 1.35);
      sx = pool.circle.cx + Math.cos(ang) * rad;
      sz = pool.circle.cz + Math.sin(ang) * rad;
    } else if (pool.circle) {
      const ang = Math.random() * Math.PI * 2;
      const rad = Math.max(0.3, Math.min(pool.circle.radius - 0.85, 0.45 + Math.random() * (pool.circle.radius - 1.25)));
      sx = pool.circle.cx + Math.cos(ang) * rad;
      sz = pool.circle.cz + Math.sin(ang) * rad;
    } else if (pool.id === 'impluvium') {
      sx = (Math.random() - 0.5) * 16.0;
      sz = (Math.random() - 0.5) * 6.4;
    } else {
      const spanX = Math.max(0.6, pool.maxX - pool.minX - 1.4);
      const spanZ = Math.max(0.6, pool.maxZ - pool.minZ - 1.4);
      sx = (pool.minX + pool.maxX) * 0.5 + (Math.random() - 0.5) * spanX * 0.72;
      sz = (pool.minZ + pool.maxZ) * 0.5 + (Math.random() - 0.5) * spanZ * 0.72;
    }

    const rimY =
      (pool.roomId === 'caldarium' && pool.id === 'caldarium_west') || pool.roomId === 'east_womens'
        ? Y_HYP_FLOOR
        : UPPER_Y;
    let sy = pool.floorY + (rimY - pool.floorY) * 0.14;
    const matchZone = WALK_ZONES.find(
      (z) => z.roomId === pool.roomId && sx >= z.minX && sx <= z.maxX && sz >= z.minZ && sz <= z.maxZ
    );
    if (matchZone) {
      sy = evaluateZoneFloorY(matchZone, sx, sz);
    }
    return new THREE.Vector3(sx, sy, sz);
  }

  private sendToPool(npc: RomanNpc, poolId: (typeof POOLS)[number]['id']): void {
    const pool = POOLS.find((p) => p.id === poolId) ?? POOLS[0];
    npc.targetPoolId = pool.id;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'bath';
    npc.state = 'walking';
    npc.path = this.buildPathTo(npc.position, this.samplePoolTarget(pool), this.getAccessLevel(npc));
    npc.stateTimer = 22 + Math.random() * 14;
  }

  private pickNextBathingActivity(npc: RomanNpc): void {
    const roll = Math.random();
    const caldDoor = this.world.doors.get('door_caldarium');
    const canEnterMensCaldarium = !(caldDoor && caldDoor.barred);
    const womensDoor = this.world.doors.get('door_womens_caldarium');
    const canEnterWomensCaldarium = !(womensDoor && womensDoor.barred);

    // === SPECIALIZED AMBIENT PATRON LOOPS ===
    if (npc.activityFocus === 'priest') {
      this.sendToPriestDuty(npc, false);
      return;
    }

    if (npc.activityFocus === 'gym') {
      if (npc.roomId === 'south_gym' && roll < 0.30) {
        this.sendToPool(npc, Math.random() < 0.6 ? 'frigidarium' : 'impluvium');
      } else {
        this.sendToGymActivity(npc, false);
      }
      return;
    }

    if (npc.activityFocus === 'worship') {
      // Worshippers stay in the Temple Courtyard or step out East Gate T1 to stroll the NE Tholos Plaza!
      if (roll < 0.72) {
        this.sendToTempleWorship(npc, false);
      } else {
        this.sendToPlazaStroll(npc, false);
      }
      return;
    }

    if (npc.activityFocus === 'plaza') {
      if (roll < 0.76) {
        this.sendToPlazaStroll(npc, false);
      } else {
        this.sendToTempleWorship(npc, false);
      }
      return;
    }

    // === FEMALE PATRONS: WOMEN'S EAST SUITE (D -> E -> F), LUCAS BATH, GREAT BATH & SPRING WINDOWS (W3) ===
    if (npc.gender === 'female') {
      // 1. Women's East Tepidarium E Oil & Strigil Grooming Alcoves (Y = Y_HYP_FLOOR = +0.65m)
      if (npc.wantsGrooming && !npc.groomed && roll < 0.36) {
        const womensAlcoves = OIL_ALCOVES.filter((a) => a.id === 'alcove_oil_1' || a.id === 'alcove_oil_2');
        const alc = womensAlcoves[Math.floor(Math.random() * womensAlcoves.length)] ?? OIL_ALCOVES[0];
        npc.targetAlcoveId = alc.id;
        npc.targetPoolId = null;
        npc.targetActivity = 'bath';
        npc.state = 'walking';
        npc.path = this.buildPathTo(npc.position, new THREE.Vector3(alc.benchX, alc.y, alc.benchZ), 'public');
        npc.stateTimer = 28;
        return;
      }

      // 2. Women's East Caldarium Twin NE Hot Plunges (Room F via D16 -> D -> D17 -> E -> D18 -> F)
      if (canEnterWomensCaldarium && roll < 0.56) {
        this.sendToPool(npc, 'east_womens_south');
        return;
      }

      // 3. View the 46°C Sacred Spring through the 3 South Viewing Windows (W3 via D1 — NEVER inside reservoir!)
      if (roll < 0.68) {
        this.sendToSpringViewing(npc, false);
        return;
      }

      // 4. Lucas Bath, Lucas North Domed Plunge, or Great Bath
      const r2 = Math.random();
      if (r2 < 0.36) {
        this.sendToPool(npc, 'tepidarium');
      } else if (r2 < 0.68) {
        this.sendToPool(npc, 'east_womens_north');
      } else {
        this.sendToPool(npc, 'impluvium');
      }
      return;
    }

    // === MALE PATRONS: MEN'S WEST SUITE, CIRCULAR BATH, GREAT BATH, VIEWING PASSAGE & SOUTH GYM ===
    // 1. Men's Tepidarium L Oil & Strigil Alcove (alcove_oil_3 at Y_HYP_FLOOR = +0.65m)
    if (canEnterMensCaldarium && npc.wantsGrooming && !npc.groomed && roll < 0.30) {
      const alc = OIL_ALCOVES.find((a) => a.id === 'alcove_oil_3') ?? OIL_ALCOVES[0];
      npc.targetAlcoveId = alc.id;
      npc.targetPoolId = null;
      npc.targetActivity = 'bath';
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, new THREE.Vector3(alc.benchX, alc.y, alc.benchZ), 'public');
      npc.stateTimer = 28;
      return;
    }

    // 2. Men's West Heated Suite (Oblong Bath, Far-West Bath, or Circular Domed Laconicum M!)
    if (canEnterMensCaldarium && (npc.role === 'senator' || roll < 0.54)) {
      const westPick = Math.random();
      if (westPick < 0.42) {
        this.sendToPool(npc, 'caldarium_west');
      } else if (westPick < 0.78) {
        this.sendToPool(npc, 'caldarium_east');
      } else {
        npc.targetPoolId = null;
        npc.targetAlcoveId = null;
        npc.targetActivity = 'bath';
        npc.state = 'walking';
        const lacSpot = new THREE.Vector3(
          NAV_NODES.west_lac.x + (Math.random() - 0.5) * 1.4,
          Y_HYP_FLOOR,
          NAV_NODES.west_lac.z + (Math.random() - 0.5) * 1.0
        );
        npc.path = this.buildPathTo(npc.position, lacSpot, 'public');
        npc.stateTimer = 20 + Math.random() * 12;
      }
      return;
    }

    // 3. View the Sacred Spring through Viewing Passage Windows W3 (via D1!)
    if (roll < 0.66) {
      this.sendToSpringViewing(npc, false);
      return;
    }

    // 4. South Outdoor Roman Gym (Palaestra) workout!
    if (npc.role !== 'senator' && roll < 0.80) {
      this.sendToGymActivity(npc, false);
      return;
    }

    // 5. Great Bath Emerald Pool or Men's Circular Cold Plunge
    this.sendToPool(npc, Math.random() < 0.52 ? 'impluvium' : 'frigidarium');
  }

  public sendServusToOrder(npc: RomanNpc, order: ServusOrder): void {
    npc.servusOrder = order;
    npc.state = 'working';
    const destMap: Record<ServusOrder, THREE.Vector3> = {
      atrium: new THREE.Vector3(14.0, UPPER_Y, 8.2),
      tepidarium: new THREE.Vector3(18.2, UPPER_Y, 2.2),
      frigidarium: new THREE.Vector3(-18.6, UPPER_Y, 4.85),
      praefurnium: new THREE.Vector3(-48.4, Y_FURNACE_W, 11.2), // Staff-only SW Furnace S2!
      wait: new THREE.Vector3(8.5, UPPER_Y, 8.2),
    };
    npc.path = this.buildPathTo(npc.position, destMap[order], 'staff');
  }

  private assignGuardPatrol(npc: RomanNpc): void {
    // Guards patrol public streets, courtyards & bath wings strictly via verified doors — NEVER crossing P0/P1 into Sacred Spring!
    npc.state = 'inspecting';
    npc.guardInspectPoints = [
      NAV_NODES.vest_c.clone(),
      NAV_NODES.great_sw.clone(),
      NAV_NODES.great_n.clone(),
      NAV_NODES.great_se.clone(),
      NAV_NODES.tep_s.clone(),
      NAV_NODES.womens_d.clone(),
      NAV_NODES.womens_e.clone(),
      NAV_NODES.womens_se.clone(),
      NAV_NODES.gym_c.clone(),
      NAV_NODES.frig_sw.clone(),
      NAV_NODES.west_l.clone(),
      NAV_NODES.south_street_e0.clone(),
    ];
    npc.path = this.buildPathTo(npc.position, npc.guardInspectPoints.shift()!, 'public');
  }

  public buildPathTo(
    from: THREE.Vector3,
    to: THREE.Vector3,
    actorAccess: NavAccessLevel = 'public'
  ): THREE.Vector3[] {
    const startInfo = getNavZoneAndCandidates(from);
    const endInfo = getNavZoneAndCandidates(to);

    // Direct straight-line walk only within the same sub-room & clear of central pools/monuments
    if (startInfo.zone === endInfo.zone) {
      const dist = Math.hypot(from.x - to.x, from.z - to.z);
      const hasCenterObstacle =
        startInfo.zone === 'atrium_main' ||
        startInfo.zone === 'frig_main' ||
        startInfo.zone === 'tepidarium' ||
        startInfo.zone === 'temple_court' ||
        startInfo.zone === 'plaza_tholos';
      if (!hasCenterObstacle || dist <= 4.0 || to.y < -0.3) {
        return [to.clone()];
      }
    }

    const pickNearest = (pos: THREE.Vector3, cands: string[]): string => {
      let best = cands[0];
      let bestD = Infinity;
      for (const id of cands) {
        const pt = ALL_NAV_NODES[id];
        if (!pt) continue;
        const d = pos.distanceTo(pt);
        if (d < bestD) {
          bestD = d;
          best = id;
        }
      }
      return best;
    };

    const startNode = pickNearest(from, startInfo.candidates);
    const endNode = pickNearest(to, endInfo.candidates);

    if (startNode === endNode) {
      const pts: THREE.Vector3[] = [];
      if (from.distanceTo(ALL_NAV_NODES[startNode]) > 0.75) {
        pts.push(ALL_NAV_NODES[startNode].clone());
      }
      pts.push(to.clone());
      return pts;
    }

    // Access-filtered Dijkstra shortest path across the verified 29-opening Aquae Sulis v3 graph
    const distMap = new Map<string, number>();
    const prevMap = new Map<string, string>();
    const unvisited = new Set<string>(Object.keys(ALL_NAV_NODES));
    distMap.set(startNode, 0);

    while (unvisited.size > 0) {
      let cur: string | null = null;
      let bestDist = Infinity;
      for (const k of unvisited) {
        const d = distMap.get(k);
        if (d !== undefined && d < bestDist) {
          bestDist = d;
          cur = k;
        }
      }
      if (cur === null || cur === endNode) break;
      unvisited.delete(cur);

      const neighbors = NAV_ADJ.get(cur);
      if (!neighbors) continue;
      for (const edge of neighbors) {
        if (!unvisited.has(edge.to)) continue;
        if (!canUseEdge(edge.access, actorAccess)) continue;
        const alt = bestDist + edge.cost;
        const prevD = distMap.get(edge.to);
        if (prevD === undefined || alt < prevD) {
          distMap.set(edge.to, alt);
          prevMap.set(edge.to, cur);
        }
      }
    }

    if (!prevMap.has(endNode)) {
      // Strictly unreachable under this actor's access rules -> return empty path (ZERO wall clipping!)
      return [];
    }

    const nodeIds: string[] = [];
    let cur: string | undefined = endNode;
    while (cur !== undefined) {
      nodeIds.push(cur);
      cur = prevMap.get(cur);
    }
    nodeIds.reverse();

    const pts: THREE.Vector3[] = [];
    for (let i = 0; i < nodeIds.length; i++) {
      const wp = ALL_NAV_NODES[nodeIds[i]];
      if (i === 0 && from.distanceTo(wp) < 0.7) continue;
      if (i === nodeIds.length - 1 && to.distanceTo(wp) < 0.65) continue;
      pts.push(wp.clone());
    }
    pts.push(to.clone());
    return pts;
  }

  public killNpc(npc: RomanNpc, cause: RomanNpc['deathCause']): void {
    if (npc.state === 'dead' || npc.state === 'dragged' || npc.state === 'incinerated') return;
    npc.state = 'dead';
    npc.deathCause = cause;
    npc.path = [];
    npc.visualRoot.position.y = 0;
    this.playClip(npc, 'dead_prone');

    // Blood pool on flagstone for blade kills; crimson blood tint if killed in/near a pool!
    if (cause === 'blade') {
      const pool = Array.from(this.world.pools.values()).find(
        (p) => isInsidePool2D(p.rect, npc.position.x, npc.position.z) && npc.position.y > -1.6
      );
      if (pool) {
        pool.state.bloodLevel = Math.min(100, pool.state.bloodLevel + 65);
      } else {
        this.world.spawnBloodStain(npc.position.x, npc.position.y, npc.position.z, npc.roomId, 1.35);
      }
    }

    this.onNpcDied?.(npc);
  }

  public triggerPoisonOnNpc(npc: RomanNpc): void {
    if (npc.poisoned || npc.state === 'dead' || npc.state === 'incinerated') return;
    npc.poisoned = true;
    npc.poisonTimer = 14 + Math.random() * 5; // Quiet delayed collapse like classic Roman hemlock!
  }

  public incinerateNpc(npc: RomanNpc): void {
    npc.state = 'incinerated';
    npc.root.visible = false;
    this.sound.playFurnaceWhoosh();
  }

  /**
   * Computes player stealth visibility factor (0..1) from an observer NPC,
   * respecting all verified v3 solid walls & 29 archaeological openings!
   */
  public canNpcSeePoint(observer: RomanNpc, targetPos: THREE.Vector3, targetCrouching = false, subterfugeLevel = 1): number {
    if (observer.state === 'dead' || observer.state === 'dragged' || observer.state === 'incinerated' || observer.state === 'gone') {
      return 0;
    }
    if (Math.abs(observer.position.y - targetPos.y) > 2.2) return 0;

    const dx = targetPos.x - observer.position.x;
    const dz = targetPos.z - observer.position.z;
    const dist = Math.hypot(dx, dz);
    if (dist > 15.0) return 0;

    // Room wall occlusion: strictly aligned to the 29 verified v3 openings (NO sight through solid walls/alcoves!)
    const targetRoom = getRoomAt(targetPos.x, targetPos.y, targetPos.z);
    if (observer.roomId !== targetRoom) {
      const pair = [observer.roomId, targetRoom];
      const hasAtrium = pair.includes('atrium');

      // D1: Great Bath NW <-> Sacred Spring Viewing Passage (X = -16.8, Z in [-9.6..-6.8])
      const openD1 =
        hasAtrium &&
        pair.includes('sacred_spring') &&
        observer.position.z >= -10.0 &&
        observer.position.z <= -6.4 &&
        targetPos.z >= -10.0 &&
        targetPos.z <= -6.4;

      // D2: Great Bath SW <-> South Vestibule (X = -16.8, Z in [6.8..9.6])
      const openD2 =
        hasAtrium &&
        pair.includes('south_gym') &&
        observer.position.z >= 6.4 &&
        observer.position.z <= 10.0 &&
        targetPos.z >= 6.4 &&
        targetPos.z <= 10.0;

      // D3 & D4: Great Bath NE/SE Corner Portals <-> Lucas Bath (X = +16.8, Z in [-9.6..-6.8] or [6.8..9.6])
      const openD3D4 =
        hasAtrium &&
        pair.includes('tepidarium') &&
        ((observer.position.z >= -10.0 && observer.position.z <= -6.4 && targetPos.z >= -10.0 && targetPos.z <= -6.4) ||
          (observer.position.z >= 6.4 && observer.position.z <= 10.0 && targetPos.z >= 6.4 && targetPos.z <= 10.0));

      // T1: Temple Precinct <-> NE Tholos Civic Plaza (X = -12.3, Z in [-40.0..-36.0])
      const openT1 =
        pair.includes('temple_precinct') &&
        pair.includes('north_plaza') &&
        Math.abs(observer.position.z + 38.0) <= 2.4 &&
        Math.abs(targetPos.z + 38.0) <= 2.4;

      // P1: Temple Precinct <-> Sacred Spring Priest Offering Ledge (ONLY when door_spring_priest is open!)
      const priestDoor = this.world.doors.get('door_spring_priest');
      const openP1 =
        pair.includes('sacred_spring') &&
        pair.includes('temple_precinct') &&
        Boolean(priestDoor?.open) &&
        Math.abs(observer.position.x + 23.1) <= 1.2 &&
        Math.abs(targetPos.x + 23.1) <= 1.2;

      // D5 & D6: Circular Bath <-> Vestibule South Arcade (Z = 6.3)
      const openD5D6 =
        pair.includes('frigidarium') &&
        pair.includes('south_gym') &&
        ((observer.position.x >= -27.4 && observer.position.x <= -24.0 && targetPos.x >= -27.4 && targetPos.x <= -24.0) ||
          (observer.position.x >= -20.7 && observer.position.x <= -17.4 && targetPos.x >= -20.7 && targetPos.x <= -17.4));

      // D7: Circular Bath <-> Men's Room L (door_caldarium at X = -28.1, Z = 4.85)
      const caldDoor = this.world.doors.get('door_caldarium');
      const openD7 =
        pair.includes('frigidarium') &&
        pair.includes('caldarium') &&
        (!caldDoor || (caldDoor.open && !caldDoor.barred)) &&
        Math.abs(observer.position.z - 4.85) <= 1.5 &&
        Math.abs(targetPos.z - 4.85) <= 1.5;

      // D16: Lucas Bath SE <-> Women's Room D (X = 27.9, Z in [7.2..9.6])
      const openD16 =
        pair.includes('tepidarium') &&
        pair.includes('east_womens') &&
        observer.position.z >= 6.8 &&
        observer.position.z <= 10.2 &&
        targetPos.z >= 6.8 &&
        targetPos.z <= 10.2;

      // G2: South Gym <-> Women's SE Entrance Hall (X = 32.0, Z in [15.0..17.8])
      const openG2 =
        pair.includes('south_gym') &&
        pair.includes('east_womens') &&
        observer.position.z >= 14.6 &&
        observer.position.z <= 18.2 &&
        targetPos.z >= 14.6 &&
        targetPos.z <= 18.2;

      if (!openD1 && !openD2 && !openD3D4 && !openT1 && !openP1 && !openD5D6 && !openD7 && !openD16 && !openG2) {
        return 0;
      }
    }

    // Forward vision cone check (120 deg field of view, wider if very close < 2.1m)
    const dirX = Math.sin(observer.yaw);
    const dirZ = Math.cos(observer.yaw);
    const dot = dist > 0.01 ? (dx * dirX + dz * dirZ) / dist : 1;
    if (dist > 2.1 && dot < 0.32) return 0;

    // Dense Caldarium & Women's East Suite steam dramatically slashes NPC visibility range!
    let maxRange = observer.role === 'guard' ? 13.5 : 11.0;
    if (observer.roomId === 'caldarium' || targetRoom === 'caldarium') {
      const steam = this.world.climates.caldarium?.steamDensity ?? 0.5;
      maxRange *= Math.max(0.28, 1.0 - steam * 0.68);
    } else if (observer.roomId === 'east_womens' || targetRoom === 'east_womens') {
      const steam = this.world.climates.east_womens?.steamDensity ?? 0.25;
      maxRange *= Math.max(0.36, 1.0 - steam * 0.58);
    }
    if (observer.roomId === 'praefurnium' || observer.roomId === 'tunnel') {
      maxRange *= 0.68;
    }
    if (targetCrouching) maxRange *= 0.78;
    maxRange *= Math.max(0.68, 1.0 - (subterfugeLevel - 1) * 0.032);

    if (dist > maxRange) return 0;
    return Math.min(1, (1 - dist / maxRange) * 1.45);
  }

  public alertNearbyWitnesses(
    origin: THREE.Vector3,
    reason: string,
    maxDist: number,
    subterfugeLevel: number,
    excludeNpcId?: string
  ): boolean {
    let anySaw = false;
    for (const npc of this.npcs) {
      if (npc.id === excludeNpcId || npc.role === 'gaius') continue;
      if (npc.state === 'dead' || npc.state === 'dragged' || npc.state === 'incinerated' || npc.state === 'gone') continue;
      const dist = npc.position.distanceTo(origin);
      if (dist > maxDist) continue;
      const vis = this.canNpcSeePoint(npc, origin, false, subterfugeLevel);
      if (vis > 0.15 || dist < 2.6) {
        if (npc.role === 'guard') {
          this.onGuardCaughtRedHanded?.(reason);
          return true;
        }
        this.makeNpcFlee(npc, reason);
        anySaw = true;
      }
    }
    return anySaw;
  }

  public makeNpcFlee(npc: RomanNpc, reason: string): void {
    if (npc.state === 'fleeing' || npc.state === 'dead' || npc.state === 'dragged' || npc.state === 'incinerated') return;
    npc.state = 'fleeing';
    npc.witnessedCrime = reason;
    npc.moveSpeed = 3.55;
    npc.visualRoot.position.y = 0;
    npc.path = this.buildPathTo(npc.position, this.getNearestPublicExit(npc.position), this.getAccessLevel(npc));
    this.playClip(npc, 'panic_run');
    this.sound.playWitnessScream();
    this.onToast?.(`${npc.name} witnessed ${reason} and is fleeing to alert the City Watch!`, 'danger');
  }

  public update(
    dt: number,
    player: PlayerController,
    subterfugeLevel: number,
    watchActive: boolean,
    upgrades: { aqueductFilter: number; furnaceBellows: number }
  ): { maxAwareness: number; beingWatchedBy: string | null } {
    let maxAwareness = 0;
    let beingWatchedBy: string | null = null;
    const playerDoingCrime =
      player.isCarryingContrabandVisibly() ||
      player.activeAction?.kind === 'loot_cubby' ||
      player.activeAction?.kind === 'poison_oil' ||
      player.activeAction?.kind === 'drown_victim' ||
      player.activeAction?.kind === 'bar_door';

    const playerPos = player.position;
    const caldClimate = this.world.climates.caldarium;
    const womensClimate = this.world.climates.east_womens;

    for (const npc of this.npcs) {
      npc.mixer.update(dt);
      if (npc.state === 'incinerated' || npc.state === 'gone') continue;

      // Dragged corpse follows right behind/in front of player smoothly!
      if (npc.state === 'dragged') {
        const backX = player.position.x - Math.sin(player.yaw) * 1.15;
        const backZ = player.position.z - Math.cos(player.yaw) * 1.15;
        const floor = findWalkableFloor(backX, backZ, player.position.y);
        npc.position.set(backX, floor.valid ? floor.y : player.position.y, backZ);
        npc.yaw = player.yaw;
        npc.roomId = getRoomAt(npc.position.x, npc.position.y, npc.position.z);
        npc.root.position.copy(npc.position);
        npc.root.rotation.y = npc.yaw;
        npc.visualRoot.position.y = 0;
        this.playClip(npc, 'dead_prone');
        continue;
      }

      if (npc.state === 'dead') {
        npc.root.position.copy(npc.position);
        npc.root.rotation.y = npc.yaw;
        continue;
      }

      // 1. Hemlock Poison delayed onset
      if (npc.poisoned) {
        npc.poisonTimer -= dt;
        if (npc.poisonTimer <= 5.5 && npc.poisonTimer > 0 && npc.state !== 'poisoned') {
          npc.state = 'poisoned';
          npc.path = [];
          npc.visualRoot.position.y = 0;
          this.playClip(npc, 'stagger');
          this.onToast?.(`${npc.name} clutches their throat, stumbling from tainted bath oil…`, 'warn');
        }
        if (npc.poisonTimer <= 0) {
          this.killNpc(npc, 'poison');
          continue;
        }
      }

      // 2. Dual Caldarium Overheating Environmental Kill Simulation (BOTH Men's West Suite & Women's East Suite!)
      const inMensHeated = npc.roomId === 'caldarium';
      const inWomensHeated = npc.roomId === 'east_womens' && npc.position.z < -0.4;
      if ((inMensHeated || inWomensHeated) && npc.role !== 'guard') {
        const roomTemp = inMensHeated ? caldClimate.temperature : (womensClimate?.temperature ?? 34);
        if (roomTemp >= 54) {
          const heatRate = (roomTemp - 52) * 0.95;
          npc.heatStress = Math.min(100, npc.heatStress + heatRate * dt);
          if (npc.heatStress > 25 && npc.state !== 'overheating' && npc.state !== 'fleeing') {
            npc.state = 'overheating';
            npc.visualRoot.position.y = 0;
            if (inMensHeated) {
              const caldDoor = this.world.doors.get('door_caldarium');
              if (caldDoor && caldDoor.barred) {
                npc.path = this.buildPathTo(npc.position, NAV_NODES.cald_door_w.clone(), 'public');
                this.playClip(npc, 'sweat_cough');
              } else {
                npc.path = this.buildPathTo(npc.position, NAV_NODES.great_w.clone(), 'public');
                this.playClip(npc, 'stagger');
              }
            } else {
              const womensDoor = this.world.doors.get('door_womens_caldarium');
              if (womensDoor && womensDoor.barred) {
                npc.path = this.buildPathTo(npc.position, NAV_NODES.womens_door_n.clone(), 'public');
                this.playClip(npc, 'sweat_cough');
              } else {
                npc.path = this.buildPathTo(npc.position, NAV_NODES.womens_d.clone(), 'public');
                this.playClip(npc, 'stagger');
              }
            }
          }
          if (npc.heatStress > 65) {
            this.playClip(npc, 'stagger');
          }
          if (npc.heatStress >= 100) {
            this.killNpc(npc, 'overheat');
            const wingLabel = inMensHeated ? "Men's West Caldarium" : "Women's East Caldarium";
            this.onToast?.(`${npc.name} collapsed from fatal heatstroke in the ${wingLabel}!`, 'warn');
            continue;
          }
        } else {
          npc.heatStress = Math.max(0, npc.heatStress - dt * 10);
        }
      } else {
        npc.heatStress = Math.max(0, npc.heatStress - dt * 14);
      }

      // 3. Movement along waypoint path (respects BOTH v3 door_caldarium D7 at X=-28.1,Z=4.85 & door_womens_caldarium D18 at X=34.4,Z=-0.4!)
      if (npc.path.length > 0) {
        npc.visualRoot.position.y = 0;
        const next = npc.path[0];
        const dx = next.x - npc.position.x;
        const dz = next.z - npc.position.z;
        const dist = Math.hypot(dx, dz);

        if (dist < 0.38) {
          npc.path.shift();
          this.onReachedWaypoint(npc);
        } else {
          const step = Math.min(dist, npc.moveSpeed * dt);
          const nx = npc.position.x + (dx / dist) * step;
          const nz = npc.position.z + (dz / dist) * step;

          // Check barred Men's West Heated Suite door D7 (X = -28.1, Z = 4.85)
          const caldDoor = this.world.doors.get('door_caldarium');
          const hittingMensBarred =
            caldDoor &&
            caldDoor.barred &&
            Math.abs(nz - 4.85) < 1.35 &&
            ((npc.position.x < -28.1 && nx >= -28.55) || (npc.position.x > -28.1 && nx <= -27.65));

          // Check barred Women's East Caldarium door D18 (Room E -> F, Z = -0.4, X = 34.4)
          const womensDoor = this.world.doors.get('door_womens_caldarium');
          const hittingWomensBarred =
            womensDoor &&
            womensDoor.barred &&
            Math.abs(nx - 34.4) < 1.35 &&
            ((npc.position.z < -0.4 && nz >= -0.85) || (npc.position.z > -0.4 && nz <= 0.05));

          if (hittingMensBarred || hittingWomensBarred) {
            const doorId = hittingMensBarred ? 'door_caldarium' : 'door_womens_caldarium';
            const wingName = hittingMensBarred ? "Men's Caldarium" : "Women's Caldarium";
            if (npc.role === 'guard') {
              this.world.setDoorBarred(doorId, false);
              this.world.setDoorOpen(doorId, true);
              this.sound.playBarLatch();
              this.flagGuardMinorEvidence(npc, `a barred ${wingName} door trapping guests`);
            } else {
              npc.path = [];
              this.playClip(npc, npc.heatStress > 50 ? 'stagger' : 'sweat_cough');
            }
          } else {
            // Auto-open unbarred doors strictly honoring priests_only & staff_only access rules!
            for (const d of this.world.doors.values()) {
              if (!d.barred && !d.open && !d.spec.isEntranceGate) {
                if (d.spec.accessRule === 'priests_only' && npc.activityFocus !== 'priest') continue;
                if (d.spec.accessRule === 'staff_only' && npc.role !== 'servus') continue;
                if (Math.hypot(nx - d.spec.x, nz - d.spec.z) < 1.35 && Math.abs(npc.position.y - d.spec.y) < 1.35) {
                  this.world.setDoorOpen(d.spec.id, true);
                }
              }
            }
            const fl = findWalkableFloor(nx, nz, npc.position.y);
            npc.position.x = nx;
            npc.position.z = nz;
            if (fl.valid) npc.position.y += (fl.y - npc.position.y) * 0.4;
            else npc.position.y += (next.y - npc.position.y) * 0.25;
            npc.yaw = Math.atan2(dx, dz);
            npc.roomId = getRoomAt(npc.position.x, npc.position.y, npc.position.z);
            if (npc.state !== 'fleeing' && npc.state !== 'overheating') {
              this.playClip(npc, 'walk');
            }
          }
        }
      } else {
        this.tickIdleBehavior(npc, dt, upgrades);
      }

      // 4. Witness & Guard Evidence Vision Checks
      if (npc.role !== 'gaius' && npc.state !== 'fleeing' && npc.state !== 'poisoned') {
        this.runNpcPerception(npc, dt, player, playerPos, playerDoingCrime, subterfugeLevel, watchActive);
        if (npc.awareness > maxAwareness) {
          maxAwareness = npc.awareness;
          beingWatchedBy = npc.name;
        }
      }

      npc.root.position.copy(npc.position);
      npc.root.rotation.y = npc.yaw;

      // Grounded contact shadow adapts to soaking / lounging / standing
      npc.contactShadow.visible = npc.state !== 'soaking';
      npc.contactShadow.scale.set(1.0, 1.0, 1.0);

      // Subtle living gaze tracking: nearby Roman NPCs turn slightly to look at the Bathkeeper!
      if (
        npc.headBone &&
        (npc.state === 'idle' ||
          npc.state === 'lounging' ||
          npc.state === 'needs_grooming' ||
          npc.state === 'worshipping' ||
          npc.role === 'gaius')
      ) {
        const dxP = playerPos.x - npc.position.x;
        const dzP = playerPos.z - npc.position.z;
        const distP = Math.hypot(dxP, dzP);
        if (distP < 5.2 && distP > 0.4 && Math.abs(playerPos.y - npc.position.y) < 1.6) {
          let relYaw = Math.atan2(dxP, dzP) - npc.yaw;
          while (relYaw > Math.PI) relYaw -= Math.PI * 2;
          while (relYaw < -Math.PI) relYaw += Math.PI * 2;
          if (Math.abs(relYaw) < 1.15) {
            npc.headBone.rotation.y = THREE.MathUtils.clamp(relYaw * 0.45, -0.45, 0.45);
          }
        }
      }
    }

    return { maxAwareness, beingWatchedBy };
  }

  private onReachedWaypoint(npc: RomanNpc): void {
    if (npc.path.length > 0) return;

    if (npc.state === 'fleeing') {
      npc.state = 'gone';
      npc.root.visible = false;
      this.onWitnessEscaped?.(npc, npc.witnessedCrime ?? 'a crime');
      return;
    }

    if (npc.state === 'leaving') {
      const tip =
        npc.satisfaction >= 78
          ? npc.role === 'senator'
            ? 85
            : npc.role === 'merchant'
              ? 30
              : 10
          : 0;
      if (tip > 0) this.onGuestPaid?.(0, tip, npc.name);
      if (npc.assignedCubbyId) {
        const c = this.world.cubbies.find((x) => x.state.id === npc.assignedCubbyId);
        if (c) {
          c.state.ownerNpcId = null;
          c.state.hasLoot = false;
          if (c.purseNode) c.purseNode.visible = false;
        }
      }
      npc.state = 'gone';
      npc.root.visible = false;
      return;
    }

    if (npc.state === 'changing') {
      const c = this.world.cubbies.find((x) => x.state.id === npc.assignedCubbyId);
      if (c) {
        c.state.hasLoot = true;
        c.state.looted = false;
        c.state.lootValue = npc.purseValue;
        if (c.purseNode) c.purseNode.visible = true;
      }
      this.pickNextBathingActivity(npc);
      return;
    }

    if (npc.role === 'guard' && npc.state === 'inspecting') {
      if (npc.guardInspectPoints && npc.guardInspectPoints.length > 0) {
        const nextPt = npc.guardInspectPoints.shift()!;
        npc.path = this.buildPathTo(npc.position, nextPt, 'public');
      } else {
        npc.state = 'gone';
        npc.root.visible = false;
      }
      return;
    }

    if (npc.role === 'servus') {
      this.playClip(npc, npc.servusOrder === 'wait' ? 'idle' : 'work_chore');
      return;
    }

    // Arrived at South Outdoor Roman Gym exercise station!
    if (npc.targetActivity === 'gym') {
      npc.state = 'exercising';
      npc.stateTimer = 16 + Math.random() * 12;
      this.playClip(npc, npc.exerciseStation === 'portico' ? 'idle' : 'work_chore');
      return;
    }

    // Arrived at Temple of Sulis Minerva Altar, Priest Duty, or Sacred Spring Viewing Windows W3!
    if (npc.targetActivity === 'worship' || npc.targetActivity === 'priest') {
      npc.state = 'worshipping';
      npc.yaw = npc.roomId === 'sacred_spring' ? 0 : -Math.PI / 2;
      npc.stateTimer = 18 + Math.random() * 12;
      this.playClip(npc, 'idle');
      return;
    }

    if (npc.targetActivity === 'spring_view') {
      npc.state = 'worshipping';
      npc.yaw = Math.PI; // Gaze North (-Z) through viewing windows W3 over the 46°C Sacred Spring!
      npc.stateTimer = 14 + Math.random() * 8;
      this.playClip(npc, 'idle');
      return;
    }

    if (npc.targetActivity === 'plaza') {
      npc.state = 'worshipping';
      if (npc.position.x < -3.0) {
        npc.yaw = -Math.PI / 2;
      } else {
        npc.yaw = Math.atan2(9.5 - npc.position.x, -32.0 - npc.position.z); // Admire Corinthian Tholos (9.5, -32.0)
      }
      npc.stateTimer = 14 + Math.random() * 10;
      this.playClip(npc, 'idle');
      return;
    }

    // Arrived at an oil grooming bench!
    if (npc.targetAlcoveId) {
      const alc = this.world.oilAlcoves.find((a) => a.state.id === npc.targetAlcoveId);
      npc.state = 'needs_grooming';
      npc.stateTimer = 26;
      this.playClip(npc, 'lounge');
      if (alc && alc.state.poisoned) {
        alc.state.poisoned = false;
        this.triggerPoisonOnNpc(npc);
      }
      return;
    }

    if (npc.targetPoolId) {
      npc.state = 'soaking';
      npc.stateTimer = 22 + Math.random() * 14;
      this.playClip(npc, 'soak');
      return;
    }

    // Dry sweat lounge (e.g. Men's Circular Domed Laconicum M)
    npc.state = 'lounging';
    npc.stateTimer = 16 + Math.random() * 10;
    this.playClip(npc, 'lounge');
  }

  private tickIdleBehavior(
    npc: RomanNpc,
    dt: number,
    upgrades: { aqueductFilter: number; furnaceBellows: number }
  ): void {
    if (npc.role === 'gaius') {
      this.playClip(npc, 'idle');
      return;
    }

    if (npc.role === 'servus') {
      this.playClip(npc, npc.servusOrder === 'wait' ? 'idle' : 'work_chore');
      if (npc.servusOrder === 'atrium') {
        const imp = this.world.pools.get('impluvium');
        if (imp && imp.state.clarity < 95) imp.state.clarity = Math.min(100, imp.state.clarity + dt * 2.5);
        if (this.world.cleanLinenStock < 6 && Math.random() < dt * 0.08) {
          this.world.cleanLinenStock = Math.min(6, this.world.cleanLinenStock + 1);
          this.world.syncLinenVisuals();
        }
      } else if (npc.servusOrder === 'frigidarium') {
        const p = this.world.pools.get('frigidarium');
        if (p) p.state.clarity = Math.min(100, p.state.clarity + dt * 3.0);
      } else if (npc.servusOrder === 'tepidarium') {
        const p = this.world.pools.get('tepidarium');
        if (p) p.state.clarity = Math.min(100, p.state.clarity + dt * 3.0);
      }
      return;
    }

    // Active Outdoor Roman Gym exercising
    if (npc.state === 'exercising') {
      npc.exercisePhase += dt * (npc.exerciseStation === 'wrestle' ? 5.6 : 4.4);
      if (npc.exerciseStation === 'portico') {
        npc.visualRoot.position.y = 0;
        this.playClip(npc, 'idle');
      } else {
        this.playClip(npc, 'work_chore');
        npc.visualRoot.position.y = Math.abs(Math.sin(npc.exercisePhase)) * 0.055;
        let partner: RomanNpc | null = null;
        let bestDist = 7.5;
        for (const other of this.npcs) {
          if (other.id === npc.id || other.state !== 'exercising') continue;
          const d = npc.position.distanceTo(other.position);
          if (d < bestDist) {
            bestDist = d;
            partner = other;
          }
        }
        if (partner) {
          const targetYaw = Math.atan2(partner.position.x - npc.position.x, partner.position.z - npc.position.z);
          let diff = targetYaw - npc.yaw;
          while (diff > Math.PI) diff -= Math.PI * 2;
          while (diff < -Math.PI) diff += Math.PI * 2;
          npc.yaw += diff * Math.min(1, dt * 4.5);
        } else {
          npc.yaw += Math.sin(npc.exercisePhase * 0.35) * dt * 0.65;
        }
      }

      npc.stateTimer -= dt;
      if (npc.stateTimer <= 0) {
        npc.visualRoot.position.y = 0;
        npc.targetActivity = null;
        this.pickNextBathingActivity(npc);
      }
      return;
    }

    // Temple Worshippers, Priests, Viewing Passage Spectators & NE Tholos Plaza Citizens
    if (npc.state === 'worshipping') {
      npc.visualRoot.position.y = 0;
      this.playClip(npc, 'idle');
      if (npc.roomId === 'temple_precinct') {
        let diff = -Math.PI / 2 - npc.yaw;
        while (diff > Math.PI) diff -= Math.PI * 2;
        while (diff < -Math.PI) diff += Math.PI * 2;
        npc.yaw += diff * Math.min(1, dt * 3.0);
      } else if (npc.roomId === 'sacred_spring') {
        const targetYaw = npc.position.z < -15.0 ? 0 : Math.PI;
        let diff = targetYaw - npc.yaw;
        while (diff > Math.PI) diff -= Math.PI * 2;
        while (diff < -Math.PI) diff += Math.PI * 2;
        npc.yaw += diff * Math.min(1, dt * 3.0);
      }

      npc.stateTimer -= dt;
      if (npc.stateTimer <= 0) {
        npc.targetActivity = null;
        if (
          !npc.isAmbient &&
          npc.activityFocus !== 'worship' &&
          npc.activityFocus !== 'priest' &&
          npc.activityFocus !== 'plaza' &&
          Math.random() < 0.35
        ) {
          npc.state = 'leaving';
          npc.path = this.buildPathTo(npc.position, this.getNearestPublicExit(npc.position), this.getAccessLevel(npc));
        } else {
          this.pickNextBathingActivity(npc);
        }
      }
      return;
    }

    if (npc.state === 'soaking' || npc.state === 'needs_grooming' || npc.state === 'lounging') {
      if (npc.state === 'soaking' && npc.targetPoolId) {
        const pr = this.world.pools.get(npc.targetPoolId);
        if (pr) {
          const grimeRate = Math.max(0.25, 0.95 - upgrades.aqueductFilter * 0.22);
          pr.state.clarity = Math.max(8, pr.state.clarity - grimeRate * dt);
          if (pr.state.clarity < 45) npc.satisfaction = Math.max(5, npc.satisfaction - dt * 1.4);
          else if (pr.state.clarity > 75) npc.satisfaction = Math.min(100, npc.satisfaction + dt * 0.5);
          if (pr.state.bloodLevel > 18) {
            this.makeNpcFlee(npc, 'blood swirling in the bathwater');
            return;
          }
        }
      }

      if (npc.state === 'needs_grooming') {
        npc.satisfaction = Math.max(10, npc.satisfaction - dt * 0.4);
      }

      npc.stateTimer -= dt;
      if (npc.stateTimer <= 0) {
        npc.targetPoolId = null;
        npc.targetAlcoveId = null;
        npc.targetActivity = null;
        if (!npc.isAmbient && Math.random() < 0.42 && npc.role !== 'senator') {
          npc.state = 'leaving';
          npc.path = this.buildPathTo(npc.position, this.getNearestPublicExit(npc.position), this.getAccessLevel(npc));
        } else {
          this.pickNextBathingActivity(npc);
        }
      }
    }
  }

  private runNpcPerception(
    npc: RomanNpc,
    dt: number,
    player: PlayerController,
    playerPos: THREE.Vector3,
    playerDoingCrime: boolean,
    subterfugeLevel: number,
    _watchActive: boolean
  ): void {
    // A. Spot player committing a crime / holding contraband / dragging body
    if (playerDoingCrime) {
      const vis = this.canNpcSeePoint(npc, playerPos, player.crouching, subterfugeLevel);
      if (vis > 0.05) {
        const fillRate = (npc.role === 'guard' ? 120 : 72) * vis;
        npc.awareness = Math.min(100, npc.awareness + fillRate * dt);
        if (npc.awareness >= 100) {
          const crime =
            player.carryItem?.type === 'body'
              ? 'you dragging a corpse'
              : player.beltItem === 'pugio'
                ? 'a drawn Roman dagger'
                : player.activeAction?.kind === 'drown_victim'
                  ? 'a drowning'
                  : player.activeAction?.kind === 'poison_oil'
                    ? 'tampering with bath oils'
                    : 'suspicious illicit conduct';
          if (npc.role === 'guard') {
            this.onGuardCaughtRedHanded?.(crime);
          } else {
            this.makeNpcFlee(npc, crime);
          }
          return;
        }
      } else {
        npc.awareness = Math.max(0, npc.awareness - dt * 28);
      }
    } else {
      npc.awareness = Math.max(0, npc.awareness - dt * 35);
    }

    // B. Spot unhidden corpses on the floor
    for (const other of this.npcs) {
      if (other.id === npc.id || other.state !== 'dead') continue;
      const vis = this.canNpcSeePoint(npc, other.position, false, 1);
      if (vis > 0.12) {
        if (npc.role === 'guard') {
          this.onGuardCaughtRedHanded?.(`the corpse of ${other.name}`);
          return;
        }
        this.makeNpcFlee(npc, `the body of ${other.name}`);
        return;
      }
    }

    // C. Spot uncleaned bloodstains on marble
    for (const bs of this.world.bloodStains) {
      if (npc.discoveredEvidence.has(bs.data.id)) continue;
      const vis = this.canNpcSeePoint(npc, new THREE.Vector3(bs.data.x, bs.data.y, bs.data.z), false, 1);
      if (vis > 0.25) {
        npc.discoveredEvidence.add(bs.data.id);
        if (npc.role === 'guard') {
          this.flagGuardMinorEvidence(npc, 'fresh bloodstains on the marble floor');
        } else {
          this.makeNpcFlee(npc, 'bloodstains on the marble floor');
        }
        return;
      }
    }

    // D. Guard checks crimson pools or lethally overheated Caldarium (Men's or Women's!)
    if (npc.role === 'guard' && !npc.guardBribed) {
      for (const pr of this.world.pools.values()) {
        if (pr.state.roomId === npc.roomId && pr.state.bloodLevel > 22 && !npc.discoveredEvidence.has(pr.state.id)) {
          npc.discoveredEvidence.add(pr.state.id);
          this.flagGuardMinorEvidence(npc, `blood-tainted water in the ${pr.state.name}`);
          return;
        }
      }
      if (npc.roomId === 'caldarium' && this.world.climates.caldarium.temperature > 56 && !npc.discoveredEvidence.has('overheat')) {
        npc.discoveredEvidence.add('overheat');
        this.flagGuardMinorEvidence(npc, "lethally overheated Men's Caldarium vents");
      } else if (
        npc.roomId === 'east_womens' &&
        (this.world.climates.east_womens?.temperature ?? 34) > 56 &&
        !npc.discoveredEvidence.has('overheat_womens')
      ) {
        npc.discoveredEvidence.add('overheat_womens');
        this.flagGuardMinorEvidence(npc, "lethally overheated Women's East Caldarium");
      }
    }
  }

  private flagGuardMinorEvidence(guard: RomanNpc, clue: string): void {
    if (guard.guardBribed) return;
    if (guard.guardFoundMinor) {
      // Second clue without bribing -> Arrest!
      this.onGuardCaughtRedHanded?.(`multiple counts of criminal evidence (${clue})`);
      return;
    }
    guard.guardFoundMinor = true;
    this.onGuardFoundMinor?.(guard, clue);
  }
}
