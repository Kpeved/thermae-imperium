import * as THREE from 'three';
import { AssetBank, CharModelName } from '../core/assets';
import { SoundEngine } from '../core/audio';
import { NpcRole, NpcState, RoomId, ServusOrder } from '../types';
import { findWalkableFloor, getRoomAt, isInsidePool2D, OIL_ALCOVES, POOLS, SUB_Y } from '../world/blueprint';
import { BathhouseWorld } from '../world/bathhouse';
import { PlayerController } from './player';

export interface WitnessEvent {
  npc: RomanNpc;
  reason: string;
  severity: 'minor' | 'major';
}

export interface RomanNpc {
  id: string;
  name: string;
  role: NpcRole;
  modelName: CharModelName;
  root: THREE.Object3D;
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

const MERCHANT_NAMES = [
  'Aulus Vettius (Silk Merchant)',
  'Cassius Longinus (Wine Trader)',
  'Numerius Popidius (Olive Magnate)',
  'Flavius Sabinus (Spice Importer)',
];

// Graph nodes for clean door- & pool-aware multi-wing navigation across Aquae Sulis (Bath Roman Baths)
export const NAV_NODES: Record<string, THREE.Vector3> = {
  // Temple of Sulis Minerva Precinct & East Entrance Archway
  gate: new THREE.Vector3(6.4, 0, -32.0),
  precinct_se: new THREE.Vector3(6.4, 0, -25.4),
  precinct_s: new THREE.Vector3(-6.8, 0, -25.2),
  // Sacred Spring Viewing Gallery & NW Connector into Great Bath
  spring_ne: new THREE.Vector3(-6.8, 0, -23.0),
  spring_se: new THREE.Vector3(-6.8, 0, -13.6),
  spring_sw: new THREE.Vector3(-12.0, 0, -13.6),
  spring_corr: new THREE.Vector3(-12.0, 0, -10.4),
  // Great Bath Basilica Hall Perimeter Schola
  great_nw: new THREE.Vector3(-12.0, 0, -7.0),
  great_n: new THREE.Vector3(0.0, 0, -7.0),
  great_ne: new THREE.Vector3(12.0, 0, -7.0),
  great_w: new THREE.Vector3(-12.0, 0, 0.0),
  great_e: new THREE.Vector3(12.0, 0, 0.0),
  great_sw: new THREE.Vector3(-12.0, 0, 7.0),
  great_s: new THREE.Vector3(0.0, 0, 7.0),
  // Circular Bath (Frigidarium) & West Caldarium Steam Door (at X = -24.4, Z = 0)
  arch_w: new THREE.Vector3(-14.0, 0, 0.0),
  frig_e: new THREE.Vector3(-15.0, 0, 0.0),
  frig_ne: new THREE.Vector3(-15.2, 0, -4.3),
  frig_nw: new THREE.Vector3(-23.2, 0, -4.3),
  cald_door_e: new THREE.Vector3(-23.6, 0, 0.0),
  cald_door_w: new THREE.Vector3(-25.2, 0, 0.0),
  cald_c: new THREE.Vector3(-27.8, 0, 0.0),
  // East Baths (Lucas Bath & Oil Alcoves)
  arch_e: new THREE.Vector3(14.0, 0, 0.0),
  tep_w: new THREE.Vector3(15.8, 0, 0.0),
  tep_n: new THREE.Vector3(20.4, 0, -5.0),
  tep_s: new THREE.Vector3(20.4, 0, 5.0),
  tep_e: new THREE.Vector3(24.8, 0, 0.0),
  // Subterranean Tunnel A (Great Bath SW Service Door -> West Hypocaust & Praefurnium)
  staff_a_top: new THREE.Vector3(-12.8, 0, 8.3),
  staff_a_turn: new THREE.Vector3(-12.8, 0, 10.7),
  staff_a_bot: new THREE.Vector3(-25.8, SUB_Y, 10.7),
  praef_s: new THREE.Vector3(-25.8, SUB_Y, 5.0),
  praef_c: new THREE.Vector3(-28.5, SUB_Y, 0.0),
};

export class NpcManager {
  public npcs: RomanNpc[] = [];
  private assets: AssetBank;
  private world: BathhouseWorld;
  private sound: SoundEngine;
  private scene: THREE.Scene;
  private idCounter = 1;
  private nameIdx = 0;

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

