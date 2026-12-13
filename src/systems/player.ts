import * as THREE from 'three';
import { AssetBank } from '../core/assets';
import { SoundEngine } from '../core/audio';
import { BeltItem, CarryItem, RoomId } from '../types';
import { findWalkableFloor, getPoolAt, getRoomAt } from '../world/blueprint';
import { BathhouseWorld } from '../world/bathhouse';

export interface ActiveTactileAction {
  kind:
    | 'scrub_blood'
    | 'skim_pool'
    | 'groom_guest'
    | 'pump_bellows'
    | 'repair_fixture'
    | 'loot_cubby'
    | 'poison_oil'
    | 'drown_victim'
    | 'bar_door'
    | 'rinse_linen';
  targetId: string;
  label: string;
  motionHint: string;
  progress: number;       // 0..1
  baseDuration: number;   // seconds
  sweetSpotScore: number; // accumulated KCD rhythm/sweep quality 0..1
  sweetActive: boolean;
  needsMotion: boolean;
  soundTimer: number;
  onComplete: (quality: number) => void;
}

export class PlayerController {
  public position = new THREE.Vector3(0.0, 0.0, 8.2);
  public yaw = 0; // 0 looks toward -Z (North across the Great Bath toward Gaius's North Alcove!)
  public pitch = -0.04;
  public crouching = false;
  public roomId: RoomId = 'atrium';
  public inWater = false;

  public beltItem: BeltItem = 'hands';
  public carryItem: CarryItem = null;
  public pointerLocked = false;
  public activeAction: ActiveTactileAction | null = null;

  public mouseMotionSpeed = 0;
  private recentMouseDelta = 0;
  private keys = new Set<string>();
  private stepTimer = 0;
  private bobPhase = 0;
  private swingAnim = 0;

  // First-person viewmodel rig
  private viewRoot = new THREE.Group();
  private toolMeshes = new Map<string, THREE.Object3D>();
  private currentViewKey = '';

  public camera: THREE.PerspectiveCamera;
  private sound: SoundEngine;

  constructor(camera: THREE.PerspectiveCamera, assets: AssetBank, sound: SoundEngine) {
    this.camera = camera;
    this.sound = sound;
    this.camera.add(this.viewRoot);
    this.buildViewmodels(assets);
    this.setupInputs();
  }

  private buildViewmodels(assets: AssetBank): void {
    const addVm = (
      key: string,
      modelName: Parameters<AssetBank['cloneModel']>[0],
      pos: [number, number, number],
      rot: [number, number, number],
      scale: number
    ) => {
      const m = assets.cloneModel(modelName);
      m.position.set(...pos);
      m.rotation.set(...rot);
      m.scale.setScalar(scale);
      m.visible = false;
      m.traverse((o) => {
        if (o instanceof THREE.Mesh) {
          o.castShadow = false;
          o.receiveShadow = false;
        }
      });
      this.viewRoot.add(m);
      this.toolMeshes.set(key, m);
    };

    addVm('pugio', 'tool_pugio', [0.28, -0.25, -0.46], [0.22, -0.25, 0.12], 1.0);
    addVm('strigil', 'tool_strigil', [0.27, -0.24, -0.44], [0.15, -0.35, 0.18], 1.05);
    addVm('mallet', 'tool_mallet', [0.30, -0.28, -0.48], [0.35, -0.2, 0.1], 1.0);
    addVm('hemlock', 'tool_hemlock', [0.24, -0.24, -0.42], [0.1, 0.0, -0.08], 1.15);
    addVm('skimmer', 'tool_skimmer', [0.32, -0.34, -0.58], [0.2, -0.1, 0.0], 0.85);
    addVm('firewood', 'firewood_bundle', [0.0, -0.36, -0.58], [0.15, 0.25, 0.0], 0.88);
    addVm('linen_clean', 'linen_towel', [0.04, -0.32, -0.52], [0.15, 0.1, 0.0], 0.95);

    // Bloody linen variant tinted deep crimson
    const bloody = assets.cloneModel('linen_towel');
    bloody.position.set(0.04, -0.32, -0.52);
    bloody.rotation.set(0.15, 0.1, 0.0);
    bloody.scale.setScalar(0.95);
    bloody.visible = false;
    bloody.traverse((o) => {
      if (o instanceof THREE.Mesh) {
        o.material = new THREE.MeshStandardMaterial({ color: 0x7e1c1e, roughness: 0.9 });
        o.castShadow = false;
      }
    });
    this.viewRoot.add(bloody);
    this.toolMeshes.set('linen_bloody', bloody);

    const damp = assets.cloneModel('linen_towel');
    damp.position.set(0.04, -0.32, -0.52);
    damp.rotation.set(0.15, 0.1, 0.0);
    damp.scale.setScalar(0.95);
    damp.visible = false;
    damp.traverse((o) => {
      if (o instanceof THREE.Mesh) {
        o.material = new THREE.MeshStandardMaterial({ color: 0x9b9585, roughness: 0.72 });
        o.castShadow = false;
      }
    });
    this.viewRoot.add(damp);
    this.toolMeshes.set('linen_damp', damp);
  }

