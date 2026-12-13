import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { SMAAPass } from 'three/examples/jsm/postprocessing/SMAAPass.js';
import './styles.css';
import { AssetBank } from './core/assets';
import { SoundEngine } from './core/audio';
import {
  clearSavedGame,
  createDefaultSave,
  exportSaveJson,
  loadGameFromStorage,
  parseImportedSave,
  saveGameToStorage,
} from './core/save';
import { BeltItem, GraphicsQuality, ServusOrder } from './types';
import { BathhouseWorld, WorldInteractable } from './world/bathhouse';
import {
  GAIUS_DAIS,
  getRoomAt,
  POOLS,
  SUB_Y,
  UPPER_Y,
  Y_FURNACE_E,
  Y_FURNACE_W,
  Y_HYP_FLOOR,
  Y_LATRINE,
  Y_PLAZA_EAST,
  Y_TEMPLE_COURT,
} from './world/blueprint';
import { buildMediterraneanIBL } from './world/environment';
import { RomanFilmicShader } from './world/shaders';
import { NAV_NODES, NpcManager, RomanNpc } from './systems/npcs';
import { PlayerController } from './systems/player';
import { BathhouseSimulation } from './systems/simulation';
import { GameHud } from './ui/hud';

interface LookTarget {
  type: 'world' | 'npc';
  worldItem?: WorldInteractable;
  npc?: RomanNpc;
  title: string;
  lines: string[];
  dist: number;
}

class ThermaeGame {
  private renderer!: THREE.WebGLRenderer;
  private scene!: THREE.Scene;
  private camera!: THREE.PerspectiveCamera;
  private assets = new AssetBank();
  private sound = new SoundEngine();
  private world!: BathhouseWorld;
  private player!: PlayerController;
  private npcs!: NpcManager;
  private sim = new BathhouseSimulation();
  private hud!: GameHud;

  private started = false;
  private paused = false;
  private gameOver = false;
  private clock = new THREE.Clock();
  private elapsed = 0;
  private guestSpawnTimer = 5;
  private maxGuestsToday = 5;
  private spawnedGuestsToday = 0;

  private currentLook: LookTarget | null = null;
  private holdInteractDown = false;
  private duskSummaryShown = false;

  // Interactive 360° Aerial Orbit & Top-Down Knowles Plate I Blueprint Overview Camera state
  private aerialMode = false;
  private aerialTarget = new THREE.Vector3(-5, 0, -14);
  private aerialAzimuth = 0.0;
  private aerialElevation = 1.25;
  private aerialRadius = 112;
  private aerialDragging = false;
  private aerialDragLastX = 0;
  private aerialDragLastY = 0;
  private aerialKeys = new Set<string>();

  // Reusable vectors
  private tmpForward = new THREE.Vector3();
  private tmpEye = new THREE.Vector3();
  private tmpDir = new THREE.Vector3();

  private isSoftwareWebGL = false;
  private composer!: EffectComposer;
  private bloomPass!: UnrealBloomPass;
  private filmicPass!: ShaderPass;
  private smaaPass!: SMAAPass;

  // Exact 1:1 Aquae Sulis v3 Teleport & Tour Spots [x, y, z, yaw, pitch]
  private readonly tourSpots: Record<string, [number, number, number, number, number]> = {
    atrium: [0.0, UPPER_Y, 8.2, 0.0, -0.04],
    great_bath: [0.0, UPPER_Y, 8.2, 0.0, -0.04],
    gaius: [0.2, UPPER_Y, -8.4, 0.0, 0.02],
    temple_precinct: [-16.5, Y_TEMPLE_COURT, -38.0, Math.PI / 2, 0.08],
    north_plaza: [19.5, Y_PLAZA_EAST, -32.0, Math.PI / 2, 0.04],
    sacred_spring: [-22.1, UPPER_Y, -7.8, 0.0, -0.02], // Viewing Passage W3 gazing North through 3 viewing windows!
    spring_priest_door: [-23.1, Y_TEMPLE_COURT, -23.7, Math.PI, -0.22], // Priest offering ledge at North Door P1!
    vestibule_forecourt: [-23.3, UPPER_Y, 17.5, 0.0, -0.04],
    south_gym: [-6.0, UPPER_Y, 16.0, -1.45, -0.02],
    latrines: [-16.8, Y_LATRINE, 18.6, Math.PI, -0.18],
    frigidarium: [-18.2, UPPER_Y, 2.6, 1.15, -0.14],
    caldarium: [-30.5, Y_HYP_FLOOR, 3.2, 1.35, -0.08],
    west_suite: [-30.5, Y_HYP_FLOOR, 3.2, 1.35, -0.08],
    laconicum: [-34.2, Y_HYP_FLOOR, 10.6, Math.PI * 0.92, -0.06],
    tepidarium: [18.2, UPPER_Y, 0.0, -Math.PI / 2, -0.12],
    east_womens: [32.4, Y_HYP_FLOOR, 4.8, 0.0, -0.08],
    praefurnium: [-49.2, Y_FURNACE_W, 11.2, -Math.PI / 2, -0.04],
    sw_furnace: [-49.2, Y_FURNACE_W, 11.2, -Math.PI / 2, -0.04],
    ne_furnace: [34.3, Y_FURNACE_E, -14.2, Math.PI, -0.04],
    north_drain: [8.0, SUB_Y, -17.0, Math.PI / 2, -0.02],
    bridge_river: [108.0, 7.5, 16.0, -0.35, -0.18],
    aerial: [-5.0, 28.0, -14.0, 0.0, -1.25],
  };