  public spawnNpc(
    role: NpcRole,
    x: number,
    y: number,
    z: number,
    opts?: { name?: string; servusOrder?: ServusOrder; servusIndex?: number; isContractTarget?: boolean }
  ): RomanNpc {
    const modelMap: Record<NpcRole, CharModelName> = {
      gaius: 'char_gaius',
      plebeian: 'char_plebeian',
      merchant: 'char_merchant',
      senator: 'char_senator',
      servus: 'char_servus',
      guard: 'char_guard',
    };
    const modelName = modelMap[role];
    const loaded = this.assets.cloneCharacter(modelName);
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
              : role === 'merchant'
                ? MERCHANT_NAMES[this.nameIdx++ % MERCHANT_NAMES.length]
                : PLEBEIAN_NAMES[this.nameIdx++ % PLEBEIAN_NAMES.length];

    const npc: RomanNpc = {
      id: `npc_${this.idCounter++}`,
      name: opts?.name ?? defaultName,
      role,
      modelName,
      root,
      contactShadow,
      headBone,
      mixer,
      actions,
      currentClip: '',
      position: new THREE.Vector3(x, y, z),
      yaw: role === 'gaius' ? Math.PI : -Math.PI / 2,
      roomId: getRoomAt(x, y, z),
      state: role === 'gaius' ? 'idle' : role === 'servus' ? 'working' : role === 'guard' ? 'inspecting' : 'walking',
      stateTimer: 4 + Math.random() * 5,
      path: [],
      moveSpeed: role === 'guard' ? 2.55 : role === 'servus' ? 2.7 : 2.1,
      satisfaction: role === 'senator' ? 72 : role === 'merchant' ? 76 : 82,
      heatStress: 0,
      poisonTimer: 0,
      poisoned: false,
      entryFeePaid: false,
      groomed: false,
      wantsGrooming: role === 'merchant' || role === 'senator' || Math.random() < 0.45,
      assignedCubbyId: null,
      targetPoolId: null,
      targetAlcoveId: null,
      purseValue: role === 'senator' ? 140 : role === 'merchant' ? 55 : role === 'plebeian' ? 22 : 12,
      corpseLooted: false,
      deathCause: 'none',
      awareness: 0,
      witnessedCrime: null,
      discoveredEvidence: new Set<string>(),
      servusOrder: opts?.servusOrder,
      servusIndex: opts?.servusIndex,
      isContractTarget: opts?.isContractTarget,
    };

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
    // Pay entry fee on arrival at the Aquae Sulis Temple Precinct Archway!
    const fee = npc.role === 'senator' ? 40 : npc.role === 'merchant' ? 24 : 12;
    npc.entryFeePaid = true;
    this.onGuestPaid?.(fee, 0, npc.name);

    // Pick an available Apodyterium cubby inside the Great Bath North-Central Exedra
    const freeCubby = this.world.cubbies.find((c) => !c.state.ownerNpcId && !c.state.hasLoot);
    if (freeCubby) {
      freeCubby.state.ownerNpcId = npc.id;
      npc.assignedCubbyId = freeCubby.state.id;
      npc.state = 'changing';
      const cubbySpot = new THREE.Vector3(freeCubby.worldPos.x, 0, -9.25);
      npc.path = this.buildPathTo(npc.position, cubbySpot);
    } else {
      this.pickNextBathingActivity(npc);
    }
  }

