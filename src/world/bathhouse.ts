import * as THREE from 'three';
import { AssetBank } from '../core/assets';
import {
  BloodStain,
  CubbySlotState,
  DayPhase,
  GraphicsQuality,
  OilAlcoveState,
  PoolState,
  RoomClimate,
  RoomId,
} from '../types';
import {
  COLUMN_POSITIONS,
  CUBBY_RACKS,
  DOORS,
  DoorSpec,
  GAIUS_DAIS,
  OIL_ALCOVES,
  POOLS,
  PoolRect,
  SUB_Y,
  UPPER_Y,
} from './blueprint';
import { MediterraneanSkyDome, SunlitDustMotes } from './environment';
import { createFlameMaterial, createGodRayMaterial, createRomanWaterMaterial, SteamField } from './shaders';

export interface DoorRuntime {
  spec: DoorSpec;
  pivot: THREE.Object3D;
  barMesh?: THREE.Object3D;
  open: boolean;
  barred: boolean;
  angle: number;
  targetAngle: number;
}

export interface PoolRuntime {
  rect: PoolRect;
  state: PoolState;
  waterMesh: THREE.Mesh;
  waterMat: THREE.ShaderMaterial;
  valveWheel?: THREE.Object3D;
  waterJet?: THREE.Mesh;
}

export interface WorldInteractable {
  id: string;
  kind:
    | 'door'
    | 'door_bar'
    | 'valve'
    | 'damper'
    | 'furnace'
    | 'bellows'
    | 'woodpile'
    | 'linen_stand'
    | 'wash_basin'
    | 'skimmer_rack'
    | 'oil_amphora'
    | 'cubby'
    | 'contract_table'
    | 'hemlock_stash'
    | 'pool'
    | 'blood';
  label: string;
  position: THREE.Vector3;
  radius: number;
  refId: string;
}

export interface CubbyVisual {
  state: CubbySlotState;
  purseNode?: THREE.Object3D;
  worldPos: THREE.Vector3;
}

export interface OilAlcoveVisual {
  state: OilAlcoveState;
  mesh: THREE.Object3D;
  poisonGlow: THREE.Mesh;
}

export class BathhouseWorld {
  public group = new THREE.Group();
  public doors = new Map<string, DoorRuntime>();
  public pools = new Map<string, PoolRuntime>();
  public climates: Record<RoomId, RoomClimate> = {
    atrium: { temperature: 25, steamDensity: 0.03 },
    frigidarium: { temperature: 16, steamDensity: 0.0 },
    tepidarium: { temperature: 34, steamDensity: 0.14 },
    caldarium: { temperature: 44, steamDensity: 0.56 },
    praefurnium: { temperature: 48, steamDensity: 0.08 },
    tunnel: { temperature: 28, steamDensity: 0.04 },
  };

  public cubbies: CubbyVisual[] = [];
  public oilAlcoves: OilAlcoveVisual[] = [];
  public interactables: WorldInteractable[] = [];
  public bloodStains: Array<{ data: BloodStain; mesh: THREE.Mesh }> = [];

  // Dynamic fixtures
  public damperClosed = false;
  public damperBroken = false;
  private damperLever?: THREE.Object3D;
  private fireboxDoor?: THREE.Object3D;
  private bellowsTop?: THREE.Object3D;
  public bellowsPumpAnim = 0;
  public fireboxOpenAnim = 0;
  public contractScrollMesh?: THREE.Object3D;
  public skimmerWorldMesh?: THREE.Object3D;
  public atriumLinenStacks: THREE.Object3D[] = [];
  public tepidariumLinenStacks: THREE.Object3D[] = [];
  public cleanLinenStock = 3; // 0..6

  // Lighting & Atmospheric Systems
  public sunLight!: THREE.DirectionalLight;
  public hemiLight!: THREE.HemisphereLight;
  private furnaceLight!: THREE.PointLight;
  private emberLights: Array<{ light: THREE.PointLight; baseIntensity: number; phase: number }> = [];
  private godRayMats: THREE.ShaderMaterial[] = [];
  private flameMat!: THREE.ShaderMaterial;
  private skyDome!: MediterraneanSkyDome;
  private dustMotes!: SunlitDustMotes;
  private contactShadowMat!: THREE.MeshBasicMaterial;
  private edgeAoMat!: THREE.MeshBasicMaterial;
  private caldariumSteam!: SteamField;
  private tepidariumSteam!: SteamField;
  private furnaceSparks!: THREE.Points;
  private sparkPositions!: Float32Array;
  private sparkPhases!: Float32Array;

  public colliders: Array<{ x: number; z: number; r: number; yMin: number; yMax: number }> = [];

  private assets: AssetBank;

  constructor(assets: AssetBank) {
    this.assets = assets;
    this.flameMat = createFlameMaterial();
    this.contactShadowMat = new THREE.MeshBasicMaterial({
      map: this.assets.contactShadowTex,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
    });
    this.edgeAoMat = new THREE.MeshBasicMaterial({
      map: this.assets.edgeAoTex,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
    });
    this.buildLighting();
    this.buildUpperRooms();
    this.buildSubterraneanPraefurnium();
    this.buildServiceTunnels();
    this.buildPools();
    this.buildDoors();
    this.buildArchitectureAndProps();
    this.buildAtmosphericEffects();
    this.registerStaticInteractables();
  }

  private buildLighting(): void {
    this.hemiLight = new THREE.HemisphereLight(0xfff0d4, 0x4a3828, 0.34);
    this.group.add(this.hemiLight);

    this.sunLight = new THREE.DirectionalLight(0xffe2ad, 1.95);
    this.sunLight.position.set(14, 24, 12);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(2048, 2048);
    this.sunLight.shadow.camera.near = 2;
    this.sunLight.shadow.camera.far = 55;
    this.sunLight.shadow.camera.left = -24;
    this.sunLight.shadow.camera.right = 24;
    this.sunLight.shadow.camera.top = 22;
    this.sunLight.shadow.camera.bottom = -22;
    this.sunLight.shadow.bias = -0.0004;
    this.sunLight.shadow.normalBias = 0.032;
    this.sunLight.shadow.radius = 3.5;
    this.group.add(this.sunLight);

    // Richly tuned room bounce key lights (balanced with HDR IBL so shadows retain deep 3D relief!)
    const addBounce = (x: number, y: number, z: number, color: number, intensity: number, dist: number) => {
      const p = new THREE.PointLight(color, intensity, dist, 1.45);
      p.position.set(x, y, z);
      this.group.add(p);
      return p;
    };

    // Atrium warm sunlit & brazier fill
    const atr = addBounce(0, 4.9, 3.2, 0xffe4bc, 5.8, 28);
    this.emberLights.push({ light: atr, baseIntensity: 5.8, phase: 0.4 });
    // Frigidarium cool turquoise bounce
    addBounce(-15.2, 4.6, 0, 0xaadcf5, 5.6, 25);
    // Tepidarium warm golden Pompeii fresco bounce
    const tep = addBounce(15.2, 4.6, 0, 0xffc882, 6.4, 25);
    this.emberLights.push({ light: tep, baseIntensity: 6.4, phase: 1.7 });
    // Caldarium misty amber steam glow
    const cal = addBounce(0, 4.5, -11.5, 0xffb46c, 6.2, 25);
    this.emberLights.push({ light: cal, baseIntensity: 6.2, phase: 3.1 });

    // Praefurnium roaring firebox light (dramatic contrast underground!)
    this.furnaceLight = new THREE.PointLight(0xff5e14, 22.0, 24, 1.25);
    this.furnaceLight.position.set(0, SUB_Y + 1.25, -13.0);
    this.group.add(this.furnaceLight);

    // Subterranean service tunnel warm torch sconce fill
    const tun = addBounce(4.2, SUB_Y + 2.0, -10.8, 0xff9b42, 11.0, 22);
    this.emberLights.push({ light: tun, baseIntensity: 11.0, phase: 4.5 });
  }

  private addBox(
    w: number,
    h: number,
    d: number,
    x: number,
    y: number,
    z: number,
    mat: THREE.Material,
    castShadow = false,
    receiveShadow = true
  ): THREE.Mesh {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    mesh.position.set(x, y, z);
    mesh.castShadow = castShadow;
    mesh.receiveShadow = receiveShadow;
    this.group.add(mesh);
    return mesh;
  }

  private addFloorDeckWithCutout(
    minX: number,
    maxX: number,
    minZ: number,
    maxZ: number,
    cutouts: Array<{ minX: number; maxX: number; minZ: number; maxZ: number }>,
    y: number,
    mat: THREE.Material
  ): void {
    // Build solid floor slabs around pool cutouts cleanly (no Z-fighting or holes!)
    const xs = Array.from(new Set([minX, maxX, ...cutouts.flatMap((c) => [c.minX, c.maxX])])).sort((a, b) => a - b);
    const zs = Array.from(new Set([minZ, maxZ, ...cutouts.flatMap((c) => [c.minZ, c.maxZ])])).sort((a, b) => a - b);

    for (let xi = 0; xi < xs.length - 1; xi++) {
      for (let zi = 0; zi < zs.length - 1; zi++) {
        const x0 = xs[xi];
        const x1 = xs[xi + 1];
        const z0 = zs[zi];
        const z1 = zs[zi + 1];
        const cx = (x0 + x1) * 0.5;
        const cz = (z0 + z1) * 0.5;
        const insideCutout = cutouts.some((c) => cx > c.minX && cx < c.maxX && cz > c.minZ && cz < c.maxZ);
        if (insideCutout) continue;
        const w = x1 - x0;
        const d = z1 - z0;
        const m = this.assets.makeTiledMaterial(mat as THREE.MeshStandardMaterial, Math.max(0.5, w / 4), Math.max(0.5, d / 4));
        this.addBox(w, 0.24, d, cx, y - 0.12, cz, m, false, true);
      }
    }
  }