  public async boot(): Promise<void> {
    const canvas = document.getElementById('game-canvas') as HTMLCanvasElement;

    // Pre-detect software WebGL (SwiftShader / llvmpipe / Mesa soft) before context creation
    try {
      const probe = document.createElement('canvas');
      const pgl = probe.getContext('webgl2') || probe.getContext('webgl');
      if (pgl) {
        const dbg = pgl.getExtension('WEBGL_debug_renderer_info');
        const rStr = dbg ? String(pgl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) || '') : '';
        this.isSoftwareWebGL = /swiftshader|llvmpipe|software|softpipe|angle.*swift/i.test(rStr);
      }
    } catch {
      this.isSoftwareWebGL = false;
    }

    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      powerPreference: 'high-performance',
    });

    const initPr = this.isSoftwareWebGL ? 0.75 : Math.min(window.devicePixelRatio, 1.5);
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.renderer.setPixelRatio(initPr);
    this.renderer.shadowMap.enabled = !this.isSoftwareWebGL;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.08;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x7fb4dc);
    this.scene.fog = new THREE.FogExp2(0xdce2da, 0.0040);

    // Modern HDR Image-Based Lighting calibrated low enough that shadowed arches stay deeply dramatic while wet marble/bronze gleam!
    this.scene.environment = buildMediterraneanIBL(this.renderer);
    this.scene.environmentIntensity = 0.34;

    // Far plane 720m ensures the entire 250m-radius Somerset valley & 380m volumetric-cloud sky dome NEVER clip!
    this.camera = new THREE.PerspectiveCamera(68, window.innerWidth / window.innerHeight, 0.08, 720);
    this.scene.add(this.camera);

    // AAA Post-Processing Pipeline: WebGL2 4x MSAA HDR RenderTarget + Half-Res HDR Bloom + ACES Output + Filmic Grade + SMAA!
    const maxSamples = this.renderer.capabilities.isWebGL2
      ? Math.min(4, this.renderer.capabilities.maxSamples || 0)
      : 0;
    const rtW = Math.max(1, Math.round(window.innerWidth * initPr));
    const rtH = Math.max(1, Math.round(window.innerHeight * initPr));
    const composerRT = new THREE.WebGLRenderTarget(rtW, rtH, {
      type: THREE.HalfFloatType,
      samples: this.isSoftwareWebGL ? 0 : maxSamples,
    });
    this.composer = new EffectComposer(this.renderer, composerRT);
    this.composer.setPixelRatio(initPr);
    this.composer.setSize(window.innerWidth, window.innerHeight);

    const renderPass = new RenderPass(this.scene, this.camera);
    const origRender = renderPass.render.bind(renderPass);
    renderPass.render = (r, wb, rb, dt, maskActive) => {
      origRender(r, wb, rb, dt, maskActive);
      this.sceneDrawCalls = r.info.render.calls;
      this.sceneTriangles = r.info.render.triangles;
    };
    this.composer.addPass(renderPass);

    this.bloomPass = new UnrealBloomPass(
      new THREE.Vector2(Math.max(1, Math.floor(window.innerWidth / 2)), Math.max(1, Math.floor(window.innerHeight / 2))),
      0.28, // crisp selective HDR flame/water-glint bloom
      0.45, // soft warm halo radius
      1.12  // HDR-only threshold so sunlit marble stays razor-sharp!
    );
    this.composer.addPass(this.bloomPass);
    this.composer.addPass(new OutputPass());
    this.filmicPass = new ShaderPass(RomanFilmicShader);
    this.composer.addPass(this.filmicPass);
    this.smaaPass = new SMAAPass(rtW, rtH);
    this.composer.addPass(this.smaaPass);
    // Keep bloom pass at fast half-resolution after EffectComposer.addPass sizes passes
    this.bloomPass.setSize(
      Math.max(1, Math.floor(window.innerWidth / 2)),
      Math.max(1, Math.floor(window.innerHeight / 2))
    );

    const fillEl = document.getElementById('loading-bar-fill')!;
    const statusEl = document.getElementById('loading-status')!;

    await this.assets.loadAll(this.renderer, (pct, label) => {
      fillEl.style.width = `${pct}%`;
      statusEl.textContent = label;
    });

    this.world = new BathhouseWorld(this.assets);
    this.scene.add(this.world.group);
    if (this.isSoftwareWebGL) {
      this.sim.graphicsQuality = 'medium';
      this.world.sunLight.castShadow = false;
      this.world.furnaceLight.castShadow = false;
      const sel = document.getElementById('select-quality') as HTMLSelectElement | null;
      if (sel) sel.value = 'medium';
    }

    this.player = new PlayerController(this.camera, this.assets, this.sound);
    this.npcs = new NpcManager(this.scene, this.assets, this.world, this.sound);

    this.hud = new GameHud({
      onPurchaseUpgrade: (key) => {
        if (this.sim.purchaseUpgrade(key)) {
          this.sound.playCoin();
          this.hud.toast(`Commissioned upgrade! Reputation increased.`, 'skill');
          if (key === 'servusCount') {
            this.syncServusHelpers();
          }
          saveGameToStorage(this.sim.toSaveSnapshot());
        }
      },
      onSaveNow: () => {
        saveGameToStorage(this.sim.toSaveSnapshot());
        this.hud.toast('Imperial Ledger saved to local archive.', 'skill');
      },
      onExportSave: () => {
        exportSaveJson(this.sim.toSaveSnapshot());
        this.hud.toast('Exported save file as JSON.', 'normal');
      },
      onResetGame: () => {
        clearSavedGame();
        this.sim.applySave(createDefaultSave());
        this.hud.closeLedger();
        this.beginDay(1);
        this.hud.toast('Campaign reset to Day I — Opening Day.', 'warn');
      },
      onQualityChange: (q) => this.applyGraphicsQuality(q),
      onToggleMute: () => {
        this.sound.setMuted(!this.sound.muted);
        return this.sound.muted;
      },
      onAdvancePhase: () => {
        if (this.sim.phase === 'dawn') {
          this.openBathhouseGates();
        } else if (this.sim.phase === 'dusk') {
          this.showDuskSummary();
        }
      },
      onCloseLedger: () => {
        this.paused = false;
        if (!this.aerialMode) this.requestPointerLock();
      },
    });

    this.wireCallbacks();
    this.wireInputs();
    this.wireTourBar();
    this.setupTitleScreen();

    // Render live Aquae Sulis Great Bath behind the Title Card!
    this.camera.position.set(-10.8, 3.1, 0.0);
    this.camera.lookAt(8.0, 1.3, 0.0);
    this.npcs.spawnNpc('gaius', 0.2, GAIUS_DAIS.topY, -11.8, { yaw: 0 });

    // Expose safe read/camera helper for live visual verification & benchmarking
    (window as unknown as Record<string, unknown>).__THERMAE__ = {
      TELEPORT_POINTS: this.tourSpots,
      startNewGame: () => this.startSession(createDefaultSave(), false),
      teleport: (x: number, y: number, z: number, yaw = 0, pitch = -0.06) => {
        if (this.aerialMode) this.setAerialMode(false, undefined, false);
        this.player.position.set(x, y, z);
        this.player.yaw = yaw;
        this.player.pitch = pitch;
        this.player.roomId = getRoomAt(x, y, z);
        this.snapFogNextFrame = true;
        this.scheduleImmediateFrame();
      },
      tour: (key: string) => {
        if (key === 'aerial') {
          if (this.hud.ledgerOpen) this.hud.closeLedger();
          this.paused = false;
          this.setAerialMode(true, { azimuth: 0.0, elevation: 1.25, radius: 112, target: [-5, 0, -14] });
          return true;
        }
        if (key === 'topdown' || key === 'blueprint') {
          if (this.hud.ledgerOpen) this.hud.closeLedger();
          this.paused = false;
          this.setAerialMode(true, { azimuth: 0.0, elevation: 1.55, radius: 118, target: [-5, 0, -14] });
          return true;
        }
        const pt = this.tourSpots[key];
        if (!pt) return false;
        if (this.hud.ledgerOpen) this.hud.closeLedger();
        if (this.aerialMode) this.setAerialMode(false, undefined, false);
        this.paused = false;
        this.player.position.set(pt[0], pt[1], pt[2]);
        this.player.yaw = pt[3];
        this.player.pitch = pt[4];
        this.player.roomId = key === 'bridge_river' ? 'north_plaza' : getRoomAt(pt[0], pt[1], pt[2]);
        this.snapFogNextFrame = true;
        this.scheduleImmediateFrame();
        return true;
      },
      setAerial: (
        enabled: boolean,
        azimuth?: number,
        elevation?: number,
        radius?: number,
        target?: [number, number, number]
      ) => {
        if (this.hud.ledgerOpen) this.hud.closeLedger();
        this.paused = false;
        this.setAerialMode(enabled, { azimuth, elevation, radius, target }, false);
        return {
          aerialMode: this.aerialMode,
          azimuth: this.aerialAzimuth,
          elevation: this.aerialElevation,
          radius: this.aerialRadius,
          target: [this.aerialTarget.x, this.aerialTarget.y, this.aerialTarget.z],
        };
      },
      openGates: () => this.openBathhouseGates(),
      setQuality: (q: GraphicsQuality, forceShadows = false) => this.applyGraphicsQuality(q, forceShadows),
      setManualHold: (hold: boolean) => {
        this.manualRenderHold = hold;
        if (!hold) this.scheduleImmediateFrame();
      },
      renderOneFrame: () => {
        if (this.softTimer !== null) {
          window.clearTimeout(this.softTimer);
          this.softTimer = null;
        }
        this.loop();
      },
      getState: () => ({
        day: this.sim.day,
        phase: this.sim.phase,
        room: this.player.roomId,
        aerialMode: this.aerialMode,
        denarii: this.sim.denarii,
        reputation: this.sim.reputation,
        caldariumTemp: Math.round(this.world.climates.caldarium.temperature),
        npcCount: this.npcs.npcs.length,
        softwareWebGL: this.isSoftwareWebGL,
        quality: this.sim.graphicsQuality,
        pixelRatio: this.renderer.getPixelRatio(),
        shadowEnabled: this.renderer.shadowMap.enabled && this.world.sunLight.castShadow,
        drawCalls: this.sceneDrawCalls || this.renderer.info.render.calls,
        triangles: this.sceneTriangles || this.renderer.info.render.triangles,
        renderMs: Math.round(this.lastRenderMs * 10) / 10,
      }),
    };

    window.addEventListener('resize', () => {
      const w = window.innerWidth;
      const h = window.innerHeight;
      const pr = this.renderer.getPixelRatio();
      this.camera.aspect = w / h;
      this.camera.updateProjectionMatrix();
      this.renderer.setSize(w, h);
      this.composer.setSize(w, h);
      this.smaaPass.setSize(Math.max(1, Math.round(w * pr)), Math.max(1, Math.round(h * pr)));
      this.bloomPass.setSize(Math.max(1, Math.floor(w / 2)), Math.max(1, Math.floor(h / 2)));
    });

    this.clock.start();
    this.loop();
  }

  private wireTourBar(): void {
    const bar = document.getElementById('tour-bar');
    if (!bar) return;
    if (window.location.search.includes('tour=1')) {
      bar.classList.remove('hidden');
    }
    bar.querySelectorAll<HTMLButtonElement>('[data-tour]').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const key = btn.dataset.tour!;
        if (key === 'pugio') {
          if (this.aerialMode) this.setAerialMode(false, undefined, false);
          this.player.carryItem = null;
          this.player.beltItem = this.player.beltItem === 'pugio' ? 'hands' : 'pugio';
          this.scheduleImmediateFrame();
          return;
        }
        if (key === 'ledger') {
          if (this.hud.ledgerOpen) {
            this.hud.closeLedger();
          } else {
            this.paused = true;
            this.hud.openLedger(this.sim, 'upgrades');
          }
          this.scheduleImmediateFrame();
          return;
        }
        if (key === 'aerial') {
          if (this.hud.ledgerOpen) this.hud.closeLedger();
          this.paused = false;
          this.setAerialMode(true, { azimuth: 0.0, elevation: 1.25, radius: 112, target: [-5, 0, -14] });
          return;
        }
        const pt = this.tourSpots[key];
        if (!pt) return;
        if (this.hud.ledgerOpen) this.hud.closeLedger();
        if (this.aerialMode) this.setAerialMode(false, undefined, false);
        this.paused = false;
        this.player.position.set(pt[0], pt[1], pt[2]);
        this.player.yaw = pt[3];
        this.player.pitch = pt[4];
        this.player.roomId = key === 'bridge_river' ? 'north_plaza' : getRoomAt(pt[0], pt[1], pt[2]);
        this.snapFogNextFrame = true;
        this.scheduleImmediateFrame();
      });
    });
  }

  private setupTitleScreen(): void {
    document.getElementById('loading-block')!.classList.add('hidden');
    document.getElementById('title-actions')!.classList.remove('hidden');

    const autoLock = !window.location.search.includes('tour=1');
    const saved = loadGameFromStorage();
    const btnContinue = document.getElementById('btn-continue')!;
    if (saved) {
      btnContinue.classList.remove('hidden');
      btnContinue.textContent = `Continue Shift (Day ${saved.day} · ${saved.denarii} Denarii)`;
      btnContinue.addEventListener('click', () => {
        const q = (document.getElementById('select-quality') as HTMLSelectElement).value as GraphicsQuality;
        saved.graphicsQuality = q;
        this.startSession(saved, autoLock);
      });
    }

    document.getElementById('btn-new-game')!.addEventListener('click', () => {
      const def = createDefaultSave();
      def.graphicsQuality = (document.getElementById('select-quality') as HTMLSelectElement).value as GraphicsQuality;
      this.startSession(def, autoLock);
    });

    const importInput = document.getElementById('input-import-save') as HTMLInputElement;
    document.getElementById('btn-import-save')!.addEventListener('click', () => importInput.click());
    importInput.addEventListener('change', async () => {
      const file = importInput.files?.[0];
      if (!file) return;
      const snap = parseImportedSave(await file.text());
      if (snap) {
        this.startSession(snap);
      } else {
        this.hud.toast('Invalid save JSON file.', 'danger');
      }
    });
  }

  private startSession(snapshot: ReturnType<typeof createDefaultSave>, lockPointer = true): void {
    this.sound.unlock();
    this.sim.applySave(snapshot);
    this.applyGraphicsQuality(snapshot.graphicsQuality);
    document.getElementById('title-overlay')!.classList.add('hidden');
    this.hud.showHud();
    this.started = true;
    this.paused = false;
    this.gameOver = false;
    this.beginDay(snapshot.day);
    if (lockPointer) this.requestPointerLock();
  }

  private beginDay(dayNumber: number): void {
    if (this.aerialMode) this.setAerialMode(false, undefined, false);
    this.duskSummaryShown = false;
    this.gameOver = false;
    this.paused = false;
    this.hud.closeDialogue();

    this.npcs.clearAllExceptPermanent();
    this.sim.startDawn(dayNumber, this.world);
    this.syncServusHelpers();

    // Spawn player on Great Bath South Ambulatory (0.0, 0.0, 8.2) looking North across the Great Bath toward Gaius's North Alcove!
    this.player.position.set(0.0, UPPER_Y, 8.2);
    this.player.yaw = 0.0;
    this.player.pitch = -0.04;
    this.player.roomId = 'atrium';
    this.player.carryItem = null;
    this.player.beltItem = 'hands';
    this.player.activeAction = null;
    if (this.world.skimmerWorldMesh) this.world.skimmerWorldMesh.visible = true;

    // Populate Aquae Sulis v3 immediately with authentic Roman activity at verified 1:1 coordinates & floor elevations!
    // 1–2. Two male Roman athletes exercising in the South Outdoor Roman Gym (X=-10..+28, Z=15..20, Y=0.00m)
    this.npcs.spawnNpc('plebeian', 17.5, UPPER_Y, 15.8, { gender: 'male', activityFocus: 'gym', isAmbient: true });
    this.npcs.spawnNpc('plebeian', -5.0, UPPER_Y, 15.8, { gender: 'male', activityFocus: 'gym', isAmbient: true });
    // 3. Female Roman worshipper at the Temple of Sulis Minerva Great Sacrificial Altar (Y=+1.15m)
    this.npcs.spawnNpc('plebeian', -19.5, Y_TEMPLE_COURT, -37.2, {
      gender: 'female',
      activityFocus: 'worship',
      isAmbient: true,
      yaw: -Math.PI / 2,
    });
    // 4. Dedicated Temple Priest (Sacerdos Sulis) tending Pronaos/Altar & Sacred Spring North Door P1 (Y=+1.15m)
    this.npcs.spawnNpc('merchant', -23.1, Y_TEMPLE_COURT, -25.8, {
      name: 'Sacerdos Sulis',
      gender: 'male',
      activityFocus: 'priest',
      isAmbient: true,
      yaw: 0,
    });
    // 5. Roman merchant strolling the NE Tholos Civic Plaza (Y=+1.15m)
    this.npcs.spawnNpc('merchant', 3.5, Y_TEMPLE_COURT, -32.0, { gender: 'male', activityFocus: 'plaza', isAmbient: true });
    // 6. Female bather enjoying the Women's East Suite Room E (raised hypocaust Y=+0.65m)
    this.npcs.spawnNpc('plebeian', 32.4, Y_HYP_FLOOR, 3.2, { gender: 'female', activityFocus: 'bath', isAmbient: true });
    // 7. Male bather enjoying Men's West Suite Room L (raised hypocaust Y=+0.65m)
    this.npcs.spawnNpc('plebeian', -32.8, Y_HYP_FLOOR, 3.2, { gender: 'male', activityFocus: 'bath', isAmbient: true });

    this.spawnedGuestsToday = 0;
    this.maxGuestsToday = Math.min(10, 5 + dayNumber);
    this.guestSpawnTimer = 2.5;

    saveGameToStorage(this.sim.toSaveSnapshot());

    if (dayNumber === 1) {
      this.hud.toast('Day I Dawn: Meet Gaius in the Great Bath North Alcove to prepare Aquae Sulis.', 'normal');
    } else if (dayNumber === 2) {
      this.hud.toast('Day II Dawn: Senator Crassus inspects Aquae Sulis today! Check the SW Furnace Yard (S2) table for a wax-sealed offer…', 'warn');
    } else {
      this.hud.toast(`Day ${dayNumber} Dawn: A new wax-sealed contract awaits in the SW Furnace Yard (S2).`, 'normal');
    }
  }

  private syncServusHelpers(): void {
    const existing = this.npcs.npcs.filter((n) => n.role === 'servus');
    for (let i = existing.length; i < this.sim.upgrades.servusCount; i++) {
      const order = this.sim.servusOrders[i] ?? 'atrium';
      this.npcs.spawnNpc('servus', 10.0 + i * 1.4, UPPER_Y, 8.2, { servusOrder: order, servusIndex: i });
    }
  }

  private openBathhouseGates(): void {
    if (this.sim.phase !== 'dawn') return;
    this.sim.advanceToOpenHours();
    this.world.setDoorOpen('door_entrance', true);
    this.sound.playDoor(true);
    this.hud.toast('The Sanctuary & Bath House Gates swing open! Pilgrims & bathers enter Aquae Sulis.', 'skill');
  }

  private wireCallbacks(): void {
    this.sim.onSkillLevelUp = (skill, lvl) => {
      const label = skill === 'craft' ? 'Thermae Craft' : skill === 'hospitality' ? 'Hospitality & Rhetoric' : 'Subterfuge';
      this.sound.playSkillUp();
      this.hud.toast(`${label} reached Level ${lvl}! Tasks are now smoother and faster.`, 'skill');
    };

    this.sim.onPhaseChanged = (phase) => {
      if (phase === 'dusk') {
        this.hud.toast('Dusk descends — braziers flare. Send off stragglers and clean any evidence!', 'warn');
        // Remaining bathers depart cleanly via their nearest real public street exit (E0, E2, or T1)!
        for (const n of this.npcs.npcs) {
          if ((n.role === 'plebeian' || n.role === 'merchant' || n.role === 'senator') && n.state !== 'dead' && n.state !== 'dragged' && n.state !== 'incinerated' && n.state !== 'gone') {
            if (n.role === 'senator' && this.sim.crassusOutcome === 'pending') {
              this.evaluateCrassusHonestDeparture(n);
            }
            n.state = 'leaving';
            n.path = this.npcs.buildPathTo(
              n.position,
              this.npcs.getNearestPublicExit(n.position),
              this.npcs.getAccessLevel(n)
            );
          }
        }
      }
    };

    this.sim.onToast = (m, t) => this.hud.toast(m, t);
    this.npcs.onToast = (m, t) => this.hud.toast(m, t);

    this.npcs.onGuestPaid = (fee, tip, name) => {
      const total = fee + tip;
      this.sim.denarii += total;
      this.sim.tally.entryFees += fee;
      this.sim.tally.tips += tip;
      if (fee > 0) {
        this.sim.tally.guestsServed++;
        this.sim.totalGuestsServed++;
      }
      if (tip > 0) {
        this.sound.playCoin();
        this.hud.toast(`${name} left a generous +${tip} Denarii tip!`, 'skill');
      }
    };

    this.npcs.onNpcDied = (npc) => {
      this.sim.totalKills++;
      this.sim.tally.killsToday++;
      const saw = npc.deathCause === 'blade' ? this.npcs.alertNearbyWitnesses(npc.position, `a brutal stabbing`, 9, this.sim.subterfugeLevel, npc.id) : false;
      if (!saw) {
        this.sim.totalCleanKills++;
        this.sim.grantSkillXp('subterfuge', 28);
      }

      if (npc.role === 'senator') {
        this.sim.crassusOutcome = 'assassinated';
        this.hud.toast('Senator Crassus is dead! Drag his body to the SW Furnace (S2) and wipe all traces!', 'warn');
      }

      const c = this.sim.activeContract;
      if (c && !c.completed && (npc.name === c.targetName || (c.targetRole === 'senator' && npc.role === 'senator'))) {
        const methodMatch =
          c.preferredMethod === 'any' ||
          c.preferredMethod === npc.deathCause ||
          (c.targetRole === 'senator' && (npc.deathCause === 'overheat' || npc.deathCause === 'poison'));
        c.bonusEarned = methodMatch;
        this.hud.toast(`Contract target eliminated! Burn ${npc.name}'s body in the furnace to claim payout.`, 'skill');
      }

      if (this.sim.tally.killsToday >= 2 && !this.sim.watchActive) {
        this.sim.watchSuspicion += 55;
        if (this.sim.watchSuspicion >= 100) {
          this.summonCityWatch('rumors of mysterious collapses inside the baths');
        }
      }
    };

    this.npcs.onWitnessEscaped = (_npc, reason) => {
      this.sim.reputation = Math.max(0, this.sim.reputation - 14);
      this.summonCityWatch(`a panicked witness reported ${reason}`);
    };

    this.npcs.onGuardCaughtRedHanded = (reason) => {
      this.triggerArrest(reason);
    };

    this.npcs.onGuardFoundMinor = (guard, clue) => {
      this.hud.toast(`Watch Optio spotted ${clue}! Speak to him immediately [E] to bluff or bribe!`, 'danger');
      guard.stateTimer = 8;
    };
  }

  private evaluateCrassusHonestDeparture(crassus: RomanNpc): void {
    if (crassus.satisfaction >= 78) {
      this.sim.crassusOutcome = 'honored';
      this.sim.denarii += 220;
      this.sim.reputation = Math.min(100, this.sim.reputation + 24);
      this.sim.grantSkillXp('hospitality', 55);
      this.sound.playSkillUp();
      this.hud.toast('Senator Crassus praises your Imperial Baths! +220 Denarii & +24 Reputation!', 'skill');
    } else {
      this.sim.crassusOutcome = 'disgraced';
      this.sim.reputation = Math.max(5, this.sim.reputation - 16);
      this.hud.toast('Senator Crassus departs displeased with the bathhouse standards. (-16 Reputation)', 'danger');
    }
  }

  private summonCityWatch(reason: string): void {
    if (this.sim.watchActive) {
      this.sim.watchTimer = Math.min(75, this.sim.watchTimer + 20);
      return;
    }
    this.sim.watchActive = true;
    this.sim.watchTimer = 55;
    this.sim.tally.watchVisits++;
    this.sound.playWatchHorn();
    this.hud.toast(`ROMAN CITY WATCH ENTERING: ${reason}! Hide bodies, scrub blood & vent the Caldarium!`, 'danger');
    // Watch enters from South Street through main public Bath House entrance E0 -> E1!
    this.npcs.spawnNpc('guard', -23.8, UPPER_Y, 25.6, { name: 'Watch Optio Marcus' });
    this.npcs.spawnNpc('guard', -22.8, UPPER_Y, 25.6, { name: 'Watch Legionary Titus' });
  }

  private triggerArrest(reason: string): void {
    if (this.gameOver) return;
    if (this.aerialMode) this.setAerialMode(false, undefined, false);
    this.gameOver = true;
    this.paused = true;
    this.holdInteractDown = false;
    this.player.activeAction = null;
    document.exitPointerLock?.();
    this.hud.closeDialogue();
    this.sound.playWatchHorn();

    this.hud.showSummaryModal({
      crest: 'COHORTES URBANAE · ARRESTED',
      heading: 'Seized by the Roman City Watch',
      rows: [
        ['Charge', `Caught with ${reason}`],
        ['Day', `Day ${this.sim.day}`],
        ['Treasury Seized', `${Math.round(this.sim.denarii)} Denarii`],
        ['House Reputation', `${Math.round(this.sim.reputation)} / 100`],
      ],
      buttons: [
        {
          label: 'Reload Dawn of Current Day',
          primary: true,
          onClick: () => {
            const snap = loadGameFromStorage() ?? this.sim.toSaveSnapshot();
            this.sim.applySave(snap);
            this.beginDay(snap.day);
            this.requestPointerLock();
          },
        },
      ],
    });
  }

  private showDuskSummary(): void {
    if (this.duskSummaryShown || this.gameOver) return;
    if (this.aerialMode) this.setAerialMode(false, undefined, false);
    this.duskSummaryShown = true;
    this.paused = true;
    this.player.activeAction = null;
    document.exitPointerLock?.();
    this.hud.closeDialogue();

    // Check unhidden corpses left overnight -> reputation penalty
    const unhiddenCorpses = this.npcs.npcs.filter((n) => n.state === 'dead' || n.state === 'dragged').length;
    if (unhiddenCorpses > 0) {
      this.sim.reputation = Math.max(0, this.sim.reputation - unhiddenCorpses * 15);
    }

    const nextDay = this.sim.day + 1;
    const snap = this.sim.toSaveSnapshot();
    snap.day = nextDay;
    saveGameToStorage(snap);

    const t = this.sim.tally;
    this.hud.showSummaryModal({
      crest: `DUSK LEDGER · DAY ${this.sim.day} COMPLETE`,
      heading: 'Evening Tally of Thermae Imperium',
      rows: [
        ['Entry Fees & Tips', `+${t.entryFees + t.tips} Denarii (${t.guestsServed} bathers)`],
        ['Stolen Purses & Contracts', `+${t.lootDenarii + t.contractPayout} Denarii`],
        ['Watch Bribes Paid', `-${t.bribesPaid} Denarii`],
        ['Treasury Balance', `${Math.round(this.sim.denarii)} Denarii`],
        ['House Reputation', `${Math.round(this.sim.reputation)} / 100`],
        ['Eliminations / Burned', `${t.killsToday} killed · ${t.bodiesBurned} incinerated`],
        ['Unhidden Corpses Left', unhiddenCorpses > 0 ? `${unhiddenCorpses} (-${unhiddenCorpses * 15} Rep!)` : 'None (Spotless)'],
        ['Skills (Craft/Hosp/Subt)', `Lv ${this.sim.craftLevel} / Lv ${this.sim.hospitalityLevel} / Lv ${this.sim.subterfugeLevel}`],
      ],
      buttons: [
        {
          label: `Begin Day ${nextDay} (Dawn Prep)`,
          primary: true,
          onClick: () => {
            this.beginDay(nextDay);
            this.requestPointerLock();
          },
        },
        {
          label: 'Open Upgrade Ledger First',
          onClick: () => {
            this.beginDay(nextDay);
            this.paused = true;
            this.hud.openLedger(this.sim, 'upgrades');
          },
        },
      ],
    });
  }

  private setAerialMode(
    enabled: boolean,
    opts?: {
      azimuth?: number;
      elevation?: number;
      radius?: number;
      target?: [number, number, number];
    },
    relockPointer = true
  ): void {
    this.aerialMode = enabled;
    this.aerialDragging = false;
    this.aerialKeys.clear();

    const btnAerial = document.getElementById('btn-aerial-toggle');
    const aerialBanner = document.getElementById('aerial-banner');
    const reticleWrap = document.getElementById('reticle-wrap');
    const bottomLeft = document.getElementById('hud-bottom-left');
    const belt = document.getElementById('hud-belt');

    if (enabled) {
      if (typeof opts?.azimuth === 'number') this.aerialAzimuth = opts.azimuth;
      if (typeof opts?.elevation === 'number') {
        this.aerialElevation = Math.max(0.12, Math.min(1.55, opts.elevation));
      }
      if (typeof opts?.radius === 'number') {
        this.aerialRadius = Math.max(22, Math.min(240, opts.radius));
      }
      if (opts?.target && opts.target.length === 3) {
        this.aerialTarget.set(opts.target[0], opts.target[1], opts.target[2]);
      }

      this.holdInteractDown = false;
      this.cancelActiveAction();
      this.player.clearKeys();
      document.exitPointerLock?.();
      this.hud.setPointerBanner(false);

      // Hide first-person held tools & combat/work reticle during sweeping aerial diorama view
      for (const child of this.camera.children) child.visible = false;
      reticleWrap?.classList.add('hidden');
      bottomLeft?.classList.add('hidden');
      belt?.classList.add('hidden');
      aerialBanner?.classList.remove('hidden');
      if (btnAerial) btnAerial.textContent = 'First-Person [O]';

      this.syncAerialCameraTransform();
      this.world.setActiveLevel(
        'north_plaza',
        this.camera.position.y,
        this.camera.position.x,
        this.camera.position.z
      );
      this.world.updateSunShadowFocus(this.camera.position, true);
      const fog = this.scene.fog as THREE.FogExp2;
      fog.color.copy(this.fogColorAerial);
      fog.density = 0.00175;
      this.snapFogNextFrame = true;
      this.scheduleImmediateFrame();
    } else {
      for (const child of this.camera.children) child.visible = true;
      reticleWrap?.classList.remove('hidden');
      bottomLeft?.classList.remove('hidden');
      belt?.classList.remove('hidden');
      aerialBanner?.classList.add('hidden');
      if (btnAerial) btnAerial.textContent = 'Overview [O]';

      // Restore camera immediately to player's exact bathhouse position & view direction
      const eyeH = this.player.crouching ? 1.08 : 1.66;
      this.camera.position.set(this.player.position.x, this.player.position.y + eyeH, this.player.position.z);
      this.camera.rotation.order = 'YXZ';
      this.camera.rotation.y = this.player.yaw;
      this.camera.rotation.x = this.player.pitch;
      this.camera.rotation.z = 0;

      if (relockPointer && this.started && !this.paused && !this.gameOver && !window.location.search.includes('tour=1')) {
        this.requestPointerLock();
      } else {
        this.hud.setPointerBanner(
          this.started && !this.paused && !this.gameOver && !this.player.pointerLocked && !this.hud.activeDialogue
        );
      }
      this.snapFogNextFrame = true;
      this.scheduleImmediateFrame();
    }
  }

  private syncAerialCameraTransform(): void {
    const cosElev = Math.cos(this.aerialElevation);
    const sinElev = Math.sin(this.aerialElevation);
    const camX = this.aerialTarget.x + this.aerialRadius * cosElev * Math.sin(this.aerialAzimuth);
    const camY = Math.max(7.5, this.aerialTarget.y + this.aerialRadius * sinElev);
    const camZ = this.aerialTarget.z + this.aerialRadius * cosElev * Math.cos(this.aerialAzimuth);
    this.camera.position.set(camX, camY, camZ);
    this.camera.lookAt(this.aerialTarget);
  }

  private updateAerialCamera(dt: number): void {
    // Smooth ground-plane WASD panning across the walled Aquae Sulis town, River Avon & Somerset valley
    let fwd = 0;
    let right = 0;
    if (this.aerialKeys.has('KeyW') || this.aerialKeys.has('ArrowUp')) fwd += 1;
    if (this.aerialKeys.has('KeyS') || this.aerialKeys.has('ArrowDown')) fwd -= 1;
    if (this.aerialKeys.has('KeyD') || this.aerialKeys.has('ArrowRight')) right += 1;
    if (this.aerialKeys.has('KeyA') || this.aerialKeys.has('ArrowLeft')) right -= 1;

    if (fwd !== 0 || right !== 0) {
      const len = Math.hypot(fwd, right);
      fwd /= len;
      right /= len;
      const panSpeed = (22 + this.aerialRadius * 0.42) * dt;
      // Ground forward looks from camera toward target: (-sin(az), -cos(az)); ground right: (cos(az), -sin(az))
      const sinA = Math.sin(this.aerialAzimuth);
      const cosA = Math.cos(this.aerialAzimuth);
      this.aerialTarget.x += (-sinA * fwd + cosA * right) * panSpeed;
      this.aerialTarget.z += (-cosA * fwd - sinA * right) * panSpeed;
      this.aerialTarget.x = Math.max(-165, Math.min(165, this.aerialTarget.x));
      this.aerialTarget.z = Math.max(-165, Math.min(145, this.aerialTarget.z));
    }

    this.syncAerialCameraTransform();
  }

  private wireInputs(): void {
    const canvas = this.renderer.domElement;

    document.getElementById('btn-aerial-toggle')?.addEventListener('click', (e) => {
      e.stopPropagation();
      if (!this.started || this.paused || this.gameOver) return;
      this.setAerialMode(!this.aerialMode);
    });

    canvas.addEventListener('click', () => {
      if (!this.started || this.paused || this.gameOver || this.aerialMode) return;
      this.sound.unlock();
      if (!this.player.pointerLocked && !this.hud.activeDialogue) {
        this.requestPointerLock();
      }
    });

    document.addEventListener('pointerlockchange', () => {
      this.player.pointerLocked = document.pointerLockElement === canvas;
      this.hud.setPointerBanner(
        this.started &&
          !this.paused &&
          !this.gameOver &&
          !this.aerialMode &&
          !this.player.pointerLocked &&
          !this.hud.activeDialogue
      );
    });

    canvas.addEventListener('mousedown', (e) => {
      if (!this.started || this.paused || this.gameOver) return;
      if (this.aerialMode && (e.button === 0 || e.button === 2)) {
        this.aerialDragging = true;
        this.aerialDragLastX = e.clientX;
        this.aerialDragLastY = e.clientY;
        return;
      }
    });

    window.addEventListener('mousemove', (e) => {
      if (!this.aerialMode || !this.aerialDragging) return;
      const dx = e.clientX - this.aerialDragLastX;
      const dy = e.clientY - this.aerialDragLastY;
      this.aerialDragLastX = e.clientX;
      this.aerialDragLastY = e.clientY;
      this.aerialAzimuth -= dx * 0.0065;
      this.aerialElevation = Math.max(0.14, Math.min(1.55, this.aerialElevation + dy * 0.0055));
      this.syncAerialCameraTransform();
      this.scheduleImmediateFrame();
    });

    canvas.addEventListener(
      'wheel',
      (e) => {
        if (!this.started || this.paused || this.gameOver || !this.aerialMode) return;
        e.preventDefault();
        this.aerialRadius = Math.max(32, Math.min(220, this.aerialRadius + e.deltaY * 0.055));
        this.syncAerialCameraTransform();
        this.scheduleImmediateFrame();
      },
      { passive: false }
    );

    window.addEventListener('mousedown', (e) => {
      if (!this.started || this.paused || this.gameOver || this.aerialMode || e.button !== 0) return;
      if (!this.player.pointerLocked) return;
      this.holdInteractDown = true;
      this.onInteractPressed();
    });
    window.addEventListener('mouseup', (e) => {
      this.aerialDragging = false;
      if (e.button === 0) {
        this.holdInteractDown = false;
        this.cancelActiveAction();
      }
    });

    window.addEventListener('keydown', (e) => {
      if (!this.started || this.gameOver) return;

      if (this.aerialMode) {
        this.aerialKeys.add(e.code);
      }

      // Live-world dialogue selection via keys 1–4 without pausing!
      if (this.hud.activeDialogue) {
        if (e.code === 'Digit1') { this.hud.selectDialogueIndex(0); return; }
        if (e.code === 'Digit2') { this.hud.selectDialogueIndex(1); return; }
        if (e.code === 'Digit3') { this.hud.selectDialogueIndex(2); return; }
        if (e.code === 'Digit4') { this.hud.selectDialogueIndex(3); return; }
        if (e.code === 'Escape') { this.hud.closeDialogue(); return; }
      }

      if (e.code === 'Tab') {
        e.preventDefault();
        if (this.hud.ledgerOpen) {
          this.hud.closeLedger();
        } else {
          this.paused = true;
          this.player.clearKeys();
          this.aerialKeys.clear();
          document.exitPointerLock?.();
          this.hud.openLedger(this.sim);
        }
        return;
      }

      if (e.code === 'Escape') {
        if (this.hud.ledgerOpen) {
          this.hud.closeLedger();
        } else if (this.aerialMode) {
          this.setAerialMode(false);
        } else if (!this.paused) {
          this.paused = true;
          this.player.clearKeys();
          this.hud.openLedger(this.sim, 'settings');
        }
        return;
      }

      if (this.paused) return;

      // Toggle Interactive 360° Aerial Orbit Overview [O]
      if (e.code === 'KeyO' && !e.repeat && !this.hud.activeDialogue) {
        this.setAerialMode(!this.aerialMode);
        return;
      }

      if (e.code === 'F9') {
        document.getElementById('tour-bar')?.classList.toggle('hidden');
        return;
      }

      if (this.aerialMode) return;

      // Belt selection 1-5 (concealed tunic pouch)
      const beltMap: Record<string, BeltItem> = {
        Digit1: 'hands',
        Digit2: 'pugio',
        Digit3: 'strigil',
        Digit4: 'mallet',
        Digit5: 'hemlock',
      };
      if (beltMap[e.code] && !this.hud.activeDialogue) {
        if (this.player.carryItem) {
          this.hud.toast('Drop what you are carrying [F] before drawing belt tools.', 'normal');
        } else {
          this.player.beltItem = beltMap[e.code];
        }
        return;
      }

      if (e.code === 'KeyE' && !e.repeat) {
        this.holdInteractDown = true;
        this.onInteractPressed();
      }

      if (e.code === 'KeyF' && !e.repeat) {
        this.onDropOrDragPressed();
      }
    });

    window.addEventListener('keyup', (e) => {
      this.aerialKeys.delete(e.code);
      if (e.code === 'KeyE') {
        this.holdInteractDown = false;
        this.cancelActiveAction();
      }
    });
  }

  private cancelActiveAction(): void {
    if (this.player.activeAction) {
      this.player.activeAction = null;
    }
  }

  private requestPointerLock(): void {
    try {
      this.renderer.domElement.requestPointerLock?.();
    } catch {
      // Headless browsers may decline pointer lock gracefully
    }
  }

  private applyGraphicsQuality(q: GraphicsQuality, forceShadows = false): void {
    this.sim.graphicsQuality = q;
    const allowShadows = (forceShadows || !this.isSoftwareWebGL) && q !== 'low';
    let pr = 1.0;
    let shadowSize = 2048;

    if (q === 'high') {
      pr = this.isSoftwareWebGL ? (forceShadows ? 1.0 : 0.75) : Math.min(window.devicePixelRatio, 1.5);
      shadowSize = 2048;
    } else if (q === 'medium') {
      pr = this.isSoftwareWebGL ? (forceShadows ? 1.0 : 0.75) : Math.min(window.devicePixelRatio, 1.25);
      shadowSize = 1024;
    } else {
      pr = this.isSoftwareWebGL ? 0.60 : 1.0;
      shadowSize = 512;
    }

    const w = window.innerWidth;
    const h = window.innerHeight;
    this.renderer.setPixelRatio(pr);
    this.composer.setPixelRatio(pr);
    this.composer.setSize(w, h);
    this.smaaPass.setSize(Math.max(1, Math.round(w * pr)), Math.max(1, Math.round(h * pr)));
    this.bloomPass.setSize(Math.max(1, Math.floor(w / 2)), Math.max(1, Math.floor(h / 2)));

    this.renderer.shadowMap.enabled = allowShadows;
    this.world.sunLight.castShadow = allowShadows;
    this.world.furnaceLight.castShadow = allowShadows;
    if (allowShadows && this.world.sunLight.shadow.mapSize.x !== shadowSize) {
      this.world.sunLight.shadow.mapSize.set(shadowSize, shadowSize);
      this.world.sunLight.shadow.map?.dispose();
      this.world.sunLight.shadow.map = null;
    }
  }

  /** Find what the player is currently aiming at within physical interaction reach */
  private computeLookTarget(): LookTarget | null {
    this.player.getEyePosition(this.tmpEye);
    this.player.getForwardVector(this.tmpForward);

    let bestScore = Infinity;
    let best: LookTarget | null = null;

    // 1. Check NPCs (Gaius, Guests, Corpses, Servus Helpers, Watch Guards)
    for (const npc of this.npcs.npcs) {
      if (npc.state === 'incinerated' || npc.state === 'gone' || npc.state === 'dragged') continue;
      const aimY = npc.state === 'dead' ? npc.position.y + 0.25 : npc.position.y + 1.25;
      this.tmpDir.set(npc.position.x - this.tmpEye.x, aimY - this.tmpEye.y, npc.position.z - this.tmpEye.z);
      const dist = this.tmpDir.length();
      if (dist > 2.8) continue;
      this.tmpDir.divideScalar(Math.max(0.001, dist));
      const dot = this.tmpDir.dot(this.tmpForward);
      if (dot < 0.78) continue;
      const score = dist * (1.25 - dot);
      if (score < bestScore) {
        bestScore = score;
        best = this.describeNpcTarget(npc, dist);
      }
    }

    // 2. Check world fixtures, doors, valves, cubbies, amphorae, furnace, pools, bloodstains
    for (const item of this.world.interactables) {
      this.tmpDir.subVectors(item.position, this.tmpEye);
      const dist = this.tmpDir.length();
      if (dist > item.radius) continue;
      this.tmpDir.divideScalar(Math.max(0.001, dist));
      const dot = this.tmpDir.dot(this.tmpForward);
      const minDot = item.kind === 'pool' || item.kind === 'blood' ? 0.58 : 0.76;
      if (dot < minDot) continue;

      // Filter pool prompt only when holding skimmer or looking at dirty pool
      if (item.kind === 'pool' && this.player.carryItem?.type !== 'skimmer') continue;

      const score = dist * (1.3 - dot);
      if (score < bestScore) {
        bestScore = score;
        best = this.describeWorldTarget(item, dist);
      }
    }

    return best;
  }

  private describeNpcTarget(npc: RomanNpc, dist: number): LookTarget {
    const lines: string[] = [];
    if (npc.state === 'dead') {
      lines.push(`[F] Drag ${npc.name}'s Body to Praefurnium`);
      if (!npc.corpseLooted) lines.push(`[E] Loot Purse & Signet (${npc.purseValue} Denarii)`);
      return { type: 'npc', npc, title: `${npc.name} (Deceased)`, lines, dist };
    }

    if (npc.role === 'gaius') {
      lines.push('[E] Speak with Gaius (Briefing / Upgrades)');
    } else if (npc.role === 'servus') {
      lines.push(`[E] Order Helper (Currently: ${(npc.servusOrder ?? 'atrium').toUpperCase()})`);
    } else if (npc.role === 'guard') {
      lines.push('[E] Speak with Watch Officer (Bluff / Bribe)');
    } else {
      if (npc.state === 'needs_grooming' && this.player.beltItem === 'strigil' && !this.player.carryItem) {
        lines.push('[Hold E/LMB] Oil & Strigil Grooming (Sweep smoothly!)');
      } else if (npc.state === 'needs_grooming') {
        lines.push('Equip Bronze Strigil [3] to groom for tips');
      }
      if (this.player.beltItem === 'pugio' && !this.player.carryItem) {
        lines.push('<span style="color:#ff7b72">[E/LMB] Silent Pugio Assassination</span>');
      }
      // Deep pool drowning option!
      if (npc.state === 'soaking' && !this.player.carryItem && this.player.beltItem === 'hands') {
        const pool = POOLS.find((p) => p.id === npc.targetPoolId);
        if (pool?.deepEnoughToDrown) {
          lines.push('<span style="color:#ff9b70">[Hold E/LMB] Silently Drown in Deep Pool</span>');
        }
      }
      lines.push(`Mood: ${Math.round(npc.satisfaction)}%${npc.heatStress > 25 ? ` · Heatstroke ${Math.round(npc.heatStress)}%` : ''}`);
    }

    return { type: 'npc', npc, title: npc.name, lines, dist };
  }

  private describeWorldTarget(item: WorldInteractable, dist: number): LookTarget {
    const lines: string[] = [];
    const carry = this.player.carryItem;
    const belt = this.player.beltItem;

    switch (item.kind) {
      case 'door': {
        const d = this.world.doors.get(item.refId);
        if (d?.spec.isEntranceGate) {
          lines.push(this.sim.phase === 'dawn' ? '[E] Open Imperial Gates (Start Open Hours)' : 'Imperial Entrance Gate');
        } else if (d?.barred) {
          lines.push('<span style="color:#ff9b70">BARRED FROM OUTSIDE</span>');
        } else {
          lines.push(`[E] ${d?.open ? 'Close' : 'Open'} Door`);
        }
        break;
      }
      case 'door_bar': {
        const d = this.world.doors.get(item.refId);
        lines.push(
          d?.barred
            ? '[Hold E] Remove Timber Locking Bar'
            : '<span style="color:#ff9b70">[Hold E] Bar Caldarium Door Shut (Trap Bathers)</span>'
        );
        break;
      }
      case 'valve': {
        const pr = this.world.pools.get(item.refId);
        if (pr?.state.valveBroken) {
          lines.push(belt === 'mallet' ? '[Hold E/LMB] Repair Valve with Mallet' : 'BROKEN · Equip Mallet [4] to repair');
        } else {
          lines.push(`[E] ${pr?.state.valveOpen ? 'Shut' : 'Open'} Aqueduct Valve (Clarity ${Math.round(pr?.state.clarity ?? 0)}%)`);
        }
        break;
      }
      case 'damper': {
        lines.push(
          this.world.damperClosed
            ? '[E] Open Steam Damper (Vent Lethal Heat)'
            : '<span style="color:#ff9b70">[E] Seal Steam Damper (Overheat Caldarium)</span>'
        );
        break;
      }
      case 'furnace': {
        if (carry?.type === 'body') {
          lines.push(`<span style="color:#ff7b72">[E] Shove ${carry.npcName}'s Body into Furnace (Destroy Evidence)</span>`);
        } else if (carry?.type === 'firewood') {
          lines.push('[E] Feed Oak Firewood into Furnace');
        } else if (carry?.type === 'linen' && carry.state === 'bloody') {
          lines.push('[E] Burn Blood-Soaked Linens');
        } else {
          lines.push(`Fuel: ${Math.round(this.sim.furnaceFuel)}% · Bring firewood or bodies here`);
        }
        break;
      }
      case 'bellows':
        lines.push('[Hold E/LMB] Pump Furnace Bellows (Sweep rhythmically!)');
        break;
      case 'woodpile':
        lines.push(carry ? 'Hands full [F to drop]' : '[E] Pick Up Oak Firewood Bundle');
        break;
      case 'linen_stand':
        if (carry?.type === 'linen' && carry.state === 'clean') {
          lines.push(`[E] Stock Clean Linens (${this.world.cleanLinenStock}/6)`);
        } else if (!carry) {
          lines.push(`[E] Take Folded Linen Towel (${this.world.cleanLinenStock}/6 stocked)`);
        } else {
          lines.push('Hands full [F to drop]');
        }
        break;
      case 'wash_basin':
        if (carry?.type === 'linen' && carry.state !== 'clean') {
          lines.push('[Hold E/LMB] Rinse Linens Clean (slightly clouds Impluvium)');
        } else {
          lines.push('Bring damp or bloodied linens here to rinse clean');
        }
        break;
      case 'skimmer_rack':
        lines.push(
          carry?.type === 'skimmer'
            ? '[E] Return Bronze Pool Skimmer'
            : !carry
              ? '[E] Pick Up Bronze Pool Skimmer'
              : 'Hands full [F to drop]'
        );
        break;
      case 'pool': {
        const pr = this.world.pools.get(item.refId);
        lines.push(`[Hold E/LMB] Skim ${pr?.rect.name} (Sweep mouse! Clarity ${Math.round(pr?.state.clarity ?? 0)}%)`);
        break;
      }
      case 'blood':
        lines.push(
          carry?.type === 'linen'
            ? '[Hold E/LMB] Scrub Bloodstain with Linen (Sweep mouse!)'
            : '[Hold E/LMB] Scrub Bloodstain (Faster with a Linen Towel!)'
        );
        break;
      case 'oil_amphora': {
        const alc = this.world.oilAlcoves.find((a) => a.state.id === item.refId);
        if (alc?.state.poisoned) {
          lines.push('<span style="color:#6ce0a8">TAINTED WITH HEMLOCK — Awaiting next bather</span>');
        } else if (belt === 'hemlock' && !carry && this.sim.hemlockDoses > 0) {
          lines.push('<span style="color:#ff9b70">[Hold E/LMB] Slip Hemlock into Bath Oil</span>');
        } else {
          lines.push('Campanian Bath Oil · Equip Hemlock [5] to tamper');
        }
        break;
      }
      case 'cubby': {
        const c = this.world.cubbies.find((x) => x.state.id === item.refId);
        if (c?.state.hasLoot && !c.state.looted) {
          lines.push(`<span style="color:#f2ca77">[Hold E/LMB] Steal Guest Purse (~${c.state.lootValue} Denarii)</span>`);
        } else {
          lines.push('Empty Apodyterium Changing Cubby');
        }
        break;
      }
      case 'contract_table': {
        const ct = this.sim.activeContract;
        if (!ct) lines.push('No sealed letters today — check back on Day II+');
        else if (ct.completed) lines.push(`Fulfilled: ${ct.title}`);
        else lines.push(`[E] Inspect Crimson Wax Contract (${ct.title})`);
        break;
      }
      case 'hemlock_stash':
        lines.push(this.sim.hemlockDoses < 3 ? '[E] Refill Hemlock Phial (Max 3)' : 'Hemlock Phial Full (3/3)');
        break;
    }

    return { type: 'world', worldItem: item, title: item.label, lines, dist };
  }

  private onDropOrDragPressed(): void {
    // 1. If carrying anything, drop or release body!
    if (this.player.carryItem) {
      if (this.player.carryItem.type === 'body') {
        const bodyNpc = this.npcs.npcs.find((n) => n.id === this.player.carryItem?.['npcId' as never]);
        if (bodyNpc) {
          bodyNpc.state = 'dead';
          this.hud.toast(`Released ${bodyNpc.name}'s body.`, 'normal');
        }
      } else if (this.player.carryItem.type === 'skimmer' && this.world.skimmerWorldMesh) {
        this.world.skimmerWorldMesh.visible = true;
      }
      this.player.carryItem = null;
      return;
    }

    // 2. If aiming at a corpse, grab and drag it!
    if (this.currentLook?.type === 'npc' && this.currentLook.npc?.state === 'dead') {
      const npc = this.currentLook.npc;
      npc.state = 'dragged';
      this.player.carryItem = { type: 'body', npcId: npc.id, npcName: npc.name };
      this.player.beltItem = 'hands';
      this.hud.toast(`Dragging ${npc.name} — haul down a hidden service door to the Praefurnium furnace!`, 'warn');
    }
  }

  private onInteractPressed(): void {
    if (!this.currentLook) {
      // Allow swinging pugio/tool playfully even in open air
      if (!this.player.carryItem && this.player.beltItem !== 'hands') {
        this.player.triggerSwing();
      }
      return;
    }

    if (this.currentLook.type === 'npc' && this.currentLook.npc) {
      this.handleNpcInteract(this.currentLook.npc);
      return;
    }

    if (this.currentLook.type === 'world' && this.currentLook.worldItem) {
      this.handleWorldInteract(this.currentLook.worldItem);
    }
  }

  private handleNpcInteract(npc: RomanNpc): void {
    // Corpse looting
    if (npc.state === 'dead') {
      if (!npc.corpseLooted) {
        npc.corpseLooted = true;
        this.sim.denarii += npc.purseValue;
        this.sim.tally.lootDenarii += npc.purseValue;
        this.sim.grantSkillXp('subterfuge', 12);
        this.sound.playCoin();
        this.hud.toast(`Looted ${npc.purseValue} Denarii and a signet ring from ${npc.name}.`, 'skill');
      } else {
        this.onDropOrDragPressed();
      }
      return;
    }

    // Live-world dialogue with Gaius, Servus Helpers, or City Watch Officers!
    if (npc.role === 'gaius') {
      this.openGaiusDialogue();
      return;
    }
    if (npc.role === 'servus') {
      this.openServusDialogue(npc);
      return;
    }
    if (npc.role === 'guard') {
      this.openGuardDialogue(npc);
      return;
    }

    // Secret Pugio Assassination!
    if (this.player.beltItem === 'pugio' && !this.player.carryItem) {
      this.player.triggerSwing();
      this.sound.playStab();
      this.npcs.killNpc(npc, 'blade');
      this.hud.toast(`Eliminated ${npc.name} with the Pugio. Clean the blood and burn the body!`, 'warn');
      return;
    }

    // Deep Pool Drowning (Hold action!)
    if (npc.state === 'soaking' && !this.player.carryItem && this.player.beltItem === 'hands') {
      const pool = POOLS.find((p) => p.id === npc.targetPoolId);
      if (pool?.deepEnoughToDrown) {
        const dur = Math.max(1.5, 3.2 - (this.sim.subterfugeLevel - 1) * 0.16);
        this.player.activeAction = {
          kind: 'drown_victim',
          targetId: npc.id,
          label: `Drowning ${npc.name}`,
          motionHint: 'HOLD STEADY & WATCH DOORWAYS',
          progress: 0,
          baseDuration: dur,
          sweetSpotScore: 0,
          sweetActive: true,
          needsMotion: false,
          soundTimer: 0.1,
          onComplete: () => {
            this.npcs.killNpc(npc, 'drown');
            this.hud.toast(`${npc.name} drowned silently in the ${pool.name}. Drag the body before bathers see!`, 'warn');
          },
        };
        return;
      }
    }

    // Honest Oil & Strigil Grooming (KCD tactile strokes!)
    if (npc.state === 'needs_grooming' && this.player.beltItem === 'strigil' && !this.player.carryItem) {
      const dur = Math.max(1.6, 3.4 - (this.sim.hospitalityLevel - 1) * 0.18);
      this.player.activeAction = {
        kind: 'groom_guest',
        targetId: npc.id,
        label: `Grooming ${npc.name}`,
        motionHint: 'SWEEP MOUSE SMOOTHLY FOR BIGGER TIPS',
        progress: 0,
        baseDuration: dur,
        sweetSpotScore: 0,
        sweetActive: false,
        needsMotion: true,
        soundTimer: 0.1,
        onComplete: (qual) => {
          npc.groomed = true;
          npc.state = 'lounging';
          npc.satisfaction = Math.min(100, npc.satisfaction + 18 + qual * 15);
          const alcBonus = this.sim.upgrades.oilAlcoves * 12;
          const tip = Math.round((12 + qual * 16 + alcBonus) * (npc.role === 'senator' ? 2.0 : npc.role === 'merchant' ? 1.4 : 1.0));
          this.sim.denarii += tip;
          this.sim.tally.tips += tip;
          this.sim.grantSkillXp('hospitality', Math.round(18 + qual * 18));
          this.sound.playCoin();

          // Check if the alcove's bath oil amphora was poisoned!
          const alc = this.world.oilAlcoves.find((a) => a.state.id === npc.targetAlcoveId);
          if (alc && alc.state.poisoned) {
            alc.state.poisoned = false;
            this.npcs.triggerPoisonOnNpc(npc);
            this.hud.toast(`Applied hemlock-tainted oil to ${npc.name} (+${tip} Denarii). Give them a few moments…`, 'warn');
          } else {
            this.hud.toast(`Exquisite strigil grooming for ${npc.name}! +${tip} Denarii tip.`, 'skill');
          }
        },
      };
    }
  }

  private handleWorldInteract(item: WorldInteractable): void {
    const carry = this.player.carryItem;
    const belt = this.player.beltItem;

    switch (item.kind) {
      case 'door': {
        const d = this.world.doors.get(item.refId);
        if (!d) return;
        if (d.spec.isEntranceGate) {
          if (this.sim.phase === 'dawn') this.openBathhouseGates();
          return;
        }
        if (d.barred) {
          this.sound.playBarLatch();
          this.hud.toast(`${d.spec.label} is barred from the outside!`, 'warn');
          return;
        }
        this.world.setDoorOpen(d.spec.id, !d.open);
        this.sound.playDoor(d.spec.barrable);
        break;
      }

      case 'door_bar': {
        const d = this.world.doors.get(item.refId);
        if (!d) return;
        const nextBarred = !d.barred;
        const dur = Math.max(0.7, (this.sim.upgrades.latchReinforce ? 1.0 : 1.9) - (this.sim.subterfugeLevel - 1) * 0.08);
        const wingLabel = d.spec.id === 'door_womens_caldarium' ? "Women's East Caldarium" : "Men's West Caldarium";
        this.player.activeAction = {
          kind: 'bar_door',
          targetId: d.spec.id,
          label: nextBarred ? `Barring ${wingLabel} Door` : 'Unbarring Door',
          motionHint: 'HOLD TO SLIDE TIMBER BAR',
          progress: 0,
          baseDuration: dur,
          sweetSpotScore: 0,
          sweetActive: true,
          needsMotion: false,
          soundTimer: 0.2,
          onComplete: () => {
            this.world.setDoorBarred(d.spec.id, nextBarred);
            this.sound.playBarLatch();
            if (nextBarred) {
              this.sim.grantSkillXp('subterfuge', 14);
              this.hud.toast(`${wingLabel} door BARRED shut! Remember to unbar it before guests or Watch notice.`, 'warn');
            } else {
              this.hud.toast(`Removed the ${wingLabel} timber bar.`, 'normal');
            }
          },
        };
        break;
      }

      case 'valve': {
        const pr = this.world.pools.get(item.refId);
        if (!pr) return;
        if (pr.state.valveBroken) {
          if (belt !== 'mallet') {
            this.hud.toast('Equip your Repair Mallet [4] to mend the sprung bronze valve!', 'warn');
            return;
          }
          const dur = Math.max(1.2, 2.8 - (this.sim.craftLevel - 1) * 0.16);
          this.player.activeAction = {
            kind: 'repair_fixture',
            targetId: pr.rect.id,
            label: 'Repairing Aqueduct Valve',
            motionHint: 'TAP/SWEEP MALLET STEADILY',
            progress: 0,
            baseDuration: dur,
            sweetSpotScore: 0,
            sweetActive: false,
            needsMotion: true,
            soundTimer: 0.1,
            onComplete: (qual) => {
              pr.state.valveBroken = false;
              pr.state.valveOpen = true;
              this.sim.grantSkillXp('craft', Math.round(22 + qual * 14));
              this.hud.toast(`Repaired the ${pr.rect.name} valve! Fresh spring water flows again.`, 'skill');
            },
          };
          return;
        }
        pr.state.valveOpen = !pr.state.valveOpen;
        this.sound.playDoor(false);
        if (pr.rect.id === 'impluvium' && pr.state.valveOpen) {
          this.sim.flushedImpluviumToday = true;
          this.sim.grantSkillXp('craft', 14);
          this.hud.toast('Opened the Atrium Aqueduct Inlet! Turquoise spring water is flushing the Impluvium.', 'skill');
        } else {
          this.hud.toast(`${pr.rect.name} valve ${pr.state.valveOpen ? 'OPENED' : 'CLOSED'}.`, 'normal');
        }
        break;
      }

      case 'damper': {
        this.world.damperClosed = !this.world.damperClosed;
        this.sound.playBarLatch();
        if (this.world.damperClosed) {
          this.hud.toast('Caldarium steam damper SEALED! Chamber heat will climb to lethal temperatures!', 'warn');
        } else {
          this.hud.toast('Caldarium steam damper OPENED. Venting excess heat safely.', 'normal');
        }
        break;
      }

      case 'woodpile': {
        if (carry) return;
        this.player.carryItem = { type: 'firewood' };
        this.player.beltItem = 'hands';
        this.sound.playNoiseBurst(520, 0.14, 0.14);
        this.hud.toast('Picked up Oak Firewood bundle. Haul it to the Hypocaust Furnace.', 'normal');
        break;
      }

      case 'furnace': {
        this.world.fireboxOpenAnim = 1.0;
        if (carry?.type === 'body') {
          const victim = this.npcs.npcs.find((n) => n.id === carry.npcId);
          if (victim) {
            this.npcs.incinerateNpc(victim);
            this.sim.tally.bodiesBurned++;
            this.sim.grantSkillXp('subterfuge', 32);
            this.player.carryItem = null;
            this.hud.toast(`${victim.name}'s remains reduced to silent ash in the Hypocaust Furnace!`, 'skill');

            // Complete active wax-sealed contract if this was the target!
            const c = this.sim.activeContract;
            if (c && !c.completed && (victim.name === c.targetName || (c.targetRole === 'senator' && victim.role === 'senator'))) {
              c.completed = true;
              const pay = c.rewardDenarii + (c.bonusEarned ? c.bonusDenarii : 0);
              this.sim.denarii += pay;
              this.sim.tally.contractPayout += pay;
              this.sound.playCoin();
              this.hud.toast(
                `WAX CONTRACT FULFILLED! Earned +${pay} Denarii${c.bonusEarned ? ' (includes clean method bonus!)' : ''}`,
                'skill'
              );
            }
          }
        } else if (carry?.type === 'firewood') {
          this.sim.stokeFurnace();
          this.player.carryItem = null;
          this.sound.playFurnaceWhoosh();
          this.hud.toast(`Stoked Hypocaust Furnace! Fuel now at ${Math.round(this.sim.furnaceFuel)}%.`, 'skill');
        } else if (carry?.type === 'linen' && carry.state === 'bloody') {
          this.player.carryItem = null;
          this.sound.playFurnaceWhoosh();
          this.hud.toast('Burned blood-soaked linens in the furnace. Evidence destroyed.', 'skill');
        } else {
          this.hud.toast('Bring Oak Firewood, bloodied linens, or a body to the firebox.', 'normal');
        }
        break;
      }

      case 'bellows': {
        const dur = Math.max(1.2, 2.4 - (this.sim.craftLevel - 1) * 0.1);
        this.player.activeAction = {
          kind: 'pump_bellows',
          targetId: 'bellows',
          label: 'Pumping Draft Bellows',
          motionHint: 'SWEEP MOUSE IN STEADY RHYTHM',
          progress: 0,
          baseDuration: dur,
          sweetSpotScore: 0,
          sweetActive: false,
          needsMotion: true,
          soundTimer: 0.1,
          onComplete: (qual) => {
            this.world.bellowsPumpAnim = 1.0;
            this.sim.pumpBellows(qual);
            this.sound.playFurnaceWhoosh();
            this.hud.toast('The hypocaust roars hotter — heat surges toward the Caldarium!', 'skill');
          },
        };
        break;
      }

      case 'linen_stand': {
        if (carry?.type === 'linen' && carry.state === 'clean') {
          this.world.cleanLinenStock = Math.min(6, this.world.cleanLinenStock + 1);
          this.world.syncLinenVisuals();
          this.player.carryItem = null;
          this.sim.stockedLinensToday = true;
          this.sim.grantSkillXp('craft', 10);
          this.hud.toast(`Stocked fresh linens (${this.world.cleanLinenStock}/6).`, 'skill');
        } else if (!carry) {
          this.player.carryItem = { type: 'linen', state: 'clean' };
          this.player.beltItem = 'hands';
          if (this.world.cleanLinenStock > 0) {
            this.world.cleanLinenStock--;
            this.world.syncLinenVisuals();
          }
          this.hud.toast('Carrying folded Roman linen towels (use to restock stands or scrub blood).', 'normal');
        }
        break;
      }

      case 'wash_basin': {
        if (carry?.type === 'linen' && carry.state !== 'clean') {
          const wasBloody = carry.state === 'bloody';
          const dur = Math.max(1.2, 2.4 - (this.sim.craftLevel - 1) * 0.12);
          this.player.activeAction = {
            kind: 'rinse_linen',
            targetId: 'wash_basin',
            label: 'Rinsing Linens',
            motionHint: 'SWEEP MOUSE TO WASH CLEAN',
            progress: 0,
            baseDuration: dur,
            sweetSpotScore: 0,
            sweetActive: false,
            needsMotion: true,
            soundTimer: 0.1,
            onComplete: () => {
              this.player.carryItem = { type: 'linen', state: 'clean' };
              const imp = this.world.pools.get('impluvium');
              if (imp) {
                imp.state.clarity = Math.max(15, imp.state.clarity - 6);
                if (wasBloody) imp.state.bloodLevel = Math.min(100, imp.state.bloodLevel + 18);
              }
              this.sim.grantSkillXp('craft', 12);
              this.hud.toast(
                wasBloody
                  ? 'Washed blood from linens — watch the Impluvium water tint!'
                  : 'Linens rinsed fresh and crisp!',
                wasBloody ? 'warn' : 'skill'
              );
            },
          };
        }
        break;
      }

      case 'skimmer_rack': {
        if (carry?.type === 'skimmer') {
          this.player.carryItem = null;
          if (this.world.skimmerWorldMesh) this.world.skimmerWorldMesh.visible = true;
        } else if (!carry) {
          this.player.carryItem = { type: 'skimmer' };
          this.player.beltItem = 'hands';
          if (this.world.skimmerWorldMesh) this.world.skimmerWorldMesh.visible = false;
          this.hud.toast('Picked up Bronze Pool Skimmer. Hold [E/LMB] & sweep over any pool.', 'normal');
        }
        break;
      }

      case 'pool': {
        if (carry?.type !== 'skimmer') return;
        const pr = this.world.pools.get(item.refId);
        if (!pr) return;
        const dur = Math.max(1.4, 2.8 - (this.sim.craftLevel - 1) * 0.14);
        this.player.activeAction = {
          kind: 'skim_pool',
          targetId: pr.rect.id,
          label: `Skimming ${pr.rect.name}`,
          motionHint: 'SWEEP SKIMMER SMOOTHLY ACROSS WATER',
          progress: 0,
          baseDuration: dur,
          sweetSpotScore: 0,
          sweetActive: false,
          needsMotion: true,
          soundTimer: 0.1,
          onComplete: (qual) => {
            pr.state.clarity = Math.min(100, pr.state.clarity + 26 + qual * 20);
            pr.state.bloodLevel = Math.max(0, pr.state.bloodLevel - 18);
            this.sim.grantSkillXp('craft', Math.round(14 + qual * 12));
            this.hud.toast(`Skimmed ${pr.rect.name} — clarity now ${Math.round(pr.state.clarity)}%!`, 'skill');
          },
        };
        break;
      }

      case 'blood': {
        const hasLinen = carry?.type === 'linen';
        const dur = Math.max(1.2, (hasLinen ? 2.4 : 4.2) - (this.sim.craftLevel - 1) * 0.14);
        this.player.activeAction = {
          kind: 'scrub_blood',
          targetId: item.refId,
          label: 'Scrubbing Marble Bloodstain',
          motionHint: 'SWEEP MOUSE BACK & FORTH TO SCRUB FASTER',
          progress: 0,
          baseDuration: dur,
          sweetSpotScore: 0,
          sweetActive: false,
          needsMotion: true,
          soundTimer: 0.1,
          onComplete: (qual) => {
            this.world.scrubBloodStain(item.refId, 1.0);
            if (carry?.type === 'linen') {
              this.player.carryItem = { type: 'linen', state: 'bloody' };
            }
            this.sim.grantSkillXp('subterfuge', Math.round(14 + qual * 10));
            this.hud.toast('Bloodstain scrubbed spotless from the marble!', 'skill');
          },
        };
        break;
      }

      case 'oil_amphora': {
        const alc = this.world.oilAlcoves.find((a) => a.state.id === item.refId);
        if (!alc || alc.state.poisoned) return;
        if (belt !== 'hemlock' || carry || this.sim.hemlockDoses <= 0) {
          this.hud.toast('Equip Hemlock Phial [5] (refill in Praefurnium) to taint bath oil.', 'normal');
          return;
        }
        const dur = Math.max(1.1, 2.3 - (this.sim.subterfugeLevel - 1) * 0.12);
        this.player.activeAction = {
          kind: 'poison_oil',
          targetId: alc.state.id,
          label: 'Pouring Hemlock into Bath Oil',
          motionHint: 'STEADY HANDS · WATCH FOR WITNESSES',
          progress: 0,
          baseDuration: dur,
          sweetSpotScore: 0,
          sweetActive: true,
          needsMotion: false,
          soundTimer: 0.15,
          onComplete: () => {
            alc.state.poisoned = true;
            alc.state.poisonedByPlayer = true;
            this.sim.hemlockDoses = Math.max(0, this.sim.hemlockDoses - 1);
            this.sim.grantSkillXp('subterfuge', 20);
            this.sound.playPoisonPour();
            this.hud.toast('Tainted the Tepidarium bath oil amphora with Hemlock!', 'warn');
          },
        };
        break;
      }

      case 'cubby': {
        const c = this.world.cubbies.find((x) => x.state.id === item.refId);
        if (!c || !c.state.hasLoot || c.state.looted) return;
        const dur = Math.max(1.1, 2.5 - (this.sim.subterfugeLevel - 1) * 0.14);
        this.player.activeAction = {
          kind: 'loot_cubby',
          targetId: c.state.id,
          label: 'Rummaging Guest Cubby',
          motionHint: 'HOLD STEADY · DON\'T LET BATHERS SEE',
          progress: 0,
          baseDuration: dur,
          sweetSpotScore: 0,
          sweetActive: true,
          needsMotion: false,
          soundTimer: 0.25,
          onComplete: () => {
            c.state.looted = true;
            c.state.hasLoot = false;
            if (c.purseNode) c.purseNode.visible = false;
            this.sim.denarii += c.state.lootValue;
            this.sim.tally.lootDenarii += c.state.lootValue;
            this.sim.grantSkillXp('subterfuge', 18);
            this.sound.playCoin();
            this.hud.toast(`Pilfered +${c.state.lootValue} Denarii from guest changing cubby!`, 'skill');
          },
        };
        break;
      }

      case 'contract_table': {
        const ct = this.sim.activeContract;
        if (!ct || ct.completed) {
          this.hud.toast('Only cold tallow and ash on the service table right now.', 'normal');
          return;
        }
        this.hud.openDialogue({
          speaker: 'Crimson Wax-Sealed Scroll',
          role: 'Anonymous Roman Commission',
          text: `"${ct.title}" — ${ct.description} Reward: ${ct.rewardDenarii} Denarii (+${ct.bonusDenarii} Denarii bonus for: ${ct.methodLabel}).`,
          choices: [
            {
              label: ct.accepted ? 'Seal kept — I know my target.' : 'Break the crimson seal and accept the contract',
              onSelect: () => {
                ct.accepted = true;
                this.hud.closeDialogue();
                this.hud.toast(`Accepted Wax Contract: ${ct.targetName}!`, 'warn');
              },
            },
            {
              label: 'Leave it untouched for now',
              onSelect: () => this.hud.closeDialogue(),
            },
          ],
        });
        break;
      }

      case 'hemlock_stash': {
        if (this.sim.hemlockDoses < 3) {
          this.sim.hemlockDoses = 3;
          this.sound.playPoisonPour();
          this.hud.toast('Refilled Hemlock Apothecary Phial (3/3 doses on belt [5]).', 'skill');
        }
        break;
      }
    }
  }

  private openGaiusDialogue(): void {
    this.sim.spokeToGaiusToday = true;
    const isDay2 = this.sim.day === 2 && this.sim.crassusOutcome === 'pending';
    const greeting =
      this.sim.day === 1
        ? "Salve, Bathkeeper! Welcome to Aquae Sulis — our 1:1 4th-century Baths of Bath. From the Great Bath you command the Men's West Suite (Circular Bath, Raised Hypocaust Room L, Oblong Bath, Laconicum M & West Caldarium O/P), the Women's East Suite (Lucas Bath & Rooms D -> E -> F), and the sunlit South Outdoor Roman Gym. Turn the Great Bath NW thermal sluice valve, stoke the exterior SW Furnace (S2), and keep linens ready before opening the Bath House gates!"
        : isDay2
          ? "Salve! Today is the Senatorial Inspection. Senator Marcus Crassus expects gleaming emerald water in the Great Bath, fragrant oils across both the Men's West Suite and Women's East Suite, brisk bouts in the South Outdoor Gym, and roaring steam from our exterior sunken furnaces (S1 & S2). Keep our ledger spotless… and watch the shadows in the SW stoking yard."
          : `Salve, Bathkeeper! Day ${this.sim.day} dawns crisp over Aquae Sulis. Our treasury holds ${Math.round(this.sim.denarii)} Denarii. Shall we commission new fixtures or open the Bath House gates?`;

    this.hud.openDialogue({
      speaker: 'Gaius the Architect',
      role: 'Imperial Steward of Aquae Sulis',
      text: greeting,
      choices: [
        ...(this.sim.phase === 'dawn'
          ? [
              {
                label: 'Open the Bath House gates and welcome patrons!',
                hint: 'Begin Open Hours',
                onSelect: () => {
                  this.hud.closeDialogue();
                  this.openBathhouseGates();
                },
              },
            ]
          : []),
        {
          label: 'Inspect the Imperial Upgrade Ledger',
          hint: `${Math.round(this.sim.denarii)} Denarii available`,
          onSelect: () => {
            this.hud.closeDialogue();
            this.paused = true;
            document.exitPointerLock?.();
            this.hud.openLedger(this.sim, 'upgrades');
          },
        },
        {
          label: 'Tell me about the Furnaces, North Great Drain & Sacred Spring',
          onSelect: () => {
            this.hud.openDialogue({
              speaker: 'Gaius the Architect',
              role: 'Imperial Steward of Aquae Sulis',
              text: "Two exterior sunken staff furnaces feed our raised +0.65m hypocausts: the SW Stoking Yard (S2, -1.30m) behind West Caldarium O/P and the NE Furnace (S1, -1.52m) firing south into Women's Room F. Along the NORTH flank runs the walkable Great Drain culvert (Z = -17.0m, -2.00m) carrying overflow east from the Sacred Spring sluice. Public bathers may gaze into the Sacred Spring only through the 3 South Viewing Windows (W3), while Temple worshippers walk out East Gate (T1) and around the Roman streets to enter the South bath doors (E0 / E2).",
              choices: [{ label: 'Understood, Gaius.', onSelect: () => this.hud.closeDialogue() }],
            });
          },
        },
        {
          label: 'Back to my duties.',
          onSelect: () => this.hud.closeDialogue(),
        },
      ],
    });
  }

  private openServusDialogue(npc: RomanNpc): void {
    const setOrder = (order: ServusOrder, msg: string) => {
      if (typeof npc.servusIndex === 'number') {
        this.sim.servusOrders[npc.servusIndex] = order;
      }
      this.npcs.sendServusToOrder(npc, order);
      this.hud.closeDialogue();
      this.hud.toast(`${npc.name}: "${msg}"`, 'normal');
    };

    this.hud.openDialogue({
      speaker: npc.name,
      role: 'Bathhouse Servus Attendant',
      text: `At your command, Dominus. I am currently assigned to the ${(npc.servusOrder ?? 'atrium').toUpperCase()}. Where should I work?`,
      choices: [
        { label: 'Tend the Great Bath Hall (Emerald Pool & Linens)', onSelect: () => setOrder('atrium', 'On my way to the Great Bath, Dominus.') },
        { label: 'Tend the East Baths (Lucas Bath & Oil Alcoves)', onSelect: () => setOrder('tepidarium', 'I will tend the East Baths.') },
        { label: 'Tend the Circular Bath (Cold Plunge)', onSelect: () => setOrder('frigidarium', 'Heading to the Circular Bath.') },
        { label: 'Wait quietly by the South Schola (Stay out of my way)', onSelect: () => setOrder('wait', 'I will wait by the South colonnade until summoned.') },
      ],
    });
  }

  private openGuardDialogue(guard: RomanNpc): void {
    const hosp = this.sim.hospitalityLevel;
    const bribeCost = Math.max(45, 110 - (hosp - 1) * 8);
    const bluffChance = Math.min(0.92, 0.42 + (hosp - 1) * 0.08);

    this.hud.openDialogue({
      speaker: guard.name,
      role: 'Cohortes Urbanae · City Watch',
      text: guard.guardFoundMinor
        ? 'Hold right there, Bathkeeper! My inspection uncovered disturbing irregularities in your halls. Give me one good reason not to haul you to the magistrate!'
        : 'Step aside, Bathkeeper. The City Watch is sweeping this complex on citizens\' reports. Keep your hands visible.',
      choices: [
        {
          label: `Bluff: "Just spilled red Campanian wine & steam pressure, Optio!"`,
          hint: `${Math.round(bluffChance * 100)}% Rhetoric chance`,
          onSelect: () => {
            this.hud.closeDialogue();
            if (Math.random() < bluffChance) {
              guard.guardFoundMinor = false;
              guard.guardBribed = true;
              this.sim.grantSkillXp('hospitality', 28);
              this.sim.watchTimer = Math.min(this.sim.watchTimer, 8);
              this.hud.toast(`${guard.name} buys your silver-tongued excuse and prepares to depart!`, 'skill');
            } else {
              this.hud.toast(`${guard.name} scowls: "Do not mock the Watch!" Offer coin or hide everything!`, 'danger');
            }
          },
        },
        {
          label: `Slip him ${bribeCost} Denarii to look the other way`,
          hint: this.sim.denarii >= bribeCost ? 'Guaranteed dismissal' : 'Not enough Denarii',
          disabled: this.sim.denarii < bribeCost,
          onSelect: () => {
            this.sim.denarii -= bribeCost;
            this.sim.tally.bribesPaid += bribeCost;
            this.sim.grantSkillXp('hospitality', 18);
            this.sound.playCoin();
            guard.guardBribed = true;
            guard.guardFoundMinor = false;
            this.sim.watchTimer = 2;
            this.hud.closeDialogue();
            this.hud.toast(`${guard.name} pockets ${bribeCost} Denarii and calls off the Watch sweep!`, 'skill');
          },
        },
        {
          label: '"Inspect whatever you wish, Optio."',
          onSelect: () => this.hud.closeDialogue(),
        },
      ],
    });
  }

  private spawnNextGuest(): void {
    // Day 2 spawns Senator Marcus Crassus entering from South Street through the SW Paved Forecourt (E0 -> E1)!
    if (this.sim.day === 2 && !this.sim.crassusSpawnedToday && this.spawnedGuestsToday >= 1) {
      this.sim.crassusSpawnedToday = true;
      this.spawnedGuestsToday++;
      this.npcs.spawnNpc('senator', -23.8, UPPER_Y, 25.8, {
        name: 'Senator Marcus Crassus',
        gender: 'male',
        isContractTarget: true,
      });
      this.hud.toast('Senator Marcus Crassus has arrived at the SW Bath Forecourt (E0)!', 'warn');
      return;
    }

    // Day 3+ ensures the active wax-sealed contract target visits via main Bath House street entrance E0!
    const ct = this.sim.activeContract;
    if (ct && !ct.completed && this.spawnedGuestsToday === 2) {
      const exists = this.npcs.npcs.some((n) => n.name === ct.targetName);
      if (!exists) {
        this.spawnedGuestsToday++;
        this.npcs.spawnNpc(ct.targetRole, -23.8, UPPER_Y, 25.8, {
          name: ct.targetName,
          gender: 'male',
          isContractTarget: true,
        });
        if (ct.accepted) {
          this.hud.toast(`Contract Target ${ct.targetName} has arrived at Aquae Sulis.`, 'warn');
        }
        return;
      }
    }

    const role = Math.random() < 0.35 ? 'merchant' : 'plebeian';
    const gender = this.spawnedGuestsToday % 2 === 0 ? 'female' : 'male';
    this.spawnedGuestsToday++;
    // Male guests enter via SW Paved Forecourt (E0); female guests enter via SE Entrance Hall (E2)!
    const spawnX =
      gender === 'female'
        ? 36.4 + (Math.random() - 0.5) * 1.4
        : -23.8 + (Math.random() - 0.5) * 1.6;
    this.npcs.spawnNpc(role, spawnX, UPPER_Y, 25.8, {
      gender,
      activityFocus: 'bath',
    });
  }

  private lastRenderMs = 0;
  private sceneDrawCalls = 0;
  private sceneTriangles = 0;
  private softTimer: number | null = null;
  private manualRenderHold = false;
  private snapFogNextFrame = false;
  private readonly fogColorSub = new THREE.Color(0xc8b9a2);
  private readonly fogColorSteam = new THREE.Color(0xe5d3bc);
  private readonly fogColorSpring = new THREE.Color(0xd2ddd2);
  private readonly fogColorDay = new THREE.Color(0xdce2da);
  private readonly fogColorAerial = new THREE.Color(0xdbe4e6);
  private readonly titleFocus = new THREE.Vector3(0, 0, 0);

  private scheduleImmediateFrame(): void {
    if (this.manualRenderHold) return;
    if (this.softTimer !== null) {
      window.clearTimeout(this.softTimer);
      this.softTimer = null;
      requestAnimationFrame(this.loop);
    }
  }

  private renderAndSchedule(idleDelayMs = 90): void {
    const t0 = performance.now();
    const isSub =
      this.started &&
      !this.aerialMode &&
      (this.player.roomId === 'praefurnium' || this.player.roomId === 'tunnel');
    if (this.filmicPass) {
      this.filmicPass.uniforms.uTime.value = this.elapsed;
      // Stage 1 Cutaway: exterior sunken furnaces (S1/S2) and open-top North Great Drain keep clear daylight readability
      this.filmicPass.uniforms.uSubterranean.value = isSub ? 0.22 : 0.0;
      this.filmicPass.uniforms.uVignette.value = isSub ? 0.28 : this.aerialMode ? 0.18 : 0.24;
    }
    this.scene.environmentIntensity = isSub ? 0.28 : 0.34;

    if (this.sim.graphicsQuality === 'high' && this.composer) {
      this.bloomPass.strength = isSub ? 0.34 : 0.28;
      this.composer.render();
    } else {
      this.renderer.render(this.scene, this.camera);
      this.sceneDrawCalls = this.renderer.info.render.calls;
      this.sceneTriangles = this.renderer.info.render.triangles;
    }
    this.lastRenderMs = performance.now() - t0;

    const statsEl = document.getElementById('tour-stats');
    if (statsEl && !statsEl.parentElement?.classList.contains('hidden')) {
      statsEl.textContent = `${Math.round(this.sceneTriangles / 1000)}k tris · ${this.sceneDrawCalls} calls · ${Math.round(this.lastRenderMs)}ms · ${this.npcs.npcs.length} NPCs`;
    }

    if (this.manualRenderHold) return;

    // On real hardware GPUs, ALWAYS run full native requestAnimationFrame (60–120 FPS) with zero throttling!
    if (this.isSoftwareWebGL) {
      const pauseMs = Math.max(idleDelayMs, Math.min(3000, Math.round(this.lastRenderMs * 1.8) + 450));
      this.softTimer = window.setTimeout(() => {
        this.softTimer = null;
        requestAnimationFrame(this.loop);
      }, pauseMs);
    } else {
      requestAnimationFrame(this.loop);
    }
  }

  private loop = (): void => {
    const dt = Math.min(0.05, this.clock.getDelta());
    this.elapsed += dt;

    if (!this.started) {
      // Gentle atmospheric fly-camera showcase sweeping down the 1:1 Great Bath Hall!
      this.camera.position.x = -10.8;
      this.camera.position.y = 3.1 + Math.cos(this.elapsed * 0.2) * 0.22;
      this.camera.position.z = Math.sin(this.elapsed * 0.14) * 3.0;
      this.camera.lookAt(8.0, 1.3, 0.0);
      this.world.update(dt, this.elapsed, 0.45, 0.28, 'open', this.sim.graphicsQuality, this.titleFocus, 'atrium');
      this.renderAndSchedule(520);
      return;
    }

    if (!this.paused && !this.gameOver) {
      // Spawn guests steadily during Open Hours
      if (this.sim.phase === 'open' && this.spawnedGuestsToday < this.maxGuestsToday) {
        this.guestSpawnTimer -= dt;
        if (this.guestSpawnTimer <= 0) {
          this.spawnNextGuest();
          this.guestSpawnTimer = 14 + Math.random() * 10;
        }
      }

      // 1. Update Simulation & Room Physics
      const simRes = this.sim.update(dt, this.world, this.npcs.npcs);
      if (simRes.duskFinished) {
        this.showDuskSummary();
      }

      // 2. Update Aerial Orbit Camera OR First-Person Player Controller & KCD Hold Actions
      if (this.aerialMode) {
        this.updateAerialCamera(dt);
      } else {
        this.player.update(dt, this.world, this.paused, this.sim.subterfugeLevel);
        if (!this.holdInteractDown && this.player.activeAction) {
          this.player.activeAction = null;
        }
      }

      // 3. Update 3D World Shaders, Dynamic Shadows, Level/Landscape Culling, River Avon, Steam & Doors
      const activeFocus = this.aerialMode ? this.camera.position : this.player.position;
      const activeRoom = this.aerialMode ? 'north_plaza' : this.player.roomId;
      this.world.update(
        dt,
        this.elapsed,
        this.sim.furnaceHeat,
        this.sim.getDayProgress(),
        this.sim.phase,
        this.sim.graphicsQuality,
        activeFocus,
        activeRoom
      );

      // 4. Update Dynamic Atmospheric Perspective Fog across Aquae Sulis (Stage 1 Open-Top Cutaway friendly!)
      const fog = this.scene.fog as THREE.FogExp2;
      const isAerialView = this.aerialMode || this.camera.position.y > 6.0;
      const fogLerp = this.snapFogNextFrame ? 1.0 : Math.min(1.0, dt * 3.5);
      this.snapFogNextFrame = false;
      if (!isAerialView && (this.player.roomId === 'praefurnium' || this.player.roomId === 'tunnel')) {
        fog.color.lerp(this.fogColorSub, fogLerp);
        fog.density += (0.0085 - fog.density) * fogLerp;
        this.world.hemiLight.intensity *= 0.78;
      } else if (!isAerialView && this.player.roomId === 'caldarium') {
        const steam = this.world.climates.caldarium.steamDensity;
        fog.color.lerp(this.fogColorSteam, fogLerp);
        fog.density += (0.015 + steam * 0.034 - fog.density) * fogLerp;
      } else if (!isAerialView && this.player.roomId === 'east_womens') {
        const steam = this.world.climates.east_womens?.steamDensity ?? 0.25;
        fog.color.lerp(this.fogColorSteam, fogLerp);
        fog.density += (0.012 + steam * 0.024 - fog.density) * fogLerp;
      } else if (!isAerialView && this.player.roomId === 'sacred_spring') {
        fog.color.lerp(this.fogColorSpring, fogLerp);
        fog.density += (0.012 - fog.density) * fogLerp;
      } else if (isAerialView) {
        fog.color.lerp(this.fogColorAerial, fogLerp);
        fog.density += (0.00175 - fog.density) * fogLerp;
      } else if (
        this.player.roomId === 'temple_precinct' ||
        this.player.roomId === 'north_plaza' ||
        this.player.roomId === 'south_gym'
      ) {
        fog.color.lerp(this.fogColorAerial, fogLerp);
        fog.density += (0.0018 - fog.density) * fogLerp;
      } else {
        fog.color.lerp(this.fogColorDay, fogLerp);
        fog.density += (0.0040 - fog.density) * fogLerp;
      }

      // 5. Update NPC AI, Witness Perception & Watch Patrols
      const perception = this.npcs.update(
        dt,
        this.player,
        this.sim.subterfugeLevel,
        this.sim.watchActive,
        this.sim.upgrades
      );

      // 6. Compute Contextual Look-At Prompt (disabled during aerial diorama overview)
      this.currentLook = this.aerialMode ? null : this.computeLookTarget();

      // 7. Update Procedural Spatial Web Audio
      const activeGuests = this.npcs.npcs.filter(
        (n) => (n.role === 'plebeian' || n.role === 'merchant' || n.role === 'senator') && n.state !== 'dead' && n.state !== 'incinerated' && n.state !== 'gone'
      );
      const avgSat =
        activeGuests.length > 0
          ? activeGuests.reduce((acc, g) => acc + g.satisfaction, 0) / activeGuests.length
          : 82;

      const tension = Math.max(
        perception.maxAwareness / 100,
        this.sim.watchActive ? 0.72 : 0,
        this.player.carryItem?.type === 'body' ? 0.58 : 0
      );
      this.sound.updateAmbience(
        dt,
        activeRoom,
        this.sim.furnaceHeat,
        this.world.climates.caldarium.steamDensity,
        activeGuests.length,
        tension
      );

      // 8. Refresh Minimalist Roman HUD
      this.hud.update({
        sim: this.sim,
        world: this.world,
        roomId: activeRoom,
        avgSatisfaction: avgSat,
        beltItem: this.player.beltItem,
        carryItem: this.player.carryItem,
        crouching: this.player.crouching,
        awareness: perception.maxAwareness,
        beingWatchedBy: perception.beingWatchedBy,
        inSteamCover:
          !this.aerialMode &&
          ((this.player.roomId === 'caldarium' && this.world.climates.caldarium.steamDensity > 0.45) ||
            (this.player.roomId === 'east_womens' && (this.world.climates.east_womens?.steamDensity ?? 0) > 0.45)),
        lookPrompt: this.currentLook ? { title: this.currentLook.title, lines: this.currentLook.lines } : null,
        activeAction: this.player.activeAction,
      });
    }

    this.renderAndSchedule(this.paused ? 200 : 90);
  };
}

const game = new ThermaeGame();
game.boot().catch((err) => {
  console.error('Failed to boot Thermae Imperium:', err);
  const el = document.getElementById('loading-status');
  if (el) el.textContent = `Initialization error: ${String(err)}`;
});