  private pickNextBathingActivity(npc: RomanNpc): void {
    const roll = Math.random();
    const caldDoor = this.world.doors.get('door_caldarium');
    const canEnterCaldarium = !(caldDoor && caldDoor.barred);

    // 1. Campanian Oil & Strigil Grooming in East Baths (Lucas Bath Wing)
    if (npc.wantsGrooming && !npc.groomed && roll < 0.36) {
      const alc = OIL_ALCOVES[Math.floor(Math.random() * OIL_ALCOVES.length)];
      npc.targetAlcoveId = alc.id;
      npc.state = 'walking';
      npc.path = this.buildPathTo(npc.position, new THREE.Vector3(alc.benchX, 0, alc.benchZ));
      npc.stateTimer = 28;
      return;
    }

    // 2. West Caldarium Hot Plunge (Senator Crassus strongly favors hot steam baths!)
    if (canEnterCaldarium && (npc.role === 'senator' || roll < 0.62)) {
      const pool = Math.random() < 0.5 ? POOLS[3] : POOLS[4];
      npc.targetPoolId = pool.id;
      npc.state = 'walking';
      const target = new THREE.Vector3(
        (pool.minX + pool.maxX) * 0.5 + (Math.random() - 0.5) * 1.6,
        pool.floorY * 0.82,
        (pool.minZ + pool.maxZ) * 0.5 + (Math.random() - 0.5) * 1.4
      );
      npc.path = this.buildPathTo(npc.position, target);
      npc.stateTimer = 24 + Math.random() * 14;
      return;
    }

    // 3. Great Bath Emerald Pool, Circular Cold Plunge, or East Lucas Bath!
    const pickRoll = Math.random();
    const pool = pickRoll < 0.42 ? POOLS[0] : pickRoll < 0.72 ? POOLS[1] : POOLS[2];
    npc.targetPoolId = pool.id;
    npc.state = 'walking';
    let target: THREE.Vector3;
    if (pool.circle) {
      const ang = Math.random() * Math.PI * 2;
      const rad = 0.6 + Math.random() * (pool.circle.radius - 1.4);
      target = new THREE.Vector3(
        pool.circle.cx + Math.cos(ang) * rad,
        pool.floorY * 0.82,
        pool.circle.cz + Math.sin(ang) * rad
      );
    } else if (pool.id === 'impluvium') {
      // Sample cleanly inside the Great Bath emerald pool away from the NW fountain corner
      target = new THREE.Vector3(
        (Math.random() - 0.5) * 13.0,
        pool.floorY * 0.85,
        (Math.random() - 0.5) * 5.6
      );
    } else {
      target = new THREE.Vector3(
        (pool.minX + pool.maxX) * 0.5 + (Math.random() - 0.5) * 2.4,
        pool.floorY * 0.82,
        (pool.minZ + pool.maxZ) * 0.5 + (Math.random() - 0.5) * 3.0
      );
    }
    npc.path = this.buildPathTo(npc.position, target);
    npc.stateTimer = 22 + Math.random() * 14;
  }

  public sendServusToOrder(npc: RomanNpc, order: ServusOrder): void {
    npc.servusOrder = order;
    npc.state = 'working';
    const destMap: Record<ServusOrder, THREE.Vector3> = {
      atrium: new THREE.Vector3(9.5, 0, 6.8),
      tepidarium: new THREE.Vector3(16.2, 0, 2.2),
      frigidarium: new THREE.Vector3(-15.5, 0, -2.5),
      praefurnium: new THREE.Vector3(-29.5, SUB_Y, -1.5),
      wait: new THREE.Vector3(8.5, 0, 7.2),
    };
    npc.path = this.buildPathTo(npc.position, destMap[order]);
  }

  private assignGuardPatrol(npc: RomanNpc): void {
    npc.state = 'inspecting';
    npc.guardInspectPoints = [
      NAV_NODES.spring_se.clone(),
      NAV_NODES.great_n.clone(),
      NAV_NODES.great_s.clone(),
      NAV_NODES.tep_w.clone(),
      NAV_NODES.frig_e.clone(),
      NAV_NODES.cald_c.clone(),
      NAV_NODES.praef_c.clone(),
      NAV_NODES.gate.clone(),
    ];
    npc.path = this.buildPathTo(npc.position, npc.guardInspectPoints.shift()!);
  }