  private setupInputs(): void {
    window.addEventListener('keydown', (e) => {
      this.keys.add(e.code);
      if (e.code === 'KeyC' || e.code === 'ControlLeft') {
        if (e.code === 'KeyC') this.crouching = !this.crouching;
        else this.crouching = true;
      }
    });
    window.addEventListener('keyup', (e) => {
      this.keys.delete(e.code);
      if (e.code === 'ControlLeft') this.crouching = false;
    });
    window.addEventListener('mousemove', (e) => {
      if (!this.pointerLocked) return;
      const sens = 0.0021;
      this.yaw -= e.movementX * sens;
      this.pitch = Math.max(-1.42, Math.min(1.42, this.pitch - e.movementY * sens));
      this.recentMouseDelta += Math.hypot(e.movementX, e.movementY);
    });
  }

  public clearKeys(): void {
    this.keys.clear();
  }

  public triggerSwing(): void {
    this.swingAnim = 1.0;
  }

  public isCarryingContrabandVisibly(): boolean {
    if (this.carryItem?.type === 'body') return true;
    if (this.carryItem?.type === 'linen' && this.carryItem.state === 'bloody') return true;
    if (!this.carryItem && (this.beltItem === 'pugio' || this.beltItem === 'hemlock')) return true;
    return false;
  }

  public getForwardVector(out = new THREE.Vector3()): THREE.Vector3 {
    this.camera.getWorldDirection(out);
    return out;
  }

  public getEyePosition(out = new THREE.Vector3()): THREE.Vector3 {
    const eyeH = this.crouching ? 1.08 : 1.66;
    return out.set(this.position.x, this.position.y + eyeH, this.position.z);
  }

  public update(dt: number, world: BathhouseWorld, lockedUI: boolean, subterfugeLevel: number): void {
    // Track smooth KCD mouse-sweep motion velocity (pixels/sec smoothed)
    const instantSpeed = dt > 0.001 ? this.recentMouseDelta / dt : 0;
    this.recentMouseDelta = 0;
    this.mouseMotionSpeed += (instantSpeed - this.mouseMotionSpeed) * Math.min(1, dt * 8.0);

    // 1. Update active tactile hold action (free look-around remains unlocked!)
    if (this.activeAction) {
      const act = this.activeAction;
      let speedMult = 1.0;
      if (act.needsMotion) {
        // KCD-style tactile motion: sweeping/stroking mouse smoothly in the ideal cadence accelerates progress & boosts quality!
        const inSweetSpot = this.mouseMotionSpeed >= 120 && this.mouseMotionSpeed <= 950;
        const movingSome = this.mouseMotionSpeed >= 45;
        act.sweetActive = inSweetSpot;
        if (inSweetSpot) {
          speedMult = 1.65;
          act.sweetSpotScore = Math.min(1, act.sweetSpotScore + dt * 0.65);
        } else if (movingSome) {
          speedMult = 1.15;
          act.sweetSpotScore = Math.min(1, act.sweetSpotScore + dt * 0.25);
        } else {
          speedMult = 0.62; // Holding still still works, just slower like early KCD skill!
        }
      } else {
        act.sweetActive = true;
        act.sweetSpotScore = Math.min(1, act.sweetSpotScore + dt * 0.5);
      }

      act.progress += (dt / Math.max(0.4, act.baseDuration)) * speedMult;
      act.soundTimer -= dt;
      if (act.soundTimer <= 0) {
        act.soundTimer = act.needsMotion && act.sweetActive ? 0.28 : 0.48;
        if (act.kind === 'scrub_blood' || act.kind === 'skim_pool' || act.kind === 'groom_guest' || act.kind === 'rinse_linen') {
          this.sound.playScrubStroke();
        } else if (act.kind === 'repair_fixture') {
          this.sound.playMalletHit();
        } else if (act.kind === 'drown_victim') {
          this.sound.playDrownBubble();
        } else if (act.kind === 'poison_oil') {
          this.sound.playPoisonPour();
        } else if (act.kind === 'pump_bellows') {
          this.sound.playNoiseBurst(320, 0.22, 0.2, 'lowpass');
        }
      }
      if (act.progress >= 1.0) {
        const cb = act.onComplete;
        const qual = act.sweetSpotScore;
        this.activeAction = null;
        cb(qual);
      }
    }

    // 2. Locomotion (disabled if UI modal is open)
    let moveSpeed = 0;
    if (!lockedUI) {
      let fwd = 0;
      let right = 0;
      if (this.keys.has('KeyW') || this.keys.has('ArrowUp')) fwd += 1;
      if (this.keys.has('KeyS') || this.keys.has('ArrowDown')) fwd -= 1;
      if (this.keys.has('KeyD') || this.keys.has('ArrowRight')) right += 1;
      if (this.keys.has('KeyA') || this.keys.has('ArrowLeft')) right -= 1;

      if (fwd !== 0 || right !== 0) {
        const len = Math.hypot(fwd, right);
        fwd /= len;
        right /= len;

        const sprinting = (this.keys.has('ShiftLeft') || this.keys.has('ShiftRight')) && !this.crouching && !this.carryItem;
        let baseSpeed = this.crouching ? 2.25 : sprinting ? 5.2 : 3.65;
        if (this.carryItem?.type === 'body') {
          // Higher Subterfuge skill makes dragging bodies noticeably smoother & faster!
          baseSpeed = 1.65 + (subterfugeLevel - 1) * 0.14;
        } else if (this.carryItem?.type === 'firewood') {
          baseSpeed = 2.85;
        }
        if (this.inWater) baseSpeed *= 0.72;
        if (this.activeAction) baseSpeed *= 0.25;

        const sinY = Math.sin(this.yaw);
        const cosY = Math.cos(this.yaw);
        const dx = (-sinY * fwd + cosY * right) * baseSpeed * dt;
        const dz = (-cosY * fwd - sinY * right) * baseSpeed * dt;

        this.tryMove(dx, dz, world);
        moveSpeed = baseSpeed;
      }
    }

    // 3. Footsteps & Camera Bob
    const pool = getPoolAt(this.position.x, this.position.y, this.position.z);
    this.inWater = pool !== null && this.position.y < pool.waterY - 0.1;

    if (moveSpeed > 0.2) {
      this.bobPhase += dt * (moveSpeed * 2.5);
      this.stepTimer -= dt * (moveSpeed / 3.4);
      if (this.stepTimer <= 0) {
        this.stepTimer = 0.48;
        const surface = this.inWater ? 'water' : this.roomId === 'praefurnium' || this.roomId === 'tunnel' ? 'brick' : 'marble';
        this.sound.playFootstep(surface, this.crouching);
      }
    } else {
      this.bobPhase *= 0.92;
    }

    // 4. Sync Camera Transform
    const eyeH = this.crouching ? 1.08 : 1.66;
    const bobY = moveSpeed > 0.2 ? Math.sin(this.bobPhase) * 0.036 : 0;
    this.camera.position.set(this.position.x, this.position.y + eyeH + bobY, this.position.z);
    this.camera.rotation.order = 'YXZ';
    this.camera.rotation.y = this.yaw;
    this.camera.rotation.x = this.pitch;
    this.camera.rotation.z = 0;

    // 5. Sync First-Person Held Viewmodel & Tactile Motion
    this.updateViewmodel(dt, moveSpeed);
  }

