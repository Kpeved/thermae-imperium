import * as THREE from 'three';
import { AssetBank, CharModelName } from '../core/assets';
import { SoundEngine } from '../core/audio';
import { NpcGender, NpcRole, NpcState, RoomId, ServusOrder } from '../types';
import { findWalkableFloor, getRoomAt, isInsidePool2D, OIL_ALCOVES, POOLS, SUB_Y } from '../world/blueprint';
import { BathhouseWorld } from '../world/bathhouse';
import { PlayerController } from './player';

export interface WitnessEvent {
  npc: RomanNpc;
  reason: string;
  severity: 'minor' | 'major';
}

export type NpcActivityFocus = 'bath' | 'gym' | 'worship' | 'plaza';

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
  targetActivity: 'bath' | 'gym' | 'worship' | 'plaza' | null;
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

// 1:1 4th-Century Aquae Sulis v2 Master Navigation Nodes (exact match to blueprint.ts & spec.py!)
export const NAV_NODES: Record<string, THREE.Vector3> = {
  // Precinct Sanctuary Gate & NE Tholos Civic Plaza
  gate: new THREE.Vector3(-13.6, 0, -38.0),
  plaza_gate: new THREE.Vector3(-10.5, 0, -38.0),
  plaza_tholos: new THREE.Vector3(1.5, 0, -26.5),
  plaza_market: new THREE.Vector3(-7.0, 0, -23.5),

  // Temple of Sulis Minerva Inner Courtyard
  precinct_c: new THREE.Vector3(-17.5, 0, -38.0),
  precinct_altar: new THREE.Vector3(-19.0, 0, -36.5),
  precinct_s: new THREE.Vector3(-19.6, 0, -25.6),

  // Sacred Spring Reservoir Gallery & Vaulted Passage
  spring_n: new THREE.Vector3(-19.6, 0, -23.2),
  spring_ne: new THREE.Vector3(-14.7, 0, -23.2),
  spring_e: new THREE.Vector3(-14.7, 0, -18.0),
  spring_pass_e: new THREE.Vector3(-14.7, 0, -10.0),
  spring_pass_w: new THREE.Vector3(-19.3, 0, -10.0),

  // Great Bath Basilica Hall Perimeter Schola & South Gym Portal
  great_nw: new THREE.Vector3(-12.0, 0, -7.2),
  great_n: new THREE.Vector3(0.0, 0, -7.2),
  great_ne: new THREE.Vector3(12.0, 0, -7.2),
  great_w: new THREE.Vector3(-12.0, 0, 0.0),
  great_e: new THREE.Vector3(12.0, 0, 0.0),
  great_sw: new THREE.Vector3(-12.0, 0, 7.2),
  great_s: new THREE.Vector3(0.0, 0, 7.2),
  great_s_portal: new THREE.Vector3(0.0, 0, 10.4),

  // Men's Circular Bath (Frigidarium) & West Heated Suite
  arch_w: new THREE.Vector3(-14.0, 0, 0.0),
  frig_e: new THREE.Vector3(-15.0, 0, 0.0),
  frig_s: new THREE.Vector3(-19.3, 0, 3.2),
  cald_door_e: new THREE.Vector3(-23.6, 0, 1.8),
  cald_door_w: new THREE.Vector3(-25.4, 0, 1.8),
  west_l: new THREE.Vector3(-28.6, 0, 2.0),
  west_lac: new THREE.Vector3(-29.0, 0, 8.8),
  west_ante: new THREE.Vector3(-34.6, 0, 0.6),
  west_cald: new THREE.Vector3(-35.5, 0, 8.0),

  // South Outdoor Roman Gym (Palaestra), Vestibule & Forecourt
  gym_vest: new THREE.Vector3(-19.3, 0, 7.0),
  gym_fore: new THREE.Vector3(-21.2, 0, 11.2),
  gym_conn: new THREE.Vector3(-16.2, 0, 10.8),
  gym_trigon: new THREE.Vector3(-5.5, 0, 14.4),
  gym_wrestle: new THREE.Vector3(8.5, 0, 14.4),
  gym_portico: new THREE.Vector3(1.5, 0, 18.0),
  gym_c: new THREE.Vector3(0.0, 0, 14.4),

  // Women's East Suite — Lucas Bath & Rooms F, E, D, SE Hall
  arch_e: new THREE.Vector3(14.0, 0, 0.0),
  tep_w: new THREE.Vector3(15.6, 0, 0.0),
  tep_s: new THREE.Vector3(19.3, 0, 6.8),
  tep_n: new THREE.Vector3(19.3, 0, -6.8),
  womens_door_w: new THREE.Vector3(23.6, 0, -2.9),
  womens_door_e: new THREE.Vector3(25.4, 0, -2.9),
  womens_e_door_w: new THREE.Vector3(23.6, 0, 4.1),
  womens_e_door_e: new THREE.Vector3(25.4, 0, 4.1),
  womens_f: new THREE.Vector3(30.5, 0, -3.0),
  womens_e: new THREE.Vector3(30.5, 0, 4.1),
  womens_d: new THREE.Vector3(30.5, 0, 10.6),
  womens_se: new THREE.Vector3(32.0, 0, 17.5),

  // Subterranean Dual Hypocausts & Vaulted Great Drain
  staff_a_top: new THREE.Vector3(-12.7, 0, 8.6),
  staff_a_turn: new THREE.Vector3(-12.7, 0, 11.2),
  staff_a_bot: new THREE.Vector3(-22.0, SUB_Y, 11.2),
  praef_w: new THREE.Vector3(-31.0, SUB_Y, 6.0),
  praef_e: new THREE.Vector3(30.5, SUB_Y, -1.0),
};