  public buildPathTo(from: THREE.Vector3, to: THREE.Vector3): THREE.Vector3[] {
    const pts: THREE.Vector3[] = [];
    const fromRoom = getRoomAt(from.x, from.y, from.z);
    const toRoom = getRoomAt(to.x, to.y, to.z);

    if (fromRoom === toRoom) {
      // Avoid cutting directly across the Circular Bath cold plunge or Lucas Bath pool
      if (fromRoom === 'frigidarium' && Math.abs(from.x - to.x) > 4.5 && to.y > -0.3) {
        pts.push(NAV_NODES.frig_ne.clone(), NAV_NODES.frig_nw.clone());
      } else if (fromRoom === 'tepidarium' && Math.abs(from.x - to.x) > 4.5 && to.y > -0.3) {
        pts.push(to.z < 0 ? NAV_NODES.tep_n.clone() : NAV_NODES.tep_s.clone());
      } else if (fromRoom === 'atrium' && to.y > -0.3 && Math.hypot(from.x - to.x, from.z - to.z) > 10) {
        pts.push(from.z < 0 ? NAV_NODES.great_n.clone() : NAV_NODES.great_s.clone());
      }
      pts.push(to.clone());
      return pts;
    }

    // 1. Route from starting room out to the Great Bath Basilica Hall ('atrium') central perimeter hub
    if (fromRoom === 'temple_precinct') {
      pts.push(
        NAV_NODES.precinct_se.clone(),
        NAV_NODES.precinct_s.clone(),
        NAV_NODES.spring_ne.clone(),
        NAV_NODES.spring_se.clone()
      );
      if (toRoom !== 'sacred_spring') {
        pts.push(NAV_NODES.spring_sw.clone(), NAV_NODES.spring_corr.clone(), NAV_NODES.great_nw.clone());
      }
    } else if (fromRoom === 'sacred_spring') {
      if (toRoom === 'temple_precinct') {
        pts.push(NAV_NODES.spring_ne.clone(), NAV_NODES.precinct_s.clone(), NAV_NODES.precinct_se.clone());
      } else {
        pts.push(NAV_NODES.spring_sw.clone(), NAV_NODES.spring_corr.clone(), NAV_NODES.great_nw.clone());
      }
    } else if (fromRoom === 'praefurnium' || fromRoom === 'tunnel') {
      pts.push(
        NAV_NODES.praef_c.clone(),
        NAV_NODES.praef_s.clone(),
        NAV_NODES.staff_a_bot.clone(),
        NAV_NODES.staff_a_turn.clone(),
        NAV_NODES.staff_a_top.clone(),
        NAV_NODES.great_sw.clone()
      );
    } else if (fromRoom === 'caldarium') {
      pts.push(NAV_NODES.cald_c.clone(), NAV_NODES.cald_door_w.clone(), NAV_NODES.cald_door_e.clone());
      if (toRoom !== 'frigidarium') {
        pts.push(NAV_NODES.frig_nw.clone(), NAV_NODES.frig_ne.clone(), NAV_NODES.frig_e.clone(), NAV_NODES.arch_w.clone(), NAV_NODES.great_w.clone());
      }
    } else if (fromRoom === 'frigidarium') {
      if (toRoom === 'caldarium') {
        pts.push(NAV_NODES.frig_ne.clone(), NAV_NODES.frig_nw.clone(), NAV_NODES.cald_door_e.clone(), NAV_NODES.cald_door_w.clone());
      } else {
        if (from.x < -19.0) pts.push(NAV_NODES.frig_ne.clone());
        pts.push(NAV_NODES.frig_e.clone(), NAV_NODES.arch_w.clone(), NAV_NODES.great_w.clone());
      }
    } else if (fromRoom === 'tepidarium') {
      if (from.x > 21.5) pts.push(from.z < 0 ? NAV_NODES.tep_n.clone() : NAV_NODES.tep_s.clone());
      pts.push(NAV_NODES.tep_w.clone(), NAV_NODES.arch_e.clone(), NAV_NODES.great_e.clone());
    }

    // Direct adjacent transitions already handled above!
    if (
      (fromRoom === 'temple_precinct' && toRoom === 'sacred_spring') ||
      (fromRoom === 'sacred_spring' && toRoom === 'temple_precinct') ||
      (fromRoom === 'caldarium' && toRoom === 'frigidarium') ||
      (fromRoom === 'frigidarium' && toRoom === 'caldarium')
    ) {
      pts.push(to.clone());
      return pts;
    }

    // 2. Route cleanly around the Great Bath schola to the destination wing!
    const lastPt = pts.length > 0 ? pts[pts.length - 1] : from;
    if (toRoom === 'temple_precinct') {
      if (lastPt.z > 0) pts.push(NAV_NODES.great_w.clone());
      pts.push(
        NAV_NODES.great_nw.clone(),
        NAV_NODES.spring_corr.clone(),
        NAV_NODES.spring_sw.clone(),
        NAV_NODES.spring_se.clone(),
        NAV_NODES.spring_ne.clone(),
        NAV_NODES.precinct_s.clone(),
        NAV_NODES.precinct_se.clone()
      );
    } else if (toRoom === 'sacred_spring') {
      if (lastPt.z > 0) pts.push(NAV_NODES.great_w.clone());
      pts.push(NAV_NODES.great_nw.clone(), NAV_NODES.spring_corr.clone(), NAV_NODES.spring_sw.clone());
    } else if (toRoom === 'frigidarium') {
      if (lastPt.x > 6) pts.push(NAV_NODES.great_n.clone(), NAV_NODES.great_nw.clone());
      pts.push(NAV_NODES.great_w.clone(), NAV_NODES.arch_w.clone(), NAV_NODES.frig_e.clone());
    } else if (toRoom === 'caldarium') {
      if (lastPt.x > 6) pts.push(NAV_NODES.great_n.clone(), NAV_NODES.great_nw.clone());
      pts.push(
        NAV_NODES.great_w.clone(),
        NAV_NODES.arch_w.clone(),
        NAV_NODES.frig_e.clone(),
        NAV_NODES.frig_ne.clone(),
        NAV_NODES.frig_nw.clone(),
        NAV_NODES.cald_door_e.clone(),
        NAV_NODES.cald_door_w.clone(),
        NAV_NODES.cald_c.clone()
      );
    } else if (toRoom === 'tepidarium') {
      if (lastPt.x < -6) pts.push(NAV_NODES.great_n.clone(), NAV_NODES.great_ne.clone());
      pts.push(NAV_NODES.great_e.clone(), NAV_NODES.arch_e.clone(), NAV_NODES.tep_w.clone());
      if (to.x > 22.0) {
        pts.push(to.z < 0 ? NAV_NODES.tep_n.clone() : NAV_NODES.tep_s.clone());
      }
    } else if (toRoom === 'praefurnium') {
      if (lastPt.x > 4) pts.push(NAV_NODES.great_s.clone());
      pts.push(
        NAV_NODES.great_sw.clone(),
        NAV_NODES.staff_a_top.clone(),
        NAV_NODES.staff_a_turn.clone(),
        NAV_NODES.staff_a_bot.clone(),
        NAV_NODES.praef_s.clone(),
        NAV_NODES.praef_c.clone()
      );
    } else if (toRoom === 'atrium') {
      if (to.z < -6.0 && lastPt.z > 0) pts.push(NAV_NODES.great_w.clone(), NAV_NODES.great_nw.clone(), NAV_NODES.great_n.clone());
      else if (to.z < -6.0) pts.push(NAV_NODES.great_n.clone());
    }

    pts.push(to.clone());
    return pts;
  }