  private addBarrelVault(
    cx: number,
    cz: number,
    spanWidth: number,
    length: number,
    springY: number,
    axis: 'x' | 'z',
    mat: THREE.Material,
    ribMat: THREE.Material
  ): void {
    const radius = spanWidth * 0.5;
    const geo = new THREE.CylinderGeometry(radius, radius, length, 24, 1, true, 0, Math.PI);
    const vaultMat = this.assets.makeTiledMaterial(
      mat as THREE.MeshStandardMaterial,
      Math.max(2, Math.round(spanWidth / 3)),
      Math.max(2, Math.round(length / 3))
    );
    vaultMat.side = THREE.BackSide;
    const mesh = new THREE.Mesh(geo, vaultMat);
    if (axis === 'z') {
      // Runs along Z, arch curves across X
      mesh.rotation.x = Math.PI / 2;
      mesh.rotation.y = Math.PI / 2;
    } else {
      // Runs along X, arch curves across Z
      mesh.rotation.z = Math.PI / 2;
    }
    mesh.position.set(cx, springY, cz);
    mesh.receiveShadow = true;
    this.group.add(mesh);

    // Sculpted travertine transverse vault ribs for real architectural rhythm!
    const ribCount = Math.max(2, Math.floor(length / 4));
    for (let i = 0; i <= ribCount; i++) {
      const offset = -length * 0.5 + (length * i) / ribCount;
      const ribGeo = new THREE.TorusGeometry(radius - 0.08, 0.14, 10, 24, Math.PI);
      const rib = new THREE.Mesh(ribGeo, ribMat);
      if (axis === 'z') {
        rib.position.set(cx, springY, cz + offset);
      } else {
        rib.rotation.y = Math.PI / 2;
        rib.position.set(cx + offset, springY, cz);
      }
      rib.castShadow = true;
      rib.receiveShadow = true;
      this.group.add(rib);
    }

    // Tympanum end-wall lunettes so vaults never show sky leaks
    const lunetteGeo = new THREE.CircleGeometry(radius, 24, 0, Math.PI);
    const lunetteMat = (ribMat as THREE.MeshStandardMaterial).clone();
    lunetteMat.side = THREE.DoubleSide;
    for (const dir of [-1, 1]) {
      const lun = new THREE.Mesh(lunetteGeo, lunetteMat);
      if (axis === 'z') {
        lun.position.set(cx, springY, cz + dir * (length * 0.5 - 0.05));
      } else {
        lun.rotation.y = Math.PI / 2;
        lun.position.set(cx + dir * (length * 0.5 - 0.05), springY, cz);
      }
      this.group.add(lun);
    }
  }

  private addFrescoWallPanel(
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    rotY: number
  ): void {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.y = rotY;

    const plane = new THREE.Mesh(new THREE.PlaneGeometry(w, h), this.assets.materials.pompeiiFresco);
    plane.receiveShadow = true;
    g.add(plane);

    // Carved Roman travertine architectural frame around every fresco mural!
    const trim = this.assets.materials.travertineMolding;
    const border = 0.13;
    const depth = 0.09;
    const topRail = new THREE.Mesh(new THREE.BoxGeometry(w + border * 2.2, border, depth), trim);
    topRail.position.set(0, h * 0.5 + border * 0.45, 0.03);
    const botRail = new THREE.Mesh(new THREE.BoxGeometry(w + border * 2.2, border * 1.15, depth * 1.15), trim);
    botRail.position.set(0, -h * 0.5 - border * 0.5, 0.035);
    const leftRail = new THREE.Mesh(new THREE.BoxGeometry(border, h, depth), trim);
    leftRail.position.set(-w * 0.5 - border * 0.45, 0, 0.03);
    const rightRail = new THREE.Mesh(new THREE.BoxGeometry(border, h, depth), trim);
    rightRail.position.set(w * 0.5 + border * 0.45, 0, 0.03);
    for (const r of [topRail, botRail, leftRail, rightRail]) {
      r.receiveShadow = true;
      g.add(r);
    }
    this.group.add(g);
  }