// Internal doorway & pool-clearance corner helper nodes for 100% wall-free Dijkstra pathfinding
const EXTRA_NAV_NODES: Record<string, THREE.Vector3> = {
  plaza_nw: new THREE.Vector3(-7.0, 0, -34.5),
  plaza_s_turn: new THREE.Vector3(-2.0, 0, -25.5),
  great_se: new THREE.Vector3(12.0, 0, 7.2),
  frig_nw_pass: new THREE.Vector3(-19.3, 0, -7.2),
  frig_ne_pass: new THREE.Vector3(-14.8, 0, -7.2),
  west_oblong_door: new THREE.Vector3(-28.5, 0, -1.4),
  west_oblong: new THREE.Vector3(-28.5, 0, -2.3),
  west_lac_door: new THREE.Vector3(-29.0, 0, 5.4),
  west_ante_door: new THREE.Vector3(-32.6, 0, 1.4),
  west_bath_door: new THREE.Vector3(-36.8, 0, 0.2),
  west_bath: new THREE.Vector3(-37.6, 0, 0.2),
  west_cald_door: new THREE.Vector3(-34.7, 0, 4.2),
  west_lac_w: new THREE.Vector3(-32.6, 0, 8.8),
  gym_vest_sw: new THREE.Vector3(-21.2, 0, 8.2),
  gym_conn_e: new THREE.Vector3(-13.2, 0, 11.2),
  gym_east_porch: new THREE.Vector3(24.5, 0, 15.8),
  tep_nw: new THREE.Vector3(15.6, 0, -6.8),
  tep_ne: new THREE.Vector3(23.6, 0, -6.8),
  tep_sw: new THREE.Vector3(15.6, 0, 6.8),
  tep_se: new THREE.Vector3(23.6, 0, 6.8),
  womens_f_plunge: new THREE.Vector3(27.0, 0, -6.0),
  womens_se_door: new THREE.Vector3(32.4, 0, 13.6),
  sub_w_jct: new THREE.Vector3(-25.8, SUB_Y, 11.2),
  sub_e_jct: new THREE.Vector3(26.0, SUB_Y, 11.2),
  sub_e_ent: new THREE.Vector3(26.0, SUB_Y, 6.8),
};

const ALL_NAV_NODES: Record<string, THREE.Vector3> = {
  ...NAV_NODES,
  ...EXTRA_NAV_NODES,
};

// Every edge verified against WALK_ZONES & DOORWAYS in blueprint.ts and spec.py!
const NAV_EDGES: Array<[string, string, number?]> = [
  // NE Civic Plaza <-> Precinct Sanctuary Gate
  ['gate', 'plaza_gate'],
  ['plaza_gate', 'plaza_tholos'],
  ['plaza_gate', 'plaza_nw'],
  ['plaza_nw', 'plaza_market'],
  ['plaza_market', 'plaza_s_turn'],
  ['plaza_s_turn', 'plaza_tholos'],

  // Temple Precinct <-> Sacred Spring
  ['gate', 'precinct_c'],
  ['precinct_c', 'precinct_altar'],
  ['precinct_altar', 'precinct_s'],
  ['precinct_s', 'spring_n'],

  // Sacred Spring Gallery & Vaulted Passage
  ['spring_n', 'spring_ne'],
  ['spring_ne', 'spring_e'],
  ['spring_e', 'spring_pass_e'],
  ['spring_pass_e', 'spring_pass_w'],
  // Grand 3.4m arch ss_to_cb (Z=-8.4, X=-21.0..-17.6) into Circular Bath North walkway
  ['spring_pass_w', 'frig_nw_pass'],

  // Circular Bath North walkway & Great Bath NW arch (gb_to_ss_pass at X=-14.0, Z=-8.2..-6.4)
  ['frig_nw_pass', 'frig_ne_pass'],
  ['frig_ne_pass', 'great_nw'],
  ['frig_ne_pass', 'frig_e'],

  // Great Bath Basilica Hall Perimeter Schola
  ['great_nw', 'great_n'],
  ['great_n', 'great_ne'],
  ['great_nw', 'great_w'],
  ['great_w', 'great_sw'],
  ['great_ne', 'great_e'],
  ['great_e', 'great_se'],
  ['great_sw', 'great_s'],
  ['great_s', 'great_se'],
  ['great_s', 'great_s_portal'],
  ['great_s_portal', 'gym_c'],

  // Circular Bath (Frigidarium)
  ['great_w', 'arch_w'],
  ['arch_w', 'frig_e'],
  ['frig_e', 'frig_s'],
  ['frig_s', 'cald_door_e'],
  ['frig_s', 'gym_vest'],

  // Men's West Heated Suite (via door_caldarium at X=-24.6, Z=1.8)
  ['cald_door_e', 'cald_door_w'],
  ['cald_door_w', 'west_l'],
  ['west_l', 'west_oblong_door'],
  ['west_oblong_door', 'west_oblong'],
  ['west_l', 'west_lac_door'],
  ['west_lac_door', 'west_lac'],
  ['west_l', 'west_ante_door'],
  ['west_ante_door', 'west_ante'],
  ['west_ante', 'west_bath_door'],
  ['west_bath_door', 'west_bath'],
  ['west_ante', 'west_cald_door'],
  ['west_cald_door', 'west_cald'],
  ['west_cald', 'west_lac_w'],
  ['west_lac_w', 'west_lac'],

  // South Outdoor Roman Gym (Palaestra), Vestibule & Forecourt
  ['gym_vest', 'gym_vest_sw'],
  ['gym_vest_sw', 'gym_fore'],
  ['gym_fore', 'gym_conn'],
  ['gym_conn', 'gym_conn_e'],
  ['gym_conn_e', 'gym_trigon'],
  ['gym_trigon', 'gym_c'],
  ['gym_c', 'gym_wrestle'],
  ['gym_trigon', 'gym_portico'],
  ['gym_c', 'gym_portico'],
  ['gym_wrestle', 'gym_portico'],
  // East Connector Porch to Women's SE Hall (weighted higher so women route naturally via Lucas Bath)
  ['gym_wrestle', 'gym_east_porch', 1.45],
  ['gym_east_porch', 'womens_se', 1.45],

  // Women's Wing — East / Lucas Bath
  ['great_e', 'arch_e'],
  ['arch_e', 'tep_w'],
  ['tep_w', 'tep_nw'],
  ['tep_nw', 'tep_n'],
  ['tep_n', 'tep_ne'],
  ['tep_ne', 'womens_door_w'],
  ['tep_w', 'tep_sw'],
  ['tep_sw', 'tep_s'],
  ['tep_s', 'tep_se'],
  ['tep_se', 'womens_e_door_w'],
  ['womens_door_w', 'womens_e_door_w'],

  // Women's East Heated Suite (Rooms F, E, D & SE Hall)
  ['womens_door_w', 'womens_door_e'],
  ['womens_door_e', 'womens_f'],
  ['womens_f', 'womens_f_plunge'],
  ['womens_e_door_w', 'womens_e_door_e'],
  ['womens_e_door_e', 'womens_e'],
  ['womens_f', 'womens_e'],
  ['womens_e', 'womens_d'],
  ['womens_d', 'womens_se_door'],
  ['womens_se_door', 'womens_se'],

  // Subterranean Dual Hypocausts & Vaulted Great Drain (via Staff Stair A)
  ['great_sw', 'staff_a_top'],
  ['staff_a_top', 'staff_a_turn'],
  ['staff_a_turn', 'staff_a_bot'],
  ['staff_a_bot', 'sub_w_jct'],
  ['sub_w_jct', 'praef_w'],
  ['staff_a_bot', 'sub_e_jct'],
  ['sub_e_jct', 'sub_e_ent'],
  ['sub_e_ent', 'praef_e'],
];