  public killNpc(npc: RomanNpc, cause: RomanNpc['deathCause']): void {
    if (npc.state === 'dead' || npc.state === 'dragged' || npc.state === 'incinerated') return;
    npc.state = 'dead';
    npc.deathCause = cause;
    npc.path = [];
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
   * factoring in distance, vision cone, Caldarium thick steam occlusion, crouch, and Aquae Sulis stone walls!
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

    // Room wall occlusion: NPCs cannot see through solid Bath stone walls between separate chambers
    const targetRoom = getRoomAt(targetPos.x, targetPos.y, targetPos.z);
    if (observer.roomId !== targetRoom) {
      const pair = [observer.roomId, targetRoom];
      const hasAtrium = pair.includes('atrium');
      const openEastWest =
        hasAtrium && (pair.includes('frigidarium') || pair.includes('tepidarium')) &&
        Math.abs(observer.position.z) <= 2.4 && Math.abs(targetPos.z) <= 2.4;
      const openSpringPortal =
        hasAtrium && pair.includes('sacred_spring') &&
        observer.position.x >= -13.8 && observer.position.x <= -10.2 &&
        targetPos.x >= -13.8 && targetPos.x <= -10.2;
      const openPrecinctPortico =
        pair.includes('sacred_spring') && pair.includes('temple_precinct') &&
        observer.position.z <= -21.5 && targetPos.z <= -21.5;

      if (!openEastWest && !openSpringPortal && !openPrecinctPortico) {
        return 0;
      }
    }

    // Forward vision cone check (120 deg field of view, wider if very close < 2.2m)
    const dirX = Math.sin(observer.yaw);
    const dirZ = Math.cos(observer.yaw);
    const dot = dist > 0.01 ? (dx * dirX + dz * dirZ) / dist : 1;
    if (dist > 2.1 && dot < 0.32) return 0;

    // Caldarium dense steam dramatically slashes NPC visibility range!
    let maxRange = observer.role === 'guard' ? 13.5 : 11.0;
    if (observer.roomId === 'caldarium' || targetRoom === 'caldarium') {
      const steam = this.world.climates.caldarium.steamDensity;
      maxRange *= Math.max(0.28, 1.0 - steam * 0.68);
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
          this.playClip(npc, 'stagger');
          this.onToast?.(`${npc.name} clutches their throat, stumbling from tainted bath oil…`, 'warn');
        }
        if (npc.poisonTimer <= 0) {
          this.killNpc(npc, 'poison');
          continue;
        }
      }