  private addContactShadow(x: number, y: number, z: number, rx: number, rz = rx): void {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(rx * 2, rz * 2), this.contactShadowMat);
    m.rotation.x = -Math.PI / 2;
    m.position.set(x, y + 0.012, z);
    this.group.add(m);
  }

  private addBaseboardAndAO(x: number, z: number, length: number, rotY: number): void {
    const g = new THREE.Group();
    g.position.set(x, UPPER_Y, z);
    g.rotation.y = rotY;
    // Carved Roman travertine dado plinth skirting
    const plinth = new THREE.Mesh(
      new THREE.BoxGeometry(length, 0.24, 0.11),
      this.assets.materials.travertineMolding
    );
    plinth.position.set(0, 0.12, 0.05);
    plinth.receiveShadow = true;
    g.add(plinth);
    // Floor-wall crevice ambient occlusion gradient band!
    const ao = new THREE.Mesh(new THREE.PlaneGeometry(length, 0.72), this.edgeAoMat);
    ao.rotation.x = -Math.PI / 2;
    ao.position.set(0, 0.011, 0.46);
    g.add(ao);
    this.group.add(g);
  }

  private addFlameBillboard(x: number, y: number, z: number, scale = 0.26): void {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    const p1 = new THREE.Mesh(new THREE.PlaneGeometry(scale, scale * 1.45), this.flameMat);
    const p2 = new THREE.Mesh(new THREE.PlaneGeometry(scale, scale * 1.45), this.flameMat);
    p2.rotation.y = Math.PI / 2;
    g.add(p1, p2);
    this.group.add(g);
  }

  private addFriezeBand(x: number, y: number, z: number, length: number, rotY: number): void {
    const mat = this.assets.makeTiledMaterial(this.assets.materials.marbleFrieze, Math.max(1, Math.round(length / 2.2)), 1);
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(length, 0.62, 0.14), mat);
    mesh.position.set(x, y, z);
    mesh.rotation.y = rotY;
    mesh.receiveShadow = true;
    this.group.add(mesh);
  }

  private addWallSegment(
    x: number,
    z: number,
    w: number,
    h: number,
    d: number,
    mat?: THREE.Material
  ): void {
    const useMat =
      mat ??
      this.assets.makeTiledMaterial(
        this.assets.materials.travertine,
        Math.max(1, Math.round(Math.max(w, d) / 3.2)),
        Math.max(1, Math.round(h / 2.8))
      );
    this.addBox(w, h, d, x, UPPER_Y + h * 0.5, z, useMat, true, true);
  }

  private buildUpperRooms(): void {
    const M = this.assets.materials;
    const H = 5.4; // Main wall height before vaults

    // ================= 1. GRAND ATRIUM & APODYTERIUM =================
    // Floor around impluvium
    this.addFloorDeckWithCutout(-9, 9, -5, 11, [POOLS[0]], UPPER_Y, M.opusSectile);

    // Gaius's Raised Marble Dais (Atrium NE)
    this.addBox(3.8, GAIUS_DAIS.topY, 3.6, 6.7, GAIUS_DAIS.topY * 0.5, -2.8, M.polishedMarble, true, true);
    // Two broad marble dais steps facing South and West
    this.addBox(3.9, 0.18, 0.42, 6.7, 0.09, -0.82, M.travertineFine, false, true);
    this.addBox(0.42, 0.18, 3.7, 4.62, 0.09, -2.8, M.travertineFine, false, true);

    // Atrium Perimeter Walls
    // South wall (Z = +11) with Imperial Entrance Gate gap X [-0.85, +0.85]
    this.addWallSegment(-5.0, 11.15, 8.2, H, 0.45);
    this.addWallSegment(5.0, 11.15, 8.2, H, 0.45);
    this.addBox(2.2, H - 2.66, 0.45, 0, 2.66 + (H - 2.66) * 0.5, 11.15, M.travertine, true, true);

    // North wall (Z = -5): Caldarium door at X=0, Staff Door A at X=-8.1
    this.addWallSegment(-4.05, -5.0, 6.45, H, 0.45); // X [-7.28..-0.82]
    this.addBox(1.8, H - 2.66, 0.45, 0, 2.66 + (H - 2.66) * 0.5, -5.0, M.travertine, true, true);
    this.addBox(1.8, H - 2.66, 0.45, -8.1, 2.66 + (H - 2.66) * 0.5, -5.0, M.travertine, true, true);
    this.addWallSegment(4.95, -5.0, 8.2, H, 0.45); // X [+0.85..+9.05]

    // West wall (X = -9): Open Grand Arch to Frigidarium Z [-1.6..+1.6]
    this.addWallSegment(-9.0, -3.3, 0.45, H, 3.4);
    this.addWallSegment(-9.0, 6.3, 0.45, H, 9.4);
    this.addBox(0.45, H - 3.9, 3.4, -9.0, 3.9 + (H - 3.9) * 0.5, 0, M.travertine, true, true);

    // East wall (X = +9): Open Grand Arch to Tepidarium Z [-1.6..+1.6]
    this.addWallSegment(9.0, -3.3, 0.45, H, 3.4);
    this.addWallSegment(9.0, 6.3, 0.45, H, 9.4);
    this.addBox(0.45, H - 3.9, 3.4, 9.0, 3.9 + (H - 3.9) * 0.5, 0, M.travertine, true, true);

    // Atrium Coffered Ceiling with genuine open Compluvium Skylight above Impluvium!
    const ceilY = 5.45;
    this.addFloorDeckWithCutout(
      -9.2,
      9.2,
      -5.2,
      11.2,
      [{ minX: -2.8, maxX: 2.8, minZ: 0.6, maxZ: 6.2 }],
      ceilY + 0.25,
      M.cofferedCeiling
    );
    // Skylight parapet coaming & warm sky backdrop above compluvium
    this.addBox(6.2, 0.8, 0.35, 0, ceilY + 0.6, 0.45, M.travertineFine);
    this.addBox(6.2, 0.8, 0.35, 0, ceilY + 0.6, 6.35, M.travertineFine);
    this.addBox(0.35, 0.8, 6.2, -2.95, ceilY + 0.6, 3.4, M.travertineFine);
    this.addBox(0.35, 0.8, 6.2, 2.95, ceilY + 0.6, 3.4, M.travertineFine);

    // Pompeii Fresco Panels & Carved Marble Friezes in Atrium!
    this.addFrescoWallPanel(-4.5, 2.25, 10.88, 5.2, 3.2, Math.PI);
    this.addFrescoWallPanel(4.5, 2.25, 10.88, 5.2, 3.2, Math.PI);
    this.addFrescoWallPanel(4.6, 2.25, -4.74, 5.4, 3.2, 0);
    this.addFrescoWallPanel(-4.0, 2.25, -4.74, 4.8, 3.2, 0);
    this.addFrescoWallPanel(8.74, 2.25, 5.2, 5.6, 3.2, -Math.PI / 2);

    this.addFriezeBand(0, 4.65, 10.86, 17.6, 0);
    this.addFriezeBand(0, 4.65, -4.74, 17.6, 0);
    this.addFriezeBand(-8.74, 4.65, 3.0, 15.6, Math.PI / 2);
    this.addFriezeBand(8.74, 4.65, 3.0, 15.6, Math.PI / 2);

    // ================= 2. FRIGIDARIUM (WEST WING) =================
    this.addFloorDeckWithCutout(-21, -9, -5, 5, [POOLS[1]], UPPER_Y, M.opusSectile);
    // Hero Neptune & Sea Horses Mosaic Medallion on Frigidarium entrance landing!
    const neptuneMesh = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 3.1), M.mosaicNeptune);
    neptuneMesh.rotation.x = -Math.PI / 2;
    neptuneMesh.position.set(-10.75, 0.008, 0.0);
    neptuneMesh.receiveShadow = true;
    this.group.add(neptuneMesh);

    this.addWallSegment(-21.15, 0, 0.45, H, 10.4); // West wall
    this.addWallSegment(-15.0, -5.15, 12.4, H, 0.45); // North wall
    this.addWallSegment(-15.0, 5.15, 12.4, H, 0.45); // South wall
    this.addFriezeBand(-15.0, 4.65, -4.88, 11.8, 0);
    this.addFriezeBand(-15.0, 4.65, 4.88, 11.8, 0);
    this.addFriezeBand(-20.88, 4.65, 0, 9.8, Math.PI / 2);
    this.addBarrelVault(-15.0, 0, 10.2, 12.2, 4.9, 'x', M.cofferedCeiling, M.travertineFine);

    // ================= 3. TEPIDARIUM (EAST WING) =================
    this.addFloorDeckWithCutout(9, 21, -5, 5, [POOLS[2]], UPPER_Y, M.mosaicGeometric);
    this.addWallSegment(21.15, 0, 0.45, H, 10.4); // East wall
    this.addWallSegment(15.0, 5.15, 12.4, H, 0.45); // South wall
    // North wall (Z = -5.15) with hidden Staff Door B at X = 15.5 (gap 14.7..16.3)
    this.addWallSegment(11.85, -5.15, 5.7, H, 0.45);
    this.addWallSegment(18.75, -5.15, 4.9, H, 0.45);
    this.addBox(1.8, H - 2.66, 0.45, 15.5, 2.66 + (H - 2.66) * 0.5, -5.15, M.travertine, true, true);

    // Warm Pompeii frescoes lining Tepidarium
    this.addFrescoWallPanel(20.88, 2.25, 0, 6.2, 3.3, -Math.PI / 2);
    this.addFrescoWallPanel(15.2, 2.25, 4.88, 6.2, 3.3, Math.PI);
    this.addFrescoWallPanel(11.8, 2.25, -4.88, 4.6, 3.3, 0);
    this.addFriezeBand(15.0, 4.65, 4.88, 11.8, 0);
    this.addFriezeBand(15.0, 4.65, -4.88, 11.8, 0);
    this.addBarrelVault(15.0, 0, 10.2, 12.2, 4.9, 'x', M.cofferedCeiling, M.travertineFine);

    // ================= 4. CALDARIUM (NORTH STEAM WING) =================
    this.addFloorDeckWithCutout(-7.2, 7.2, -17.5, -5.0, [POOLS[3], POOLS[4]], UPPER_Y, M.opusSectile);
    this.addWallSegment(0, -17.65, 14.8, H, 0.45); // North wall
    this.addWallSegment(-7.35, -11.25, 0.45, H, 12.8); // West wall
    // East wall (X = +7.35) with hidden Furnace Passage Door C at Z = -15.3 (gap -16.1..-14.5)
    this.addWallSegment(7.35, -9.75, 0.45, H, 9.5);
    this.addWallSegment(7.35, -16.85, 0.45, H, 1.5);
    this.addBox(0.45, H - 2.66, 1.8, 7.35, 2.66 + (H - 2.66) * 0.5, -15.3, M.travertine, true, true);

    this.addFrescoWallPanel(-7.08, 2.25, -10.8, 5.4, 3.2, Math.PI / 2);
    this.addFrescoWallPanel(7.08, 2.25, -10.8, 5.4, 3.2, -Math.PI / 2);
    this.addFrescoWallPanel(-4.0, 2.25, -17.38, 4.4, 3.2, 0);
    this.addFrescoWallPanel(4.0, 2.25, -17.38, 4.4, 3.2, 0);
    this.addFriezeBand(0, 4.65, -17.38, 14.2, 0);
    this.addBarrelVault(0, -11.25, 14.6, 12.6, 4.8, 'z', M.cofferedCeiling, M.travertineFine);

    // Sealed Future Wing Arches (Palaestra in Atrium SE & Laconicum in Caldarium NW)
    this.buildSealedWingArch(8.78, 0, 7.8, -Math.PI / 2, 'PALAESTRA');
    this.buildSealedWingArch(-7.12, 0, -15.2, Math.PI / 2, 'LACONICUM');

    // Architectural Marble Baseboards + Floor-Wall Crevice AO across all 4 sunlit chambers!
    // Atrium perimeter
    this.addBaseboardAndAO(-5.0, 10.9, 7.6, Math.PI);
    this.addBaseboardAndAO(5.0, 10.9, 7.6, Math.PI);
    this.addBaseboardAndAO(-4.0, -4.75, 6.2, 0);
    this.addBaseboardAndAO(4.6, -4.75, 7.6, 0);
    this.addBaseboardAndAO(-8.75, 6.2, 9.0, Math.PI / 2);
    this.addBaseboardAndAO(8.75, 6.2, 9.0, -Math.PI / 2);
    // Frigidarium perimeter
    this.addBaseboardAndAO(-15.0, -4.9, 11.6, 0);
    this.addBaseboardAndAO(-15.0, 4.9, 11.6, Math.PI);
    this.addBaseboardAndAO(-20.9, 0.0, 9.6, Math.PI / 2);
    // Tepidarium perimeter
    this.addBaseboardAndAO(15.0, 4.9, 11.6, Math.PI);
    this.addBaseboardAndAO(11.8, -4.9, 5.2, 0);
    this.addBaseboardAndAO(18.6, -4.9, 4.4, 0);
    this.addBaseboardAndAO(20.9, 0.0, 9.6, -Math.PI / 2);
    // Caldarium perimeter
    this.addBaseboardAndAO(0.0, -17.4, 14.2, 0);
    this.addBaseboardAndAO(-7.1, -11.25, 12.2, Math.PI / 2);
    this.addBaseboardAndAO(7.1, -9.8, 9.2, -Math.PI / 2);

    // Exterior Roman Terracotta Roof Eaves & Mediterranean Cypress silhouettes peeking above Atrium Compluvium skylight!
    const roofTileMat = new THREE.MeshStandardMaterial({ color: 0x9b4528, roughness: 0.78, metalness: 0.04 });
    const eaveY = 6.35;
    const addEave = (w: number, d: number, x: number, z: number, rx: number, rz: number) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.16, d), roofTileMat);
      m.position.set(x, eaveY, z);
      m.rotation.set(rx, 0, rz);
      this.group.add(m);
    };
    addEave(6.8, 1.0, 0, 0.25, 0.36, 0);
    addEave(6.8, 1.0, 0, 6.55, -0.36, 0);
    addEave(1.0, 6.8, -3.15, 3.4, 0, -0.36);
    addEave(1.0, 6.8, 3.15, 3.4, 0, 0.36);

    const cypressMat = new THREE.MeshStandardMaterial({ color: 0x264427, roughness: 0.9 });
    const cypressPos: Array<[number, number, number]> = [
      [-6.5, 9.8, -2.5],
      [6.8, 10.5, -1.8],
      [-5.8, 9.2, 9.5],
      [6.4, 10.0, 8.8],
    ];
    for (const [cx, cy, cz] of cypressPos) {
      const tree = new THREE.Mesh(new THREE.ConeGeometry(1.1, 6.5, 9), cypressMat);
      tree.position.set(cx, cy, cz);
      this.group.add(tree);
    }
  }

  private buildSealedWingArch(x: number, y: number, z: number, rotY: number, title: string): void {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.y = rotY;

    const frame = this.assets.cloneModel('roman_door_frame');
    frame.scale.set(0.95, 0.95, 0.6);
    g.add(frame);

    // Stone seal slab inside frame
    const slab = new THREE.Mesh(
      new THREE.BoxGeometry(1.55, 2.55, 0.24),
      this.assets.materials.travertineFine
    );
    slab.position.set(0, 1.28, -0.05);
    g.add(slab);

    // Carved bronze plaque with room title via canvas texture
    const c = document.createElement('canvas');
    c.width = 512;
    c.height = 128;
    const ctx = c.getContext('2d')!;
    ctx.fillStyle = '#3a2b1c';
    ctx.fillRect(0, 0, 512, 128);
    ctx.strokeStyle = '#c89b4b';
    ctx.lineWidth = 8;
    ctx.strokeRect(8, 8, 496, 112);
    ctx.fillStyle = '#f0cc7c';
    ctx.font = 'bold 42px Georgia, serif';
    ctx.textAlign = 'center';
    ctx.fillText(title, 256, 62);
    ctx.font = '24px Georgia, serif';
    ctx.fillStyle = '#cdb58a';
    ctx.fillText('IMPERIAL EXPANSION WING', 256, 100);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    const plaque = new THREE.Mesh(
      new THREE.PlaneGeometry(1.25, 0.32),
      new THREE.MeshStandardMaterial({ map: tex, roughness: 0.45, metalness: 0.4 })
    );
    plaque.position.set(0, 1.72, 0.09);
    g.add(plaque);

    this.group.add(g);
  }

  private buildSubterraneanPraefurnium(): void {
    const M = this.assets.materials;
    const brickFloor = this.assets.makeTiledMaterial(M.sootBrick, 4, 3);
    const brickWall = this.assets.makeTiledMaterial(M.sootBrick, 3, 1.5);
    const H = 2.55; // Cramped gritty 2.55m headroom right underneath Caldarium pools!

    // Floor & ceiling slab
    this.addBox(13.2, 0.24, 8.6, 0, SUB_Y - 0.12, -12.65, brickFloor, false, true);
    this.addBox(13.2, 0.24, 8.6, 0, SUB_Y + H + 0.12, -12.65, brickFloor, false, true);

    // North & South brick walls
    this.addBox(13.2, H, 0.45, 0, SUB_Y + H * 0.5, -16.9, brickWall, false, true);
    this.addBox(13.2, H, 0.45, 0, SUB_Y + H * 0.5, -8.4, brickWall, false, true);

    // West wall (X=-6.5) with tunnel A gap at Z [-12.5..-10.7]
    this.addBox(0.45, H, 4.4, -6.5, SUB_Y + H * 0.5, -14.7, brickWall);
    this.addBox(0.45, H, 2.3, -6.5, SUB_Y + H * 0.5, -9.55, brickWall);

    // East wall (X=+6.5) with tunnel B/C junction gap at Z [-10.7..-8.9]
    this.addBox(0.45, H, 6.2, 6.5, SUB_Y + H * 0.5, -13.8, brickWall);

    // Low vaulted brick ribs overhead
    for (let z = -15.8; z <= -9.5; z += 2.1) {
      this.addBox(12.8, 0.28, 0.34, 0, SUB_Y + H - 0.12, z, brickWall);
    }

    // Authentic Roman Hypocaust Pilae Stacks along North-West & North-East glowing with embers!
    const pilaeCoords: Array<[number, number]> = [
      [-5.3, -15.8],
      [-3.9, -15.8],
      [3.9, -15.8],
      [5.3, -15.8],
      [-5.3, -9.4],
      [5.3, -13.5],
    ];
    for (const [px, pz] of pilaeCoords) {
      const pilae = this.assets.cloneModel('hypocaust_pilae');
      pilae.position.set(px, SUB_Y, pz);
      this.group.add(pilae);
      this.colliders.push({ x: px, z: pz, r: 0.48, yMin: SUB_Y - 0.5, yMax: SUB_Y + 2.5 });
    }

    // Hero Hypocaust Furnace (.glb) centered against North wall
    const furnace = this.assets.cloneModel('hypocaust_furnace');
    furnace.position.set(0, SUB_Y, -15.3);
    this.group.add(furnace);
    this.fireboxDoor = furnace.getObjectByName('FireboxDoor') ?? undefined;
    this.bellowsTop = furnace.getObjectByName('BellowsTop') ?? undefined;
    this.colliders.push({ x: 0, z: -15.4, r: 1.35, yMin: SUB_Y - 0.5, yMax: SUB_Y + 2.6 });

    // Woodpile rack stacked with firewood bundles (-4.8, SUB_Y, -13.2)
    for (let i = 0; i < 6; i++) {
      const bundle = this.assets.cloneModel('firewood_bundle');
      const row = Math.floor(i / 3);
      const col = i % 3;
      bundle.position.set(-4.9 + col * 0.42 - row * 0.12, SUB_Y + 0.16 + row * 0.25, -13.4);
      bundle.rotation.y = (i % 2) * 0.18 - 0.08;
      this.group.add(bundle);
    }

    // Underground Contraband & Wax-Sealed Contract Table (+4.4, SUB_Y, -11.4)
    const table = this.assets.cloneModel('linen_stand');
    table.position.set(4.5, SUB_Y, -11.4);
    table.rotation.y = -Math.PI / 2;
    // Remove towels on the dark underground table
    for (let i = 0; i < 3; i++) {
      const t = table.getObjectByName(`TowelStack_${i}`);
      if (t) t.visible = false;
    }
    this.group.add(table);
    this.colliders.push({ x: 4.5, z: -11.4, r: 0.65, yMin: SUB_Y - 0.5, yMax: SUB_Y + 2.0 });

    const scroll = this.assets.cloneModel('contract_scroll');
    scroll.position.set(4.45, SUB_Y + 0.98, -11.2);
    scroll.rotation.y = 0.4;
    this.group.add(scroll);
    this.contractScrollMesh = scroll;

    const hemlockStash = this.assets.cloneModel('tool_hemlock');
    hemlockStash.position.set(4.52, SUB_Y + 0.99, -11.7);
    this.group.add(hemlockStash);

    // Hanging oil lamp over contract table & furnace corridor
    this.placeOilLamp(4.2, SUB_Y + H, -11.4, 0.72);
    this.placeOilLamp(-4.2, SUB_Y + H, -13.2, 0.72);
    this.placeOilLamp(0.0, SUB_Y + H, -11.6, 0.65);
  }

  private buildServiceTunnels(): void {
    const M = this.assets.materials;
    const brick = this.assets.makeTiledMaterial(M.sootBrick, 2.5, 1.5);

    const buildRampCorridor = (
      x: number,
      zStart: number,
      zEnd: number,
      yStart: number,
      yEnd: number,
      width = 1.9
    ) => {
      const dz = zEnd - zStart;
      const dy = yEnd - yStart;
      const horizLen = Math.abs(dz);
      const slopeLen = Math.sqrt(horizLen * horizLen + dy * dy);
      const slopeAngle = Math.atan2(dy, dz); // rotation around X

      const midZ = (zStart + zEnd) * 0.5;
      const midY = (yStart + yEnd) * 0.5;

      // Sloped brick floor + ceiling
      const floor = new THREE.Mesh(new THREE.BoxGeometry(width, 0.24, slopeLen + 0.5), brick);
      floor.position.set(x, midY - 0.12, midZ);
      floor.rotation.x = -slopeAngle;
      floor.receiveShadow = true;
      this.group.add(floor);

      const ceil = new THREE.Mesh(new THREE.BoxGeometry(width + 0.3, 0.24, slopeLen + 0.5), brick);
      ceil.position.set(x, midY + 2.55, midZ);
      ceil.rotation.x = -slopeAngle;
      this.group.add(ceil);

      // Step treads visual accents along ramp so it looks like true worn Roman brick steps!
      const steps = 14;
      for (let i = 0; i < steps; i++) {
        const t = (i + 0.5) / steps;
        const sz = zStart + dz * t;
        const sy = yStart + dy * t;
        const tread = new THREE.Mesh(new THREE.BoxGeometry(width - 0.12, 0.14, horizLen / steps + 0.08), M.travertineFine);
        tread.position.set(x, sy - 0.05, sz);
        tread.receiveShadow = true;
        this.group.add(tread);
      }

      // Flanking brick walls
      const wallH = Math.abs(dy) + 3.0;
      const wallMidY = Math.min(yStart, yEnd) + wallH * 0.5 - 0.2;
      this.addBox(0.3, wallH, horizLen + 1.4, x - width * 0.5 - 0.15, wallMidY, midZ, brick);
      this.addBox(0.3, wallH, horizLen + 1.4, x + width * 0.5 + 0.15, wallMidY, midZ, brick);

      // Glowing wall sconce accent (emissive without multiplying WebGL PointLight shader cost)
      const sconce = new THREE.Mesh(
        new THREE.SphereGeometry(0.11, 8, 8),
        new THREE.MeshBasicMaterial({ color: 0xffb35c })
      );
      sconce.position.set(x, midY + 2.1, midZ);
      this.group.add(sconce);
    };

    // Tunnel A: Atrium NW (-8.3, Z=-5.4 -> -11.5) descending Y=0 -> -3.8 + east turn into Praefurnium
    buildRampCorridor(-8.35, -5.4, -11.6, UPPER_Y, SUB_Y, 1.85);
    this.addBox(3.4, 0.24, 1.9, -7.7, SUB_Y - 0.12, -11.6, brick);
    this.addBox(3.4, 0.24, 1.9, -7.7, SUB_Y + 2.55, -11.6, brick);
    this.addBox(3.4, 2.7, 0.3, -7.7, SUB_Y + 1.3, -12.6, brick);
    this.addBox(3.4, 2.7, 0.3, -7.7, SUB_Y + 1.3, -10.6, brick);
    this.addBox(0.3, 2.7, 2.2, -9.35, SUB_Y + 1.3, -11.6, brick);

    // Tunnel C: Caldarium NE (+8.65, Z=-14.6 -> -9.9) descending Y=0 -> -3.8
    // Top vestibule landing outside Caldarium door (+7.2, -15.3)
    this.addBox(2.6, 0.24, 2.2, 8.4, UPPER_Y - 0.12, -15.3, brick);
    this.addBox(2.6, 0.24, 2.2, 8.4, UPPER_Y + 2.75, -15.3, brick);
    this.addBox(2.8, 2.9, 0.3, 8.4, UPPER_Y + 1.4, -16.45, brick);
    this.addBox(0.3, 2.9, 2.4, 9.7, UPPER_Y + 1.4, -15.3, brick);
    buildRampCorridor(8.65, -14.5, -10.0, UPPER_Y, SUB_Y, 1.85);

    // Tunnel B: Tepidarium NE (+15.5, Z=-5.4 -> -9.8) descending Y=0 -> -3.8
    buildRampCorridor(15.5, -5.4, -9.8, UPPER_Y, SUB_Y, 1.85);

    // Subterranean East Connecting Corridor linking Tunnel B (X=15.5) -> Tunnel C (X=8.65) -> Praefurnium (X=6.5) at Z=-9.8, Y=-3.8
    this.addBox(10.5, 0.24, 1.95, 11.4, SUB_Y - 0.12, -9.8, brick);
    this.addBox(10.5, 0.24, 1.95, 11.4, SUB_Y + 2.55, -9.8, brick);
    this.addBox(10.5, 2.7, 0.3, 11.4, SUB_Y + 1.3, -8.8, brick);
    this.addBox(5.2, 2.7, 0.3, 12.0, SUB_Y + 1.3, -10.8, brick); // leaves Tunnel C open at X=8.65
    this.addBox(0.3, 2.7, 2.2, 16.55, SUB_Y + 1.3, -9.8, brick);
  }

  private buildPools(): void {
    const M = this.assets.materials;
    for (const rect of POOLS) {
      const w = rect.maxX - rect.minX;
      const d = rect.maxZ - rect.minZ;
      const cx = (rect.minX + rect.maxX) * 0.5;
      const cz = (rect.minZ + rect.maxZ) * 0.5;
      const depth = UPPER_Y - rect.floorY;

      const basinMat = this.assets.makeTiledMaterial(M.poolMarble, Math.max(2, Math.round(w / 2)), Math.max(2, Math.round(d / 2)));
      // Basin floor
      this.addBox(w + 0.3, 0.22, d + 0.3, cx, rect.floorY - 0.11, cz, basinMat, false, true);
      // 4 basin walls
      this.addBox(w + 0.2, depth + 0.16, 0.18, cx, rect.floorY + depth * 0.5, rect.minZ - 0.06, basinMat);
      this.addBox(w + 0.2, depth + 0.16, 0.18, cx, rect.floorY + depth * 0.5, rect.maxZ + 0.06, basinMat);
      this.addBox(0.18, depth + 0.16, d + 0.2, rect.minX - 0.06, rect.floorY + depth * 0.5, cz, basinMat);
      this.addBox(0.18, depth + 0.16, d + 0.2, rect.maxX + 0.06, rect.floorY + depth * 0.5, cz, basinMat);

      // Raised bevelled wet-sheen marble coping rim around the pool perimeter
      const rimH = 0.12;
      const rimW = 0.28;
      this.addBox(w + rimW * 2, rimH, rimW, cx, rimH * 0.5, rect.minZ - rimW * 0.4, M.wetMarble);
      this.addBox(w + rimW * 2, rimH, rimW, cx, rimH * 0.5, rect.maxZ + rimW * 0.4, M.wetMarble);
      this.addBox(rimW, rimH, d, rect.minX - rimW * 0.4, rimH * 0.5, cz, M.wetMarble);
      this.addBox(rimW, rimH, d, rect.maxX + rimW * 0.4, rimH * 0.5, cz, M.wetMarble);

      // Recessed marble steps descending into the pool on stepSide
      for (let s = 0; s < 3; s++) {
        const sy = -0.28 * (s + 1);
        const stepDepth = 0.34;
        if (rect.stepSide === 'south') {
          this.addBox(w * 0.55, 0.28, stepDepth, cx, sy + 0.14, rect.maxZ - stepDepth * (s + 0.5), M.polishedMarble);
        } else if (rect.stepSide === 'east') {
          this.addBox(stepDepth, 0.28, d * 0.55, rect.maxX - stepDepth * (s + 0.5), sy + 0.14, cz, M.polishedMarble);
        } else if (rect.stepSide === 'west') {
          this.addBox(stepDepth, 0.28, d * 0.55, rect.minX + stepDepth * (s + 0.5), sy + 0.14, cz, M.polishedMarble);
        }
      }

      // Custom GLSL Roman water surface
      const waterMat = createRomanWaterMaterial(this.assets.causticsTex);
      waterMat.uniforms.uTempNorm.value = Math.min(1, Math.max(0, (rect.targetTemp - 14) / 34));
      const waterGeo = new THREE.PlaneGeometry(w - 0.04, d - 0.04, 24, 24);
      const waterMesh = new THREE.Mesh(waterGeo, waterMat);
      waterMesh.rotation.x = -Math.PI / 2;
      waterMesh.position.set(cx, rect.waterY, cz);
      this.group.add(waterMesh);

      const poolState: PoolState = {
        id: rect.id,
        roomId: rect.roomId,
        name: rect.name,
        clarity: rect.id === 'impluvium' ? 54 : 92, // Day 1 opens with dusty impluvium to flush!
        bloodLevel: 0,
        temperature: rect.targetTemp,
        valveOpen: rect.id !== 'impluvium',
        valveBroken: false,
      };

      const runtime: PoolRuntime = {
        rect,
        state: poolState,
        waterMesh,
        waterMat,
      };

      // Add Bronze Lion-Head Aqueduct Spouts & Water Arc Jets on hero pools
      if (rect.id === 'impluvium' || rect.id === 'frigidarium') {
        const plinth = new THREE.Mesh(new THREE.BoxGeometry(0.95, 1.25, 0.55), M.travertineFine);
        const spout = this.assets.cloneModel('lion_spout');
        const jetGeo = new THREE.CylinderGeometry(0.045, 0.075, 1.05, 10);
        const jetMat = new THREE.MeshStandardMaterial({
          color: 0xa6e9f2,
          transparent: true,
          opacity: 0.72,
          roughness: 0.1,
        });
        const jet = new THREE.Mesh(jetGeo, jetMat);

        if (rect.id === 'impluvium') {
          plinth.position.set(0, 0.62, 0.35);
          spout.position.set(0, 0.92, 0.63);
          jet.position.set(0, 0.38, 0.96);
          jet.rotation.x = 0.35;
        } else {
          plinth.position.set(-18.85, 0.62, 0);
          plinth.rotation.y = Math.PI / 2;
          spout.position.set(-18.56, 0.92, 0);
          spout.rotation.y = Math.PI / 2;
          jet.position.set(-18.22, 0.38, 0);
          jet.rotation.z = -0.35;
        }
        this.group.add(plinth, spout, jet);
        runtime.waterJet = jet;
      }

      // Aqueduct Bronze Valves for impluvium & frigidarium & tepidarium
      if (rect.id === 'impluvium' || rect.id === 'frigidarium' || rect.id === 'tepidarium') {
        const valve = this.assets.cloneModel('aqueduct_valve');
        if (rect.id === 'impluvium') {
          valve.position.set(2.2, 0.0, 0.2);
        } else if (rect.id === 'frigidarium') {
          valve.position.set(-12.0, 0.0, -3.5);
        } else {
          valve.position.set(12.2, 0.0, 3.2);
          valve.rotation.y = Math.PI;
        }
        this.group.add(valve);
        runtime.valveWheel = valve.getObjectByName('ValveWheel') ?? valve;
        this.interactables.push({
          id: `valve_${rect.id}`,
          kind: 'valve',
          label: `${rect.name} Aqueduct Valve`,
          position: valve.position.clone().add(new THREE.Vector3(0, 0.65, 0)),
          radius: 2.3,
          refId: rect.id,
        });
      }

      this.pools.set(rect.id, runtime);
    }
  }

  private buildDoors(): void {
    for (const spec of DOORS) {
      const doorGroup = new THREE.Group();
      doorGroup.position.set(spec.x, spec.y, spec.z);
      doorGroup.rotation.y = spec.rotY;

      const frame = this.assets.cloneModel('roman_door_frame');
      doorGroup.add(frame);

      // Door leaf pivot at left jamb (-width/2)
      const pivot = new THREE.Group();
      pivot.position.set(-spec.width * 0.49, 0, 0);
      const leaf = this.assets.cloneModel('roman_door_leaf');
      pivot.add(leaf);
      doorGroup.add(pivot);

      let barMesh: THREE.Object3D | undefined;
      if (spec.barrable) {
        barMesh = this.assets.cloneModel('door_bar');
        // Rests vertically leaning beside jamb when unbarred; drops horizontally across brackets when barred!
        barMesh.position.set(1.22, 0.92, 0.34);
        barMesh.rotation.z = Math.PI / 2 - 0.14;
        doorGroup.add(barMesh);
      }

      this.group.add(doorGroup);

      const runtime: DoorRuntime = {
        spec,
        pivot,
        barMesh,
        open: false,
        barred: false,
        angle: 0,
        targetAngle: 0,
      };
      this.doors.set(spec.id, runtime);

      this.interactables.push({
        id: spec.id,
        kind: 'door',
        label: spec.label,
        position: new THREE.Vector3(spec.x, spec.y + 1.3, spec.z),
        radius: 2.4,
        refId: spec.id,
      });

      if (spec.barrable) {
        // Exterior (Atrium-side, Z = -4.55) Door Bar Latch!
        this.interactables.push({
          id: `${spec.id}_bar`,
          kind: 'door_bar',
          label: 'Caldarium Exterior Timber Bar',
          position: new THREE.Vector3(spec.x + 0.95, spec.y + 1.25, spec.z + 0.48),
          radius: 2.2,
          refId: spec.id,
        });
      }
    }
  }

  private buildArchitectureAndProps(): void {
    // 1. Fluted Corinthian Columns (.glb)
    for (const [cx, cz] of COLUMN_POSITIONS) {
      const col = this.assets.cloneModel('column_corinthian');
      col.position.set(cx, UPPER_Y, cz);
      this.group.add(col);
      this.colliders.push({ x: cx, z: cz, r: 0.44, yMin: -0.5, yMax: 5.5 });
    }

    // 2. Monumental Arched Colonnade Portals between Atrium <-> Frigidarium & Atrium <-> Tepidarium
    const archWest = this.assets.cloneModel('arch_colonnade');
    archWest.position.set(-9.0, UPPER_Y, 0);
    archWest.rotation.y = Math.PI / 2;
    archWest.scale.set(1.04, 1.0, 1.2);
    this.group.add(archWest);

    const archEast = this.assets.cloneModel('arch_colonnade');
    archEast.position.set(9.0, UPPER_Y, 0);
    archEast.rotation.y = Math.PI / 2;
    archEast.scale.set(1.04, 1.0, 1.2);
    this.group.add(archEast);

    // 3. Carved Alcove Niches + Sculpted Classical Marble Statues (.glb)
    const statueAlcoves: Array<{ x: number; z: number; rotY: number; bust?: boolean }> = [
      { x: -15.0, z: -4.45, rotY: 0 },
      { x: -15.0, z: 4.45, rotY: Math.PI },
      { x: -20.42, z: 0.0, rotY: Math.PI / 2 },
      { x: 20.42, z: 0.0, rotY: -Math.PI / 2 },
      { x: -5.2, z: -16.92, rotY: 0, bust: true },
      { x: 5.2, z: -16.92, rotY: 0, bust: true },
    ];
    for (const al of statueAlcoves) {
      const niche = this.assets.cloneModel('alcove_niche');
      niche.position.set(al.x, UPPER_Y, al.z);
      niche.rotation.y = al.rotY;
      this.group.add(niche);

      const statue = this.assets.cloneModel(al.bust ? 'bust_imperial' : 'statue_classical');
      statue.position.set(al.x, UPPER_Y + 0.96, al.z);
      statue.rotation.y = al.rotY;
      statue.scale.setScalar(al.bust ? 0.68 : 0.72);
      this.group.add(statue);
    }

    // Imperial Bust on Gaius's Atrium Dais
    const daisBust = this.assets.cloneModel('bust_imperial');
    daisBust.position.set(8.0, GAIUS_DAIS.topY, -4.0);
    daisBust.rotation.y = -Math.PI * 0.75;
    this.group.add(daisBust);

    // Gaius's Lectern desk
    const desk = this.assets.cloneModel('linen_stand');
    desk.position.set(5.6, GAIUS_DAIS.topY, -2.5);
    desk.rotation.y = Math.PI / 2;
    for (let i = 0; i < 3; i++) {
      const t = desk.getObjectByName(`TowelStack_${i}`);
      if (t) t.visible = false;
    }
    this.group.add(desk);
    const ledgerScroll = this.assets.cloneModel('contract_scroll');
    ledgerScroll.position.set(5.6, GAIUS_DAIS.topY + 0.98, -2.5);
    this.group.add(ledgerScroll);
    this.colliders.push({ x: 5.6, z: -2.5, r: 0.6, yMin: 0, yMax: 2.0 });

    // 4. Apodyterium Wooden Cubby Racks (3 racks x 6 lootable cubbies!)
    let slotCounter = 0;
    for (const rackSpec of CUBBY_RACKS) {
      const rack = this.assets.cloneModel('cubby_rack');
      rack.position.set(rackSpec.x, UPPER_Y, rackSpec.z);
      rack.rotation.y = rackSpec.rotY;
      this.group.add(rack);
      this.colliders.push({ x: rackSpec.x, z: rackSpec.z, r: 0.65, yMin: -0.5, yMax: 2.5 });

      for (let s = 0; s < 2; s++) {
        const purseNode = rack.getObjectByName(`LootPurse_${s}`) ?? undefined;
        if (purseNode) purseNode.visible = false;
        const cId = `cubby_${rackSpec.index}_${s}`;
        const worldPos = new THREE.Vector3(rackSpec.x + 0.45, 1.05, rackSpec.z + (s === 0 ? -0.45 : 0.45));
        const state: CubbySlotState = {
          id: cId,
          rackIndex: rackSpec.index,
          slotIndex: slotCounter++,
          ownerNpcId: null,
          hasLoot: false,
          lootValue: 0,
          looted: false,
        };
        this.cubbies.push({ state, purseNode, worldPos });
        this.interactables.push({
          id: cId,
          kind: 'cubby',
          label: `Changing Cubby #${slotCounter}`,
          position: worldPos,
          radius: 2.1,
          refId: cId,
        });
      }
      // Hide decorative purses 2..5 unless populated
      for (let s = 2; s < 6; s++) {
        const extra = rack.getObjectByName(`LootPurse_${s}`);
        if (extra) extra.visible = false;
      }
    }

    // 5. Marble Benches across Apodyterium, Frigidarium, Tepidarium, Caldarium
    const benches: Array<[number, number, number]> = [
      [-6.3, 4.4, Math.PI / 2],
      [-6.3, 7.6, Math.PI / 2],
      [-15.0, 3.85, Math.PI],
      [-15.0, -3.85, 0],
      [-6.2, -7.2, Math.PI / 2],
      [6.2, -7.2, -Math.PI / 2],
      [0.0, -15.9, 0],
    ];
    for (const [bx, bz, rot] of benches) {
      const b = this.assets.cloneModel('bench_marble');
      b.position.set(bx, UPPER_Y, bz);
      b.rotation.y = rot;
      this.group.add(b);
      this.colliders.push({ x: bx, z: bz, r: 0.72, yMin: -0.5, yMax: 1.0 });
    }

    // 6. Tepidarium Oil & Strigil Grooming Alcoves (honest grooming OR hemlock poisoning!)
    for (const alc of OIL_ALCOVES) {
      const bench = this.assets.cloneModel('bench_marble');
      bench.position.set(alc.benchX, UPPER_Y, alc.benchZ);
      bench.rotation.y = alc.rotY;
      this.group.add(bench);

      const amphora = this.assets.cloneModel('amphora_oil');
      amphora.position.set(alc.x + 1.15, UPPER_Y, alc.z);
      this.group.add(amphora);
      this.colliders.push({ x: alc.x + 1.15, z: alc.z, r: 0.42, yMin: -0.5, yMax: 1.3 });

      const glow = new THREE.Mesh(
        new THREE.RingGeometry(0.18, 0.28, 16),
        new THREE.MeshBasicMaterial({
          color: 0x38d87a,
          transparent: true,
          opacity: 0.75,
          side: THREE.DoubleSide,
        })
      );
      glow.rotation.x = -Math.PI / 2;
      glow.position.set(alc.x + 1.15, 0.86, alc.z);
      glow.visible = false;
      this.group.add(glow);

      const state: OilAlcoveState = {
        id: alc.id,
        x: alc.x + 1.15,
        z: alc.z,
        poisoned: false,
        poisonedByPlayer: false,
      };
      this.oilAlcoves.push({ state, mesh: amphora, poisonGlow: glow });
      this.interactables.push({
        id: alc.id,
        kind: 'oil_amphora',
        label: 'Bath Oil Amphora',
        position: new THREE.Vector3(alc.x + 1.15, 0.75, alc.z),
        radius: 2.2,
        refId: alc.id,
      });
    }

    // 7. Linen Service Stands (Atrium + Tepidarium) & Atrium Wash Basin
    const atriumStand = this.assets.cloneModel('linen_stand');
    atriumStand.position.set(6.2, UPPER_Y, 4.2);
    atriumStand.rotation.y = -Math.PI / 2;
    this.group.add(atriumStand);
    for (let i = 0; i < 3; i++) {
      const t = atriumStand.getObjectByName(`TowelStack_${i}`);
      if (t) this.atriumLinenStacks.push(t);
    }
    this.colliders.push({ x: 6.2, z: 4.2, r: 0.65, yMin: -0.5, yMax: 1.5 });

    const tepStand = this.assets.cloneModel('linen_stand');
    tepStand.position.set(10.8, UPPER_Y, 3.6);
    tepStand.rotation.y = Math.PI;
    this.group.add(tepStand);
    for (let i = 0; i < 3; i++) {
      const t = tepStand.getObjectByName(`TowelStack_${i}`);
      if (t) this.tepidariumLinenStacks.push(t);
    }
    this.colliders.push({ x: 10.8, z: 3.6, r: 0.65, yMin: -0.5, yMax: 1.5 });

    // Sculpted Classical Roman Marble Labrum (Wash Basin) near Atrium Impluvium for rinsing linens!
    const labrumProfile = [
      new THREE.Vector2(0.01, 0.0),
      new THREE.Vector2(0.32, 0.0),
      new THREE.Vector2(0.32, 0.08),
      new THREE.Vector2(0.24, 0.13),
      new THREE.Vector2(0.14, 0.24),
      new THREE.Vector2(0.17, 0.44),
      new THREE.Vector2(0.13, 0.62),
      new THREE.Vector2(0.38, 0.72),
      new THREE.Vector2(0.49, 0.84),
      new THREE.Vector2(0.51, 0.90),
      new THREE.Vector2(0.45, 0.91),
      new THREE.Vector2(0.42, 0.84),
      new THREE.Vector2(0.24, 0.76),
      new THREE.Vector2(0.01, 0.74),
    ];
    const labrumMesh = new THREE.Mesh(
      new THREE.LatheGeometry(labrumProfile, 24),
      this.assets.materials.polishedMarble
    );
    labrumMesh.position.set(3.55, 0.0, 4.2);
    labrumMesh.receiveShadow = true;
    const labrumRim = new THREE.Mesh(
      new THREE.TorusGeometry(0.47, 0.025, 10, 24),
      this.assets.materials.antiqueBronze
    );
    labrumRim.rotation.x = Math.PI / 2;
    labrumRim.position.set(3.55, 0.90, 4.2);
    const basinWater = new THREE.Mesh(
      new THREE.CircleGeometry(0.42, 20),
      new THREE.MeshStandardMaterial({ color: 0x2c8da0, roughness: 0.14, metalness: 0.12 })
    );
    basinWater.rotation.x = -Math.PI / 2;
    basinWater.position.set(3.55, 0.85, 4.2);
    this.group.add(labrumMesh, labrumRim, basinWater);
    this.colliders.push({ x: 3.55, z: 4.2, r: 0.52, yMin: -0.5, yMax: 1.3 });

    // 8. Pool Skimmer resting visibly beside Atrium colonnade
    const skimmer = this.assets.cloneModel('tool_skimmer');
    skimmer.position.set(-3.75, 0.72, 1.5);
    skimmer.rotation.x = Math.PI * 0.44;
    skimmer.rotation.z = 0.18;
    this.group.add(skimmer);
    this.skimmerWorldMesh = skimmer;

    // 9. Caldarium Bronze Steam Damper Vent (.glb) on North wall
    const damper = this.assets.cloneModel('steam_damper');
    damper.position.set(0.0, 1.65, -17.35);
    this.group.add(damper);
    this.damperLever = damper.getObjectByName('DamperLever') ?? undefined;

    // 10. Iron Ember Braziers & Hanging Bronze Oil Lamps + Dancing HDR Flames + Grounded Contact Shadows!
    for (const [cx, cz] of COLUMN_POSITIONS) {
      this.addContactShadow(cx, UPPER_Y, cz, 0.78, 0.78);
    }
    this.addContactShadow(3.55, UPPER_Y, 4.2, 0.62, 0.62); // Labrum wash basin
    this.addContactShadow(6.2, UPPER_Y, 4.2, 0.95, 0.65);  // Atrium linen stand
    this.addContactShadow(10.8, UPPER_Y, 3.6, 0.95, 0.65); // Tepidarium linen stand
    for (const rack of CUBBY_RACKS) {
      this.addContactShadow(rack.x + 0.18, UPPER_Y, rack.z, 0.62, 1.15);
    }
    for (const alc of OIL_ALCOVES) {
      this.addContactShadow(alc.benchX, UPPER_Y, alc.benchZ, 1.25, 0.58);
      this.addContactShadow(alc.x + 1.15, UPPER_Y, alc.z, 0.44, 0.44);
    }

    const braziers: Array<[number, number]> = [
      [-6.8, -3.2],
      [7.4, 8.8],
      [18.8, 3.6],
      [-5.6, -6.2],
      [5.6, -6.2],
      [0.0, -16.2],
    ];
    for (const [bx, bz] of braziers) {
      const br = this.assets.cloneModel('brazier_iron');
      br.position.set(bx, UPPER_Y, bz);
      this.group.add(br);
      this.addContactShadow(bx, UPPER_Y, bz, 0.56, 0.56);
      this.addFlameBillboard(bx, UPPER_Y + 1.18, bz, 0.34);
      this.colliders.push({ x: bx, z: bz, r: 0.36, yMin: -0.5, yMax: 1.4 });
    }

    // Hanging Roman Bronze Oil Lamps across halls
    const lamps: Array<[number, number, number]> = [
      [-6.5, 5.4, 3.5],
      [6.5, 5.4, 3.5],
      [-15.0, 5.4, 0.0],
      [15.0, 5.4, 0.0],
      [0.0, 5.4, -11.5],
    ];
    for (const [lx, ly, lz] of lamps) {
      this.placeOilLamp(lx, ly, lz, 1.0);
    }

    this.syncLinenVisuals();
  }

  private placeOilLamp(x: number, ceilY: number, z: number, scale = 1.0): void {
    const lamp = this.assets.cloneModel('oil_lamp_hanging');
    lamp.position.set(x, ceilY, z);
    lamp.scale.setScalar(scale);
    this.group.add(lamp);
    // Warm flickering flame halo at hanging lamp oil wick level
    this.addFlameBillboard(x, ceilY - 0.96 * scale, z, 0.24 * scale);
  }

  private buildAtmosphericEffects(): void {
    // 0. Atmospheric Rayleigh/Mie Mediterranean Sky Dome & Drifting Sunbeam Dust Motes!
    this.skyDome = new MediterraneanSkyDome();
    this.group.add(this.skyDome.mesh);

    this.dustMotes = new SunlitDustMotes(150);
    this.group.add(this.dustMotes.points);

    // Subterranean furnace mouth glowing fire tongues
    this.addFlameBillboard(0.0, SUB_Y + 0.92, -14.7, 0.65);

    // 1. Volumetric Clerestory Mediterranean Sun Shafts
    const addShaft = (x: number, y: number, z: number, rTop: number, rBot: number, len: number, rx: number, rz: number) => {
      const mat = createGodRayMaterial();
      const geo = new THREE.CylinderGeometry(rTop, rBot, len, 18, 1, true);
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(x, y, z);
      mesh.rotation.set(rx, 0, rz);
      this.group.add(mesh);
      this.godRayMats.push(mat);
    };

    // Atrium compluvium sunlight shafts slanting down into impluvium
    addShaft(-0.8, 3.0, 3.2, 1.4, 2.5, 7.0, 0.16, -0.24);
    addShaft(1.1, 3.0, 3.6, 1.1, 2.0, 6.8, 0.16, -0.24);
    // Frigidarium cool clerestory sun shaft
    addShaft(-15.2, 3.2, 0.0, 0.9, 1.9, 6.6, 0.08, -0.32);
    // Tepidarium warm golden clerestory shaft
    addShaft(15.2, 3.2, 0.0, 0.95, 1.95, 6.6, -0.1, 0.28);
    // Caldarium dramatic sunlit steam shaft
    addShaft(0.0, 3.1, -11.5, 1.0, 2.2, 6.6, 0.18, -0.15);

    // 2. Dense Rising Steam Fields (Caldarium + light wisps in Tepidarium)
    this.caldariumSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: -6.4, maxX: 6.4, minZ: -16.0, maxZ: -6.8, baseY: 0.15 },
      38,
      3.8,
      [2.6, 4.6]
    );
    this.group.add(this.caldariumSteam.group);

    this.tepidariumSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: 12.6, maxX: 17.6, minZ: -2.0, maxZ: 2.0, baseY: 0.1 },
      10,
      2.2,
      [1.8, 2.8]
    );
    this.group.add(this.tepidariumSteam.group);

    // 3. Subterranean Furnace Rising Ember Sparks
    const sparkCount = 45;
    this.sparkPositions = new Float32Array(sparkCount * 3);
    this.sparkPhases = new Float32Array(sparkCount);
    for (let i = 0; i < sparkCount; i++) {
      this.sparkPhases[i] = Math.random();
    }
    const sparkGeo = new THREE.BufferGeometry();
    sparkGeo.setAttribute('position', new THREE.BufferAttribute(this.sparkPositions, 3));
    const sparkMat = new THREE.PointsMaterial({
      color: 0xff8c28,
      size: 0.09,
      transparent: true,
      opacity: 0.88,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    this.furnaceSparks = new THREE.Points(sparkGeo, sparkMat);
    this.group.add(this.furnaceSparks);
  }

  private registerStaticInteractables(): void {
    this.interactables.push(
      {
        id: 'damper_caldarium',
        kind: 'damper',
        label: 'Caldarium Steam Damper Vent',
        position: new THREE.Vector3(0.0, 1.65, -17.15),
        radius: 2.4,
        refId: 'caldarium',
      },
      {
        id: 'furnace_firebox',
        kind: 'furnace',
        label: 'Hypocaust Furnace Firebox',
        position: new THREE.Vector3(0.0, SUB_Y + 0.95, -14.2),
        radius: 2.8,
        refId: 'furnace',
      },
      {
        id: 'furnace_bellows',
        kind: 'bellows',
        label: 'Furnace Draft Bellows',
        position: new THREE.Vector3(1.55, SUB_Y + 0.9, -14.5),
        radius: 2.3,
        refId: 'bellows',
      },
      {
        id: 'praefurnium_woodpile',
        kind: 'woodpile',
        label: 'Oak Firewood Stack',
        position: new THREE.Vector3(-4.6, SUB_Y + 0.5, -13.4),
        radius: 2.4,
        refId: 'woodpile',
      },
      {
        id: 'linen_stand_atrium',
        kind: 'linen_stand',
        label: 'Atrium Linen Service Stand',
        position: new THREE.Vector3(6.0, 0.9, 4.2),
        radius: 2.3,
        refId: 'atrium',
      },
      {
        id: 'linen_stand_tepidarium',
        kind: 'linen_stand',
        label: 'Tepidarium Linen Stand',
        position: new THREE.Vector3(10.8, 0.9, 3.6),
        radius: 2.3,
        refId: 'tepidarium',
      },
      {
        id: 'atrium_wash_basin',
        kind: 'wash_basin',
        label: 'Linen Rinse Basin',
        position: new THREE.Vector3(3.55, 0.85, 4.2),
        radius: 2.2,
        refId: 'wash_basin',
      },
      {
        id: 'atrium_skimmer_rack',
        kind: 'skimmer_rack',
        label: 'Bronze Pool Skimmer',
        position: new THREE.Vector3(-3.75, 0.9, 1.5),
        radius: 2.2,
        refId: 'skimmer',
      },
      {
        id: 'praefurnium_contracts',
        kind: 'contract_table',
        label: 'Wax-Sealed Roman Contract',
        position: new THREE.Vector3(4.45, SUB_Y + 1.0, -11.2),
        radius: 2.3,
        refId: 'contract',
      },
      {
        id: 'praefurnium_hemlock',
        kind: 'hemlock_stash',
        label: 'Hidden Hemlock Apothecary Phial',
        position: new THREE.Vector3(4.52, SUB_Y + 1.0, -11.7),
        radius: 2.1,
        refId: 'hemlock',
      }
    );

    // Pool skimming interactables at center of each pool
    for (const p of POOLS) {
      this.interactables.push({
        id: `pool_${p.id}`,
        kind: 'pool',
        label: p.name,
        position: new THREE.Vector3((p.minX + p.maxX) * 0.5, 0.0, (p.minZ + p.maxZ) * 0.5),
        radius: Math.max(p.maxX - p.minX, p.maxZ - p.minZ) * 0.62 + 1.2,
        refId: p.id,
      });
    }
  }

  public syncLinenVisuals(): void {
    this.atriumLinenStacks.forEach((n, idx) => {
      n.visible = idx < Math.min(3, this.cleanLinenStock);
    });
    this.tepidariumLinenStacks.forEach((n, idx) => {
      n.visible = idx + 3 < this.cleanLinenStock;
    });
  }

  public spawnBloodStain(x: number, y: number, z: number, roomId: RoomId, size = 1.15): BloodStain {
    const id = `blood_${Date.now()}_${Math.floor(Math.random() * 9999)}`;
    const mat = new THREE.MeshBasicMaterial({
      map: this.assets.bloodDecalTex,
      transparent: true,
      opacity: 0.92,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
    });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(size, size), mat);
    mesh.rotation.x = -Math.PI / 2;
    mesh.rotation.z = Math.random() * Math.PI * 2;
    mesh.position.set(x, y + 0.015, z);
    this.group.add(mesh);

    const data: BloodStain = { id, x, y, z, roomId, size, cleanProgress: 0 };
    this.bloodStains.push({ data, mesh });
    this.interactables.push({
      id,
      kind: 'blood',
      label: 'Bloodstain on Marble',
      position: new THREE.Vector3(x, y + 0.1, z),
      radius: 2.0,
      refId: id,
    });
    return data;
  }

  public scrubBloodStain(id: string, deltaProgress: number): boolean {
    const idx = this.bloodStains.findIndex((b) => b.data.id === id);
    if (idx < 0) return false;
    const entry = this.bloodStains[idx];
    entry.data.cleanProgress = Math.min(1, entry.data.cleanProgress + deltaProgress);
    const remain = 1 - entry.data.cleanProgress;
    entry.mesh.scale.setScalar(0.35 + remain * 0.65);
    (entry.mesh.material as THREE.MeshBasicMaterial).opacity = remain * 0.92;
    if (entry.data.cleanProgress >= 1) {
      this.group.remove(entry.mesh);
      entry.mesh.geometry.dispose();
      (entry.mesh.material as THREE.Material).dispose();
      this.bloodStains.splice(idx, 1);
      const iIdx = this.interactables.findIndex((i) => i.id === id);
      if (iIdx >= 0) this.interactables.splice(iIdx, 1);
      return true;
    }
    return false;
  }

  public clearAllBloodStains(): void {
    for (const b of this.bloodStains) {
      this.group.remove(b.mesh);
      b.mesh.geometry.dispose();
      (b.mesh.material as THREE.Material).dispose();
    }
    this.bloodStains = [];
    this.interactables = this.interactables.filter((i) => i.kind !== 'blood');
  }

  public setDoorOpen(id: string, open: boolean): boolean {
    const d = this.doors.get(id);
    if (!d) return false;
    if (d.barred && open) return false;
    d.open = open;
    d.targetAngle = open ? Math.PI * 0.56 : 0;
    return true;
  }

  public setDoorBarred(id: string, barred: boolean): boolean {
    const d = this.doors.get(id);
    if (!d || !d.spec.barrable) return false;
    if (barred) {
      d.open = false;
      d.targetAngle = 0;
    }
    d.barred = barred;
    if (d.barMesh) {
      if (barred) {
        d.barMesh.position.set(0, 1.28, 0.31);
        d.barMesh.rotation.set(0, 0, 0);
      } else {
        d.barMesh.position.set(1.22, 0.92, 0.31);
        d.barMesh.rotation.set(0, 0, Math.PI / 2 - 0.14);
      }
    }
    return true;
  }

  public isDoorBlocking(x: number, z: number, nextX: number, nextZ: number, y: number): boolean {
    if (y < -1.0) return false;
    for (const d of this.doors.values()) {
      if (d.open && d.angle > 0.65) continue;
      if (d.spec.isEntranceGate) continue;
      const sx = d.spec.x;
      const sz = d.spec.z;
      const halfW = d.spec.width * 0.55;
      if (Math.abs(d.spec.rotY) < 0.2) {
        // Door lies along X at z = sz
        const crossesZ = (z - sz) * (nextZ - sz) <= 0 || Math.abs(nextZ - sz) < 0.34;
        if (crossesZ && Math.abs(nextX - sx) < halfW) return true;
      } else {
        // Door lies along Z at x = sx
        const crossesX = (x - sx) * (nextX - sx) <= 0 || Math.abs(nextX - sx) < 0.34;
        if (crossesX && Math.abs(nextZ - sz) < halfW) return true;
      }
    }
    return false;
  }

  public update(
    dt: number,
    time: number,
    furnaceHeat: number, // 0..1
    dayProgress: number, // 0 (Dawn) .. 1 (Dusk)
    phase: DayPhase,
    quality: GraphicsQuality
  ): void {
    // 1. Smooth door animations
    for (const d of this.doors.values()) {
      d.angle += (d.targetAngle - d.angle) * Math.min(1, dt * 7.5);
      d.pivot.rotation.y = d.angle;
    }

    // 2. Steam Damper lever & Furnace firebox / bellows animations
    if (this.damperLever) {
      const targetRot = this.damperClosed ? -1.05 : 0.15;
      this.damperLever.rotation.z += (targetRot - this.damperLever.rotation.z) * Math.min(1, dt * 8);
    }
    if (this.fireboxDoor) {
      this.fireboxOpenAnim = Math.max(0, this.fireboxOpenAnim - dt * 1.4);
      const target = this.fireboxOpenAnim > 0 ? -1.45 : 0;
      this.fireboxDoor.rotation.y += (target - this.fireboxDoor.rotation.y) * Math.min(1, dt * 8);
    }
    if (this.bellowsTop) {
      this.bellowsPumpAnim = Math.max(0, this.bellowsPumpAnim - dt * 2.4);
      this.bellowsTop.rotation.x = Math.sin(this.bellowsPumpAnim * Math.PI) * 0.32;
    }

    // 3. Water shaders, valve spins & fountain jets
    const sunColor = this.sunLight.color;
    for (const pr of this.pools.values()) {
      pr.waterMat.uniforms.uTime.value = time;
      pr.waterMat.uniforms.uClarity.value = pr.state.clarity / 100;
      pr.waterMat.uniforms.uBlood.value = pr.state.bloodLevel / 100;
      pr.waterMat.uniforms.uSunColor.value.copy(sunColor);
      if (pr.valveWheel && pr.state.valveOpen && !pr.state.valveBroken) {
        pr.valveWheel.rotation.z += dt * 0.45;
      }
      if (pr.waterJet) {
        pr.waterJet.visible = pr.state.valveOpen && !pr.state.valveBroken;
        if (pr.waterJet.visible) {
          pr.waterJet.scale.x = 0.92 + Math.sin(time * 18) * 0.08;
          pr.waterJet.scale.z = 0.92 + Math.cos(time * 16) * 0.08;
        }
      }
    }

    // 4. Sunlight diurnal shift across Dawn -> Noon -> Dusk + Sky Dome + Dust Motes + Flames!
    const sunArc = phase === 'dawn' ? 0.14 : phase === 'dusk' ? 0.92 : 0.18 + dayProgress * 0.72;
    const elev = Math.sin(sunArc * Math.PI) * 20 + 7;
    const sunX = Math.cos(sunArc * Math.PI) * 18;
    this.sunLight.position.set(sunX, elev, 11);

    this.flameMat.uniforms.uTime.value = time;
    this.skyDome.update(time, this.sunLight.position, sunArc);
    this.dustMotes.update(time, quality !== 'low');
    for (const pr of this.pools.values()) {
      pr.waterMat.uniforms.uSkyColor.value.copy(this.skyDome.material.uniforms.uZenithColor.value);
    }

    if (sunArc < 0.25) {
      // Golden Mediterranean Dawn
      this.sunLight.color.setRGB(1.0, 0.84, 0.58);
      this.sunLight.intensity = 1.75;
      this.hemiLight.intensity = 0.32;
    } else if (sunArc < 0.72) {
      // Crisp High Imperial Mediterranean Sun
      this.sunLight.color.setRGB(1.0, 0.94, 0.82);
      this.sunLight.intensity = 2.05;
      this.hemiLight.intensity = 0.38;
    } else {
      // Crimson Dusk transitioning to flickering oil-lamp sanctuary
      const duskT = Math.min(1, (sunArc - 0.72) / 0.28);
      this.sunLight.color.setRGB(1.0, 0.62 - duskT * 0.22, 0.40 - duskT * 0.16);
      this.sunLight.intensity = 1.45 - duskT * 0.95;
      this.hemiLight.intensity = 0.30 - duskT * 0.16;
    }

    const rayOp = quality === 'low' ? 0.0 : (phase === 'dusk' ? 0.03 : 0.065) * (quality === 'medium' ? 0.78 : 1.0);
    for (const gm of this.godRayMats) {
      gm.uniforms.uTime.value = time;
      gm.uniforms.uColor.value.copy(this.sunLight.color);
      gm.uniforms.uOpacity.value = rayOp;
    }

    // 5. Flickering furnace & brazier/oil-lamp embers
    const duskBoost = phase === 'dusk' ? 1.45 : 1.0;
    const flicker = 0.86 + Math.sin(time * 13.7) * 0.08 + Math.cos(time * 23.1) * 0.06;
    this.furnaceLight.intensity = (2.2 + furnaceHeat * 18.0) * flicker;
    this.assets.materials.emberGlow.emissiveIntensity = 0.6 + furnaceHeat * 4.2 * flicker;

    for (const el of this.emberLights) {
      el.light.intensity = el.baseIntensity * duskBoost * (0.9 + Math.sin(time * 7.5 + el.phase) * 0.1);
    }

    // 6. Steam plumes & furnace sparks
    const qScale = quality === 'high' ? 1.0 : quality === 'medium' ? 0.65 : 0.35;
    this.caldariumSteam.update(dt, this.climates.caldarium.steamDensity, time, qScale);
    this.tepidariumSteam.update(dt, this.climates.tepidarium.steamDensity, time, qScale);

    // Update rising furnace sparks
    const posAttr = this.furnaceSparks.geometry.getAttribute('position') as THREE.BufferAttribute;
    for (let i = 0; i < this.sparkPhases.length; i++) {
      this.sparkPhases[i] = (this.sparkPhases[i] + dt * (0.35 + furnaceHeat * 0.85)) % 1.0;
      const p = this.sparkPhases[i];
      this.sparkPositions[i * 3] = Math.sin(time * 2.1 + i * 3.7) * 0.42;
      this.sparkPositions[i * 3 + 1] = SUB_Y + 0.55 + p * 1.65;
      this.sparkPositions[i * 3 + 2] = -14.8 + Math.cos(time * 1.9 + i * 2.3) * 0.35 + p * 0.55;
    }
    posAttr.needsUpdate = true;
    this.furnaceSparks.visible = furnaceHeat > 0.1;

    // 7. Poisoned amphora subtle emerald indicator
    for (const alc of this.oilAlcoves) {
      alc.poisonGlow.visible = alc.state.poisoned;
      if (alc.state.poisoned) {
        const s = 0.92 + Math.sin(time * 4.2) * 0.12;
        alc.poisonGlow.scale.setScalar(s);
      }
    }
  }
}