const NAV_ADJ: Map<string, Array<{ to: string; cost: number }>> = new Map();
for (const key of Object.keys(ALL_NAV_NODES)) {
  NAV_ADJ.set(key, []);
}
for (const [a, b, mult] of NAV_EDGES) {
  const va = ALL_NAV_NODES[a];
  const vb = ALL_NAV_NODES[b];
  if (!va || !vb) continue;
  const dist = va.distanceTo(vb) * (mult ?? 1.0);
  NAV_ADJ.get(a)!.push({ to: b, cost: dist });
  NAV_ADJ.get(b)!.push({ to: a, cost: dist });
}

function getNavZoneAndCandidates(pos: THREE.Vector3): { zone: string; candidates: string[] } {
  const { x, y, z } = pos;
  const room = getRoomAt(x, y, z);

  if (y < -1.7) {
    if (x < -24.0 && z < 10.2) return { zone: 'sub_west', candidates: ['praef_w', 'sub_w_jct'] };
    if (x > 24.0 && z < 10.2) return { zone: 'sub_east', candidates: ['praef_e', 'sub_e_ent', 'sub_e_jct'] };
    return { zone: 'sub_tunnel', candidates: ['staff_a_bot', 'sub_w_jct', 'sub_e_jct'] };
  }

  switch (room) {
    case 'north_plaza':
      if (x < -5.2 && z > -33.6) return { zone: 'plaza_portico', candidates: ['plaza_market', 'plaza_nw'] };
      return { zone: 'plaza_open', candidates: ['plaza_gate', 'plaza_tholos', 'plaza_nw', 'plaza_s_turn'] };
    case 'temple_precinct':
      return { zone: 'temple_precinct', candidates: ['gate', 'precinct_c', 'precinct_altar', 'precinct_s'] };
    case 'sacred_spring':
      if (z < -12.0) return { zone: 'spring_gallery', candidates: ['spring_n', 'spring_ne', 'spring_e'] };
      return { zone: 'spring_passage', candidates: ['spring_pass_e', 'spring_pass_w'] };
    case 'atrium':
      if (z > 8.6 && Math.abs(x) < 3.0) return { zone: 'atrium_s_exedra', candidates: ['great_s_portal', 'great_s'] };
      return {
        zone: 'atrium_main',
        candidates: ['great_nw', 'great_n', 'great_ne', 'great_w', 'great_e', 'great_sw', 'great_s', 'great_se', 'staff_a_top'],
      };
    case 'frigidarium':
      if (z < -5.0) return { zone: 'frig_north', candidates: ['frig_nw_pass', 'frig_ne_pass'] };
      return { zone: 'frig_main', candidates: ['arch_w', 'frig_e', 'frig_s', 'cald_door_e', 'frig_ne_pass'] };
    case 'caldarium':
      if (z < -1.4 && x > -32.6) return { zone: 'west_oblong', candidates: ['west_oblong', 'west_oblong_door'] };
      if (z >= 5.4 && x > -32.6) return { zone: 'west_lac', candidates: ['west_lac', 'west_lac_door'] };
      if (x < -36.8) return { zone: 'west_bath', candidates: ['west_bath', 'west_bath_door'] };
      if (x <= -32.6 && z >= 4.2) return { zone: 'west_cald', candidates: ['west_cald', 'west_cald_door', 'west_lac_w'] };
      if (x <= -32.6) return { zone: 'west_ante', candidates: ['west_ante', 'west_ante_door', 'west_bath_door', 'west_cald_door'] };
      return { zone: 'west_l', candidates: ['cald_door_w', 'west_l', 'west_oblong_door', 'west_lac_door', 'west_ante_door'] };
    case 'south_gym':
      if (x < -14.0 && z < 9.0) return { zone: 'gym_vest', candidates: ['gym_vest', 'gym_vest_sw'] };
      if (x < -18.8 && z >= 9.0) return { zone: 'gym_fore', candidates: ['gym_fore', 'gym_vest_sw'] };
      if (x < -13.8 && z >= 9.0 && z < 12.4) return { zone: 'gym_conn', candidates: ['gym_conn', 'gym_conn_e'] };
      if (x < -13.8 && z >= 12.4) return { zone: 'gym_latrine', candidates: ['gym_fore'] };
      return { zone: 'gym_yard', candidates: ['gym_conn_e', 'gym_trigon', 'gym_c', 'gym_wrestle', 'gym_portico', 'gym_east_porch'] };
    case 'tepidarium':
      return {
        zone: 'tepidarium',
        candidates: ['arch_e', 'tep_w', 'tep_nw', 'tep_n', 'tep_ne', 'tep_sw', 'tep_s', 'tep_se', 'womens_door_w', 'womens_e_door_w'],
      };
    case 'east_womens':
      if (z < 0.6) return { zone: 'womens_f', candidates: ['womens_door_e', 'womens_f', 'womens_f_plunge'] };
      if (z < 7.6) return { zone: 'womens_e', candidates: ['womens_e_door_e', 'womens_e'] };
      if (z < 13.6) return { zone: 'womens_d', candidates: ['womens_d', 'womens_se_door'] };
      return { zone: 'womens_se', candidates: ['womens_se', 'womens_se_door'] };
    case 'tunnel':
      return { zone: 'stair_a_upper', candidates: ['staff_a_turn', 'staff_a_top'] };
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

  private assignGuestInitialPlan(npc: RomanNpc): void {
    // Immediate specialized ambient plans for South Gym athletes, Temple worshippers, and NE Plaza merchants
    if (npc.activityFocus === 'gym') {
      this.sendToGymActivity(npc, true);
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
    //  - Female guests -> Women's East Changing Room D cubbies (rackIndex >= 1)
    //  - Male guests   -> Great Bath North Exedra cubbies (rackIndex === 0)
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
        cubbySpot = new THREE.Vector3(27.3, 0, freeCubby.worldPos.z);
      } else if (freeCubby.state.rackIndex === 2) {
        cubbySpot = new THREE.Vector3(33.7, 0, freeCubby.worldPos.z);
      } else {
        cubbySpot = new THREE.Vector3(freeCubby.worldPos.x, 0, -9.55);
      }
      npc.path = this.buildPathTo(npc.position, cubbySpot);
    } else {
      this.pickNextBathingActivity(npc);
    }
  }

  private sendToGymActivity(npc: RomanNpc, immediateIfClose = false): void {
    npc.targetPoolId = null;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'gym';

    // Alternate cleanly among Trigon Ball Court, Golden Sand Wrestling Ring, and South Colonnaded Portico
    const stations: Array<'trigon' | 'wrestle' | 'portico'> = ['trigon', 'wrestle', 'portico'];
    let station: 'trigon' | 'wrestle' | 'portico';
    if (immediateIfClose) {
      if (Math.abs(npc.position.x - 8.5) < 4.5 && npc.position.z > 12.0) {
        station = 'wrestle';
      } else if (Math.abs(npc.position.x + 5.5) < 4.5 && npc.position.z > 12.0) {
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
      dest = new THREE.Vector3(-5.5 + (Math.random() - 0.5) * 2.8, 0, 14.4 + (Math.random() - 0.5) * 1.8);
    } else if (station === 'wrestle') {
      dest = new THREE.Vector3(8.5 + (Math.random() - 0.5) * 4.2, 0, 14.4 + (Math.random() - 0.5) * 1.8);
    } else {
      dest = new THREE.Vector3(1.5 + (Math.random() - 0.5) * 9.0, 0, 18.0 + (Math.random() - 0.5) * 0.8);
    }

    if (immediateIfClose && npc.position.distanceTo(dest) < 3.4) {
      npc.path = [];
      npc.state = 'exercising';
      npc.stateTimer = 16 + Math.random() * 10;
      this.playClip(npc, station === 'portico' ? 'idle' : 'work_chore');
    } else {
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, dest);
      npc.stateTimer = 16 + Math.random() * 10;
    }
  }

  private sendToTempleWorship(npc: RomanNpc, immediateIfClose = false): void {
    npc.targetPoolId = null;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'worship';

    // Stand near the Temple Sacrificial Altar (-19.2, 0, -38.0) facing West toward Sulis Minerva & Gorgon Pediment!
    const spots = [
      new THREE.Vector3(-19.0, 0, -37.2),
      new THREE.Vector3(-19.2, 0, -39.2),
      new THREE.Vector3(-18.4, 0, -36.2),
      new THREE.Vector3(-18.6, 0, -38.4),
    ];
    const dest = spots[Math.floor(Math.random() * spots.length)].clone();
    dest.x += (Math.random() - 0.5) * 0.6;
    dest.z += (Math.random() - 0.5) * 0.6;

    if (immediateIfClose && npc.position.distanceTo(dest) < 3.2) {
      npc.path = [];
      npc.state = 'worshipping';
      npc.yaw = -Math.PI / 2; // Face West (-X) toward the Temple of Sulis Minerva & 3D Gorgon Pediment!
      npc.stateTimer = 18 + Math.random() * 12;
      this.playClip(npc, 'idle');
    } else {
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, dest);
      npc.stateTimer = 18 + Math.random() * 12;
    }
  }

  private sendToPlazaStroll(npc: RomanNpc, immediateIfClose = false): void {
    npc.targetPoolId = null;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'plaza';

    const plazaSpots = [
      new THREE.Vector3(1.5, 0, -26.5),   // West apron of Corinthian Tholos
      new THREE.Vector3(6.5, 0, -20.6),   // South of Tholos looking across plaza
      new THREE.Vector3(12.2, 0, -26.5),  // East side of Tholos
      new THREE.Vector3(-7.0, 0, -23.5),  // Market Portico south bay
      new THREE.Vector3(-7.0, 0, -29.0),  // Market Portico north bay
      new THREE.Vector3(-2.4, 0, -25.4),  // Between wooden market stalls
      new THREE.Vector3(-10.2, 0, -37.2), // Near Monumental Precinct Archway
    ];
    const dest = plazaSpots[Math.floor(Math.random() * plazaSpots.length)].clone();
    dest.x += (Math.random() - 0.5) * 1.1;
    dest.z += (Math.random() - 0.5) * 1.1;

    if (immediateIfClose && npc.position.distanceTo(dest) < 3.0) {
      npc.path = [];
      npc.state = 'worshipping';
      npc.yaw = Math.atan2(6.5 - npc.position.x, -26.5 - npc.position.z); // Admire the Corinthian Tholos
      npc.stateTimer = 14 + Math.random() * 10;
      this.playClip(npc, 'idle');
    } else {
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, dest);
      npc.stateTimer = 14 + Math.random() * 10;
    }
  }

  private samplePoolTarget(pool: (typeof POOLS)[number]): THREE.Vector3 {
    if (pool.circle) {
      const ang = Math.random() * Math.PI * 2;
      const rad = Math.max(0.3, Math.min(pool.circle.radius - 0.85, 0.45 + Math.random() * (pool.circle.radius - 1.25)));
      return new THREE.Vector3(
        pool.circle.cx + Math.cos(ang) * rad,
        pool.floorY * 0.82,
        pool.circle.cz + Math.sin(ang) * rad
      );
    }
    if (pool.id === 'impluvium') {
      return new THREE.Vector3(
        (Math.random() - 0.5) * 13.0,
        pool.floorY * 0.85,
        (Math.random() - 0.5) * 5.6
      );
    }
    const spanX = Math.max(0.6, (pool.maxX - pool.minX) - 1.4);
    const spanZ = Math.max(0.6, (pool.maxZ - pool.minZ) - 1.4);
    return new THREE.Vector3(
      (pool.minX + pool.maxX) * 0.5 + (Math.random() - 0.5) * spanX * 0.72,
      pool.floorY * 0.82,
      (pool.minZ + pool.maxZ) * 0.5 + (Math.random() - 0.5) * spanZ * 0.72
    );
  }

  private sendToPool(npc: RomanNpc, poolId: (typeof POOLS)[number]['id']): void {
    const pool = POOLS.find((p) => p.id === poolId) ?? POOLS[0];
    npc.targetPoolId = pool.id;
    npc.targetAlcoveId = null;
    npc.targetActivity = 'bath';
    npc.state = 'walking';
    npc.path = this.buildPathTo(npc.position, this.samplePoolTarget(pool));
    npc.stateTimer = 22 + Math.random() * 14;
  }

  private pickNextBathingActivity(npc: RomanNpc): void {
    const roll = Math.random();
    const caldDoor = this.world.doors.get('door_caldarium');
    const canEnterMensCaldarium = !(caldDoor && caldDoor.barred);
    const womensDoor = this.world.doors.get('door_womens_caldarium');
    const canEnterWomensCaldarium = !(womensDoor && womensDoor.barred);

    // === SPECIALIZED AMBIENT PATRON LOOPS ===
    if (npc.activityFocus === 'gym') {
      // Athletes work out in the South Outdoor Roman Gym, occasionally cooling off in Circular Bath or Great Bath!
      if (npc.roomId === 'south_gym' && roll < 0.30) {
        this.sendToPool(npc, Math.random() < 0.6 ? 'frigidarium' : 'impluvium');
      } else {
        this.sendToGymActivity(npc, false);
      }
      return;
    }

    if (npc.activityFocus === 'worship') {
      if (roll < 0.65) {
        this.sendToTempleWorship(npc, false);
      } else {
        this.sendToPlazaStroll(npc, false);
      }
      return;
    }

    if (npc.activityFocus === 'plaza') {
      if (roll < 0.78) {
        this.sendToPlazaStroll(npc, false);
      } else {
        this.sendToTempleWorship(npc, false);
      }
      return;
    }

    // === FEMALE PATRONS: WOMEN'S EAST SUITE, LUCAS BATH, GREAT BATH & TEMPLE ALTAR ===
    if (npc.gender === 'female') {
      // 1. Women's East Tepidarium E Oil & Strigil Grooming Alcoves (alcove_oil_1, alcove_oil_2)
      if (npc.wantsGrooming && !npc.groomed && roll < 0.36) {
        const womensAlcoves = OIL_ALCOVES.filter((a) => a.id === 'alcove_oil_1' || a.id === 'alcove_oil_2');
        const alc = womensAlcoves[Math.floor(Math.random() * womensAlcoves.length)] ?? OIL_ALCOVES[0];
        npc.targetAlcoveId = alc.id;
        npc.targetPoolId = null;
        npc.targetActivity = 'bath';
        npc.state = 'walking';
        npc.path = this.buildPathTo(npc.position, new THREE.Vector3(alc.benchX, 0, alc.benchZ));
        npc.stateTimer = 28;
        return;
      }

      // 2. Women's East Caldarium Hot Plunge (east_womens_south)
      if (canEnterWomensCaldarium && roll < 0.56) {
        this.sendToPool(npc, 'east_womens_south');
        return;
      }

      // 3. Temple Sacrificial Altar devotion
      if (roll < 0.68) {
        this.sendToTempleWorship(npc, false);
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

    // === MALE PATRONS: MEN'S WEST SUITE, CIRCULAR BATH, GREAT BATH & SOUTH OUTDOOR GYM ===
    // 1. Men's Tepidarium L Oil & Strigil Alcove (alcove_oil_3)
    if (canEnterMensCaldarium && npc.wantsGrooming && !npc.groomed && roll < 0.32) {
      const alc = OIL_ALCOVES.find((a) => a.id === 'alcove_oil_3') ?? OIL_ALCOVES[0];
      npc.targetAlcoveId = alc.id;
      npc.targetPoolId = null;
      npc.targetActivity = 'bath';
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, new THREE.Vector3(alc.benchX, 0, alc.benchZ));
      npc.stateTimer = 28;
      return;
    }

    // 2. Men's West Heated Suite (Oblong Bath, Far-West Bath, or SW Domed Laconicum!)
    if (canEnterMensCaldarium && (npc.role === 'senator' || roll < 0.56)) {
      const westPick = Math.random();
      if (westPick < 0.42) {
        this.sendToPool(npc, 'caldarium_west');
      } else if (westPick < 0.78) {
        this.sendToPool(npc, 'caldarium_east');
      } else {
        // Dry sweat lounge in the Men's SW Circular Domed Laconicum!
        npc.targetPoolId = null;
        npc.targetAlcoveId = null;
        npc.targetActivity = 'bath';
        npc.state = 'walking';
        const lacSpot = new THREE.Vector3(
          NAV_NODES.west_lac.x + (Math.random() - 0.5) * 2.0,
          0,
          NAV_NODES.west_lac.z + (Math.random() - 0.5) * 2.0
        );
        npc.path = this.buildPathTo(npc.position, lacSpot);
        npc.stateTimer = 20 + Math.random() * 12;
      }
      return;
    }

    // 3. South Outdoor Roman Gym (Palaestra) workout!
    if (npc.role !== 'senator' && roll < 0.76) {
      this.sendToGymActivity(npc, false);
      return;
    }

    // 4. Great Bath Emerald Pool or Men's Circular Cold Plunge
    this.sendToPool(npc, Math.random() < 0.52 ? 'impluvium' : 'frigidarium');
  }

  public sendServusToOrder(npc: RomanNpc, order: ServusOrder): void {
    npc.servusOrder = order;
    npc.state = 'working';
    const destMap: Record<ServusOrder, THREE.Vector3> = {
      atrium: new THREE.Vector3(9.5, 0, 7.2),
      tepidarium: new THREE.Vector3(15.6, 0, 2.2),
      frigidarium: new THREE.Vector3(-15.2, 0, 2.5),
      praefurnium: new THREE.Vector3(-31.0, SUB_Y, 6.0),
      wait: new THREE.Vector3(8.5, 0, 7.2),
    };
    npc.path = this.buildPathTo(npc.position, destMap[order]);
  }

  private assignGuardPatrol(npc: RomanNpc): void {
    npc.state = 'inspecting';
    npc.guardInspectPoints = [
      NAV_NODES.precinct_c.clone(),
      NAV_NODES.spring_e.clone(),
      NAV_NODES.great_n.clone(),
      NAV_NODES.great_s.clone(),
      NAV_NODES.gym_c.clone(),
      NAV_NODES.tep_w.clone(),
      NAV_NODES.womens_e.clone(),
      NAV_NODES.frig_e.clone(),
      NAV_NODES.west_l.clone(),
      NAV_NODES.praef_w.clone(),
      NAV_NODES.gate.clone(),
    ];
    npc.path = this.buildPathTo(npc.position, npc.guardInspectPoints.shift()!);
  }

  public buildPathTo(from: THREE.Vector3, to: THREE.Vector3): THREE.Vector3[] {
    const startInfo = getNavZoneAndCandidates(from);
    const endInfo = getNavZoneAndCandidates(to);

    // Direct straight-line walk only within the same sub-room & clear of central pools/monuments
    if (startInfo.zone === endInfo.zone) {
      const dist = Math.hypot(from.x - to.x, from.z - to.z);
      const hasCenterObstacle =
        startInfo.zone === 'atrium_main' ||
        startInfo.zone === 'frig_main' ||
        startInfo.zone === 'tepidarium' ||
        startInfo.zone === 'temple_precinct' ||
        startInfo.zone === 'plaza_open';
      if (!hasCenterObstacle || dist <= 4.2 || to.y < -0.3) {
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

    // Fast Dijkstra shortest path across the ~75-node 1:1 Aquae Sulis graph (<0.02ms)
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
        const alt = bestDist + edge.cost;
        const prevD = distMap.get(edge.to);
        if (prevD === undefined || alt < prevD) {
          distMap.set(edge.to, alt);
          prevMap.set(edge.to, cur);
        }
      }
    }

    const nodeIds: string[] = [];
    if (prevMap.has(endNode)) {
      let cur: string | undefined = endNode;
      while (cur !== undefined) {
        nodeIds.push(cur);
        cur = prevMap.get(cur);
      }
      nodeIds.reverse();
    } else {
      nodeIds.push(startNode, endNode);
    }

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
   * factoring in distance, vision cone, Caldarium/Women's Suite steam occlusion, crouch, and Aquae Sulis v2 stone walls!
   */
  public canNpcSeePoint(observer: RomanNpc, targetPos: THREE.Vector3, targetCrouching = false, subterfugeLevel = 1): number {
    if (observer.state === 'dead' || observer.state === 'dragged' || observer.state === 'incinerated' || observer.state === 'gone') {
      return 0;
    }
    // Must be on same vertical level
    if (Math.abs(observer.position.y - targetPos.y) > 2.2) return 0;

    const dx = targetPos.x - observer.position.x;
    const dz = targetPos.z - observer.position.z;
    const dist = Math.hypot(dx, dz);
    if (dist > 15.0) return 0;

    // Room wall occlusion: NPCs cannot see through solid Bath-stone walls between separate chambers
    const targetRoom = getRoomAt(targetPos.x, targetPos.y, targetPos.z);
    if (observer.roomId !== targetRoom) {
      const pair = [observer.roomId, targetRoom];
      const hasAtrium = pair.includes('atrium');

      // Great Bath <-> Circular Bath / Lucas Bath via Grand East/West Arches (|Z| <= 2.4)
      const openEastWest =
        hasAtrium &&
        (pair.includes('frigidarium') || pair.includes('tepidarium')) &&
        Math.abs(observer.position.z) <= 2.4 &&
        Math.abs(targetPos.z) <= 2.4;

      // Great Bath <-> South Outdoor Roman Gym via South Central Rectangular Exedra (X in [-2.4..2.4], Z >= 5.0)
      const openAtriumGym =
        hasAtrium &&
        pair.includes('south_gym') &&
        Math.abs(observer.position.x) <= 2.5 &&
        Math.abs(targetPos.x) <= 2.5 &&
        observer.position.z >= 5.0 &&
        targetPos.z >= 5.0;

      // Great Bath <-> Sacred Spring via NW arch X=-14.0, Z=-8.2..-6.4
      const openSpringAtrium =
        hasAtrium &&
        pair.includes('sacred_spring') &&
        observer.position.z >= -8.8 &&
        observer.position.z <= -6.0 &&
        targetPos.z >= -8.8 &&
        targetPos.z <= -6.0;

      // Temple Precinct <-> NE Tholos Civic Plaza via Monumental Precinct Gate (-13.6, -38.0)
      const openPrecinctPlaza =
        pair.includes('temple_precinct') &&
        pair.includes('north_plaza') &&
        Math.abs(observer.position.z + 38.0) <= 2.8 &&
        Math.abs(targetPos.z + 38.0) <= 2.8;

      // Temple Precinct <-> Sacred Spring via North Viewing Portal (Z=-24.2, X=-21.2..-18.0)
      const openPrecinctSpring =
        pair.includes('sacred_spring') &&
        pair.includes('temple_precinct') &&
        observer.position.x >= -21.8 &&
        observer.position.x <= -17.4 &&
        targetPos.x >= -21.8 &&
        targetPos.x <= -17.4;

      // Sacred Spring <-> Circular Bath via Vaulted Passage Arch (Z=-8.4, X=-21.0..-17.6)
      const openSpringFrig =
        pair.includes('sacred_spring') &&
        pair.includes('frigidarium') &&
        observer.position.x >= -21.4 &&
        observer.position.x <= -17.2 &&
        targetPos.x >= -21.4 &&
        targetPos.x <= -17.2;

      // Circular Bath <-> South Gym via South Vestibule Portal (Z=4.8, X=-21.2..-17.4)
      const openFrigGym =
        pair.includes('frigidarium') &&
        pair.includes('south_gym') &&
        observer.position.x >= -21.8 &&
        observer.position.x <= -17.0 &&
        targetPos.x >= -21.8 &&
        targetPos.x <= -17.0;

      // Lucas Bath <-> Women's East Suite via East Portals (open Room E portal at Z=4.1, or unbarred Room F door at Z=-2.9)
      const womensDoor = this.world.doors.get('door_womens_caldarium');
      const womensDoorOpen = !womensDoor || (womensDoor.open && !womensDoor.barred);
      const openTepWomens =
        pair.includes('tepidarium') &&
        pair.includes('east_womens') &&
        ((Math.abs(observer.position.z - 4.1) <= 1.8 && Math.abs(targetPos.z - 4.1) <= 1.8) ||
          (womensDoorOpen && Math.abs(observer.position.z + 2.9) <= 1.6 && Math.abs(targetPos.z + 2.9) <= 1.6));

      if (
        !openEastWest &&
        !openAtriumGym &&
        !openSpringAtrium &&
        !openPrecinctPlaza &&
        !openPrecinctSpring &&
        !openSpringFrig &&
        !openFrigGym &&
        !openTepWomens
      ) {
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
    npc.path = this.buildPathTo(npc.position, NAV_NODES.gate.clone());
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
      const inWomensHeated = npc.roomId === 'east_womens';
      if ((inMensHeated || inWomensHeated) && npc.role !== 'guard') {
        const roomTemp = inMensHeated ? caldClimate.temperature : (womensClimate?.temperature ?? 34);
        if (roomTemp >= 54) {
          const heatRate = (roomTemp - 52) * 0.95; // At 66°C -> ~13/sec (~7.5s collapse!)
          npc.heatStress = Math.min(100, npc.heatStress + heatRate * dt);
          if (npc.heatStress > 25 && npc.state !== 'overheating' && npc.state !== 'fleeing') {
            npc.state = 'overheating';
            npc.visualRoot.position.y = 0;
            if (inMensHeated) {
              const caldDoor = this.world.doors.get('door_caldarium');
              if (caldDoor && caldDoor.barred) {
                npc.path = this.buildPathTo(npc.position, NAV_NODES.cald_door_w.clone());
                this.playClip(npc, 'sweat_cough');
              } else {
                npc.path = this.buildPathTo(npc.position, NAV_NODES.great_w.clone());
                this.playClip(npc, 'stagger');
              }
            } else {
              const womensDoor = this.world.doors.get('door_womens_caldarium');
              if (womensDoor && womensDoor.barred) {
                npc.path = this.buildPathTo(npc.position, NAV_NODES.womens_door_e.clone());
                this.playClip(npc, 'sweat_cough');
              } else {
                npc.path = this.buildPathTo(npc.position, NAV_NODES.great_e.clone());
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

      // 3. Movement along waypoint path (respects BOTH door_caldarium at X=-24.6, Z=1.8 AND door_womens_caldarium at X=24.6, Z=-2.9!)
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

          // Check barred Men's West Caldarium door (X = -24.6, Z = 1.8)
          const caldDoor = this.world.doors.get('door_caldarium');
          const hittingMensBarred =
            caldDoor &&
            caldDoor.barred &&
            Math.abs(nz - 1.8) < 1.35 &&
            ((npc.position.x < -24.6 && nx >= -25.05) || (npc.position.x > -24.6 && nx <= -24.15));

          // Check barred Women's East Caldarium door (X = +24.6, Z = -2.9)
          const womensDoor = this.world.doors.get('door_womens_caldarium');
          const hittingWomensBarred =
            womensDoor &&
            womensDoor.barred &&
            Math.abs(nz + 2.9) < 1.35 &&
            ((npc.position.x > 24.6 && nx <= 25.05) || (npc.position.x < 24.6 && nx >= 24.15));

          if (hittingMensBarred || hittingWomensBarred) {
            const doorId = hittingMensBarred ? 'door_caldarium' : 'door_womens_caldarium';
            const wingName = hittingMensBarred ? "Men's Caldarium" : "Women's Caldarium";
            if (npc.role === 'guard') {
              // Guards spot a barred door as suspicious minor clue and force it open!
              this.world.setDoorBarred(doorId, false);
              this.world.setDoorOpen(doorId, true);
              this.sound.playBarLatch();
              this.flagGuardMinorEvidence(npc, `a barred ${wingName} door trapping guests`);
            } else {
              // Trapped bather pounds helplessly on barred door while coughing!
              npc.path = [];
              this.playClip(npc, npc.heatStress > 50 ? 'stagger' : 'sweat_cough');
            }
          } else {
            // Auto-open unbarred doors when NPC walks through
            for (const d of this.world.doors.values()) {
              if (!d.barred && !d.open && !d.spec.isEntranceGate) {
                if (Math.hypot(nx - d.spec.x, nz - d.spec.z) < 1.35 && Math.abs(npc.position.y - d.spec.y) < 1.2) {
                  this.world.setDoorOpen(d.spec.id, true);
                }
              }
            }
            const fl = findWalkableFloor(nx, nz, npc.position.y);
            npc.position.x = nx;
            npc.position.z = nz;
            if (fl.valid) npc.position.y += (fl.y - npc.position.y) * 0.35;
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
      // Escaped out Aquae Sulis Precinct Gate! Summons the Roman City Watch!
      npc.state = 'gone';
      npc.root.visible = false;
      this.onWitnessEscaped?.(npc, npc.witnessedCrime ?? 'a crime');
      return;
    }

    if (npc.state === 'leaving') {
      // Pay satisfaction tip before departing
      const tip =
        npc.satisfaction >= 78
          ? npc.role === 'senator'
            ? 85
            : npc.role === 'merchant'
              ? 30
              : 10
          : 0;
      if (tip > 0) this.onGuestPaid?.(0, tip, npc.name);
      // Free their cubby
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
      // Deposit valuables & purse in cubby!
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
        npc.path = this.buildPathTo(npc.position, nextPt);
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

    // Arrived at Temple of Sulis Minerva Altar or NE Tholos Plaza!
    if (npc.targetActivity === 'worship') {
      npc.state = 'worshipping';
      npc.yaw = -Math.PI / 2; // Face West (-X) directly toward Temple & 3D Gorgon Pediment
      npc.stateTimer = 18 + Math.random() * 12;
      this.playClip(npc, 'idle');
      return;
    }

    if (npc.targetActivity === 'plaza') {
      npc.state = 'worshipping';
      // Face toward the Corinthian Tholos (6.5, -26.5) or Market Shops (-8.5, -25)
      if (npc.position.x < -5.2) {
        npc.yaw = -Math.PI / 2;
      } else {
        npc.yaw = Math.atan2(6.5 - npc.position.x, -26.5 - npc.position.z);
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
      // If the amphora was already poisoned by the player, guest self-applies oil after a few seconds!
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

    // Dry sweat lounge (e.g. Men's Circular Domed Laconicum)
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
      // Servus helpers actively maintain their assigned zone!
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

    // Active Outdoor Roman Gym exercising (Trigon ball throws, Sand Wrestling sparring, Portico recovery)
    if (npc.state === 'exercising') {
      npc.exercisePhase += dt * (npc.exerciseStation === 'wrestle' ? 5.6 : 4.4);
      if (npc.exerciseStation === 'portico') {
        npc.visualRoot.position.y = 0;
        this.playClip(npc, 'idle');
      } else {
        this.playClip(npc, 'work_chore');
        // Lively athletic springy footwork bob in the wrestling sand or Trigon court!
        npc.visualRoot.position.y = Math.abs(Math.sin(npc.exercisePhase)) * 0.055;
        // Face any nearby sparring/Trigon partner in the gym!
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
          // Subtle athletic torso pivoting across the court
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

    // Temple of Sulis Minerva Worshippers & NE Tholos Plaza Citizens
    if (npc.state === 'worshipping') {
      npc.visualRoot.position.y = 0;
      this.playClip(npc, 'idle');
      if (npc.roomId === 'temple_precinct') {
        // Face West (-X) toward the Temple of Sulis Minerva & 3D Gorgon Pediment
        let diff = -Math.PI / 2 - npc.yaw;
        while (diff > Math.PI) diff -= Math.PI * 2;
        while (diff < -Math.PI) diff += Math.PI * 2;
        npc.yaw += diff * Math.min(1, dt * 3.0);
      }

      npc.stateTimer -= dt;
      if (npc.stateTimer <= 0) {
        npc.targetActivity = null;
        if (!npc.isAmbient && npc.activityFocus !== 'worship' && npc.activityFocus !== 'plaza' && Math.random() < 0.35) {
          npc.state = 'leaving';
          npc.path = this.buildPathTo(npc.position, NAV_NODES.gate.clone());
        } else {
          this.pickNextBathingActivity(npc);
        }
      }
      return;
    }

    if (npc.state === 'soaking' || npc.state === 'needs_grooming' || npc.state === 'lounging') {
      // Guest occupancy gradually clouds pool water unless filtered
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
        // Lose patience if neglected too long
        npc.satisfaction = Math.max(10, npc.satisfaction - dt * 0.4);
      }

      npc.stateTimer -= dt;
      if (npc.stateTimer <= 0) {
        npc.targetPoolId = null;
        npc.targetAlcoveId = null;
        npc.targetActivity = null;
        if (!npc.isAmbient && Math.random() < 0.42 && npc.role !== 'senator') {
          npc.state = 'leaving';
          npc.path = this.buildPathTo(npc.position, NAV_NODES.gate.clone());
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