  private tryMove(dx: number, dz: number, world: BathhouseWorld): void {
    const attempt = (nx: number, nz: number): boolean => {
      if (world.isDoorBlocking(this.position.x, this.position.z, nx, nz, this.position.y)) return false;
      // Push out from static circular colliders (columns, furnace, cubbies)
      for (const c of world.colliders) {
        if (this.position.y < c.yMin || this.position.y > c.yMax) continue;
        const dist = Math.hypot(nx - c.x, nz - c.z);
        if (dist < c.r + 0.32) return false;
      }
      const res = findWalkableFloor(nx, nz, this.position.y);
      if (!res.valid) return false;
      this.position.x = nx;
      this.position.z = nz;
      this.position.y += (res.y - this.position.y) * 0.45;
      if (Math.abs(res.y - this.position.y) < 0.02) this.position.y = res.y;
      this.roomId = getRoomAt(this.position.x, this.position.y, this.position.z);
      return true;
    };

    if (!attempt(this.position.x + dx, this.position.z + dz)) {
      if (!attempt(this.position.x + dx, this.position.z)) {
        attempt(this.position.x, this.position.z + dz);
      }
    }
  }

  private updateViewmodel(dt: number, moveSpeed: number): void {
    let desired = '';
    if (this.carryItem) {
      if (this.carryItem.type === 'firewood') desired = 'firewood';
      else if (this.carryItem.type === 'skimmer') desired = 'skimmer';
      else if (this.carryItem.type === 'linen') desired = `linen_${this.carryItem.state}`;
      else desired = ''; // Dragging a body shows the actual dragged corpse behind/in front!
    } else if (this.beltItem !== 'hands') {
      desired = this.beltItem;
    }

    if (desired !== this.currentViewKey) {
      for (const [k, m] of this.toolMeshes) {
        m.visible = k === desired;
      }
      this.currentViewKey = desired;
    }

    this.swingAnim = Math.max(0, this.swingAnim - dt * 4.5);
    const swayX = Math.cos(this.bobPhase * 0.5) * 0.015 * Math.min(1, moveSpeed / 3);
    const swayY = Math.abs(Math.sin(this.bobPhase * 0.5)) * -0.018 * Math.min(1, moveSpeed / 3);
    let actX = 0;
    let actZ = 0;
    let actRotZ = 0;
    if (this.activeAction) {
      const t = performance.now() * 0.011;
      actX = Math.sin(t) * 0.07;
      actZ = Math.cos(t) * 0.04;
      actRotZ = Math.sin(t) * 0.22;
    } else if (this.swingAnim > 0) {
      const s = Math.sin(this.swingAnim * Math.PI);
      actZ = -s * 0.16;
      actRotZ = -s * 0.55;
    }
    this.viewRoot.position.set(swayX + actX, swayY, actZ);
    this.viewRoot.rotation.set(0, 0, actRotZ);
  }
}