      // 2. Caldarium Overheating Environmental Kill Simulation!
      if (npc.roomId === 'caldarium' && npc.role !== 'guard') {
        if (caldClimate.temperature >= 54) {
          const heatRate = (caldClimate.temperature - 52) * 0.95; // At 66°C -> ~13/sec (~7.5s collapse!)
          npc.heatStress = Math.min(100, npc.heatStress + heatRate * dt);
          if (npc.heatStress > 25 && npc.state !== 'overheating' && npc.state !== 'fleeing') {
            npc.state = 'overheating';
            // Try to escape out the West Caldarium steam door — unless you BARRED it!
            const caldDoor = this.world.doors.get('door_caldarium');
            if (caldDoor && caldDoor.barred) {
              npc.path = [NAV_NODES.cald_door_w.clone()];
              this.playClip(npc, 'sweat_cough');
            } else {
              npc.path = this.buildPathTo(npc.position, NAV_NODES.great_w.clone());
              this.playClip(npc, 'stagger');
            }
          }
          if (npc.heatStress > 65) {
            this.playClip(npc, 'stagger');
          }
          if (npc.heatStress >= 100) {
            this.killNpc(npc, 'overheat');
            this.onToast?.(`${npc.name} collapsed from fatal heatstroke in the West Caldarium!`, 'warn');
            continue;
          }
        } else {
          npc.heatStress = Math.max(0, npc.heatStress - dt * 10);
        }
      } else {
        npc.heatStress = Math.max(0, npc.heatStress - dt * 14);
      }

      // 3. Movement along waypoint path (respects barred West Caldarium door at X = -24.4, Z = 0!)
      if (npc.path.length > 0) {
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

          // Check barred West Caldarium door (X = -24.4, Z = 0.0) — traps guests inside during overheat!!
          const caldDoor = this.world.doors.get('door_caldarium');
          const hittingBarredDoor =
            caldDoor &&
            caldDoor.barred &&
            Math.abs(nz) < 1.25 &&
            ((npc.position.x < -24.4 && nx >= -24.85) || (npc.position.x > -24.4 && nx <= -23.95));

          if (hittingBarredDoor) {
            if (npc.role === 'guard') {
              // Guards spot a barred door as suspicious minor clue and force it open!
              this.world.setDoorBarred('door_caldarium', false);
              this.world.setDoorOpen('door_caldarium', true);
              this.sound.playBarLatch();
              this.flagGuardMinorEvidence(npc, 'a barred Caldarium door trapping guests');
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
      if (npc.headBone && (npc.state === 'idle' || npc.state === 'lounging' || npc.state === 'needs_grooming' || npc.role === 'gaius')) {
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
      // Escaped out Imperial Gate! Summons the Roman City Watch!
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

    // Arrived at a pool or oil grooming bench!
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
    }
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
        if (Math.random() < 0.45 && npc.role !== 'senator') {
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

    // D. Guard checks crimson pools or lethally overheated Caldarium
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
        this.flagGuardMinorEvidence(npc, 'lethally overheated Caldarium vents');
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
