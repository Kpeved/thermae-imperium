import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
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
import { createSoftParticleTexture, MediterraneanSkyDome, SunlitDustMotes } from './environment';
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

interface BatchBucket {
  mat: THREE.Material;
  castShadow: boolean;
  receiveShadow: boolean;
  geos: THREE.BufferGeometry[];
}

/**
 * Merges dozens of static architectural boxes/planes sharing the same material & shadow flags
 * into a single WebGL draw call, cutting total scene draw calls by ~75% without changing visuals.
 */
class StaticBatcher {
  private buckets = new Map<string, BatchBucket>();
  private tmpMat = new THREE.Matrix4();
  private tmpPos = new THREE.Vector3();
  private tmpQuat = new THREE.Quaternion();
  private tmpEuler = new THREE.Euler();
  private tmpScale = new THREE.Vector3(1, 1, 1);

  public add(
    geo: THREE.BufferGeometry,
    mat: THREE.Material,
    x: number,
    y: number,
    z: number,
    rx = 0,
    ry = 0,
    rz = 0,
    castShadow = false,
    receiveShadow = true
  ): void {
    const key = `${mat.uuid}_${castShadow ? 1 : 0}_${receiveShadow ? 1 : 0}`;
    let bucket = this.buckets.get(key);
    if (!bucket) {
      bucket = { mat, castShadow, receiveShadow, geos: [] };
      this.buckets.set(key, bucket);
    }
    const g = geo.index ? geo.toNonIndexed() : geo.clone();
    geo.dispose();
    // Ensure consistent attribute set (position, normal, uv) for safe merging
    for (const attr of Object.keys(g.attributes)) {
      if (attr !== 'position' && attr !== 'normal' && attr !== 'uv') {
        g.deleteAttribute(attr);
      }
    }
    this.tmpPos.set(x, y, z);
    this.tmpEuler.set(rx, ry, rz);
    this.tmpQuat.setFromEuler(this.tmpEuler);
    this.tmpMat.compose(this.tmpPos, this.tmpQuat, this.tmpScale);
    g.applyMatrix4(this.tmpMat);
    bucket.geos.push(g);
  }

  public flush(target: THREE.Group): void {
    for (const b of this.buckets.values()) {
      if (b.geos.length === 0) continue;
      const merged = mergeGeometries(b.geos, false);
      for (const g of b.geos) g.dispose();
      if (!merged) continue;
      const mesh = new THREE.Mesh(merged, b.mat);
      mesh.castShadow = b.castShadow;
      mesh.receiveShadow = b.receiveShadow;
      target.add(mesh);
    }
    this.buckets.clear();
  }
}

function makeWorldBoxGeo(
  w: number,
  h: number,
  d: number,
  mat: THREE.Material,
  tileU = 3.2,
  tileV = tileU,
  stretchV = false
): THREE.BoxGeometry {
  const geo = new THREE.BoxGeometry(w, h, d);
  const std = mat as THREE.MeshStandardMaterial;
  const rx = std.map?.repeat.x ?? 1;
  const ry = std.map?.repeat.y ?? 1;
  const uv = geo.getAttribute('uv') as THREE.BufferAttribute;
  // BoxGeometry face order: 0:+X (d,h), 1:-X (d,h), 2:+Y (w,d), 3:-Y (w,d), 4:+Z (w,h), 5:-Z (w,h)
  const faceSpans: Array<[number, number]> = [
    [d, h],
    [d, h],
    [w, d],
    [w, d],
    [w, h],
    [w, h],
  ];
  for (let f = 0; f < 6; f++) {
    const [su, sv] = faceSpans[f];
    const mulU = Math.max(0.25, su / tileU) / rx;
    const mulV = (stretchV ? 1.0 : Math.max(0.25, sv / tileV)) / ry;
    for (let v = 0; v < 4; v++) {
      const idx = f * 4 + v;
      uv.setXY(idx, uv.getX(idx) * mulU, uv.getY(idx) * mulV);
    }
  }
  uv.needsUpdate = true;
  return geo;
}

export class BathhouseWorld {
  public group = new THREE.Group();
  public upperGroup = new THREE.Group();
  public subGroup = new THREE.Group();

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

  // Dramatic Chiaroscuro Lighting & Atmospheric Systems
  public sunLight!: THREE.DirectionalLight;
  public hemiLight!: THREE.HemisphereLight;
  public furnaceLight!: THREE.PointLight;
  private sunDir = new THREE.Vector3(0.42, 0.88, 0.24).normalize();
  private godRayShafts: Array<{ mesh: THREE.Mesh; mat: THREE.ShaderMaterial; topPos: THREE.Vector3; len: number }> = [];
  private flameMat!: THREE.ShaderMaterial;
  private skyDome!: MediterraneanSkyDome;
  private dustMotes!: SunlitDustMotes;
  private contactShadowMat!: THREE.MeshBasicMaterial;
  private caldariumSteam!: SteamField;
  private tepidariumSteam!: SteamField;
  private furnaceSparks!: THREE.Points;
  private sparkPositions!: Float32Array;
  private sparkPhases!: Float32Array;

  public colliders: Array<{ x: number; z: number; r: number; yMin: number; yMax: number }> = [];

  private assets: AssetBank;
  private upperBatch = new StaticBatcher();
  private subBatch = new StaticBatcher();
  private tmpVecA = new THREE.Vector3();
  private tmpVecB = new THREE.Vector3();
  private tmpUp = new THREE.Vector3(0, 1, 0);

  constructor(assets: AssetBank) {
    this.assets = assets;
    this.group.add(this.upperGroup);
    this.group.add(this.subGroup);

    this.flameMat = createFlameMaterial();
    this.contactShadowMat = new THREE.MeshBasicMaterial({
      map: this.assets.contactShadowTex,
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

    // Flush merged static geometry batches into upperGroup & subGroup (~450 -> ~110 draw calls!)
    this.upperBatch.flush(this.upperGroup);
    this.subBatch.flush(this.subGroup);

    this.registerStaticInteractables();
    this.setActiveLevel('atrium');
  }

  private buildLighting(): void {
    // Deep cool Mediterranean shadow hemisphere so shadowed colonnades & vaults have sculptural relief!
    this.hemiLight = new THREE.HemisphereLight(0x88b4e8, 0x3b281c, 0.22);
    this.group.add(this.hemiLight);

    // Blazing warm Mediterranean sun with tight player-following 2048x2048 shadow frustum (~1.3cm texel precision!)
    this.sunLight = new THREE.DirectionalLight(0xffdf9e, 3.6);
    this.sunLight.position.set(12, 24, 8);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(2048, 2048);
    this.sunLight.shadow.camera.near = 1;
    this.sunLight.shadow.camera.far = 48;
    this.sunLight.shadow.camera.left = -13.5;
    this.sunLight.shadow.camera.right = 13.5;
    this.sunLight.shadow.camera.top = 13.5;
    this.sunLight.shadow.camera.bottom = -13.5;
    this.sunLight.shadow.bias = -0.00035;
    this.sunLight.shadow.normalBias = 0.028;
    this.sunLight.shadow.radius = 2.6;
    this.group.add(this.sunLight);
    this.group.add(this.sunLight.target);

    // Subterranean shadow-casting roaring furnace firebox light (ONLY active when underground!)
    this.furnaceLight = new THREE.PointLight(0xff5e14, 34.0, 22, 1.4);
    this.furnaceLight.position.set(0, SUB_Y + 1.15, -13.85);
    this.furnaceLight.castShadow = true;
    this.furnaceLight.shadow.mapSize.set(512, 512);
    this.furnaceLight.shadow.camera.near = 0.3;
    this.furnaceLight.shadow.camera.far = 20;
    this.furnaceLight.shadow.bias = -0.002;
    this.furnaceLight.shadow.normalBias = 0.035;
    this.furnaceLight.visible = false;
    this.subGroup.add(this.furnaceLight);
  }

  /**
   * Level visibility culling + dynamic light toggling:
   * Upstairs skips subterranean brick/furnace shadow map; Praefurnium skips sunlit marble halls & sun shadow map!
   */
  public setActiveLevel(roomId: RoomId): void {
    const inPraefurnium = roomId === 'praefurnium';
    const inTunnel = roomId === 'tunnel';
    const anyServiceDoorOpen =
      (this.doors.get('door_staff_a')?.angle ?? 0) > 0.05 ||
      (this.doors.get('door_staff_b')?.angle ?? 0) > 0.05 ||
      (this.doors.get('door_caldarium_furnace')?.angle ?? 0) > 0.05;

    this.upperGroup.visible = !inPraefurnium;
    this.subGroup.visible = inPraefurnium || inTunnel || anyServiceDoorOpen;

    this.sunLight.visible = !inPraefurnium;
    this.furnaceLight.visible = inPraefurnium || inTunnel;
  }

  /**
   * Snaps the tight 27m x 27m sun shadow frustum around the player to exact shadow-map texel steps
   * so fluted columns, arches, statues, skylight bronze bars, and Romans cast razor-sharp, jitter-free shadows!
   */
  public updateSunShadowFocus(focusPos: THREE.Vector3): void {
    const mapW = this.sunLight.shadow.mapSize.x || 2048;
    const frustumSpan = 27.0;
    const texelSize = frustumSpan / mapW;
    const sx = Math.round(focusPos.x / texelSize) * texelSize;
    const sz = Math.round(focusPos.z / texelSize) * texelSize;
    this.sunLight.target.position.set(sx, 0, sz);
    this.sunLight.position.set(
      sx + this.sunDir.x * 24,
      this.sunDir.y * 24,
      sz + this.sunDir.z * 24
    );
    this.sunLight.target.updateMatrixWorld();
  }

  private addUpperBox(
    w: number,
    h: number,
    d: number,
    x: number,
    y: number,
    z: number,
    mat: THREE.Material,
    castShadow = false,
    receiveShadow = true,
    tileU = 3.2,
    tileV = tileU,
    stretchV = false,
    rx = 0,
    ry = 0,
    rz = 0
  ): void {
    const geo = makeWorldBoxGeo(w, h, d, mat, tileU, tileV, stretchV);
    this.upperBatch.add(geo, mat, x, y, z, rx, ry, rz, castShadow, receiveShadow);
  }

  private addSubBox(
    w: number,
    h: number,
    d: number,
    x: number,
    y: number,
    z: number,
    mat: THREE.Material,
    castShadow = false,
    receiveShadow = true,
    tileU = 3.0,
    tileV = tileU,
    rx = 0,
    ry = 0,
    rz = 0
  ): void {
    const geo = makeWorldBoxGeo(w, h, d, mat, tileU, tileV, false);
    this.subBatch.add(geo, mat, x, y, z, rx, ry, rz, castShadow, receiveShadow);
  }

  private addFloorDeckWithCutout(
    minX: number,
    maxX: number,
    minZ: number,
    maxZ: number,
    cutouts: Array<{ minX: number; maxX: number; minZ: number; maxZ: number }>,
    y: number,
    mat: THREE.Material,
    castShadow = false,
    tileMeters = 4.0
  ): void {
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
        this.addUpperBox(w, 0.24, d, cx, y - 0.12, cz, mat, castShadow, true, tileMeters, tileMeters);
      }
    }
  }

  /**
   * Monumental coffered Roman barrel vault that blocks sunlight everywhere EXCEPT through a real
   * framed bronze-lattice clerestory skylight bay, carving crisp diagonal sunbeams into each chamber!
   */
  private addBarrelVault(
    cx: number,
    cz: number,
    spanWidth: number,
    length: number,
    springY: number,
    axis: 'x' | 'z',
    mat: THREE.MeshStandardMaterial,
    ribMat: THREE.MeshStandardMaterial,
    skylightOffsetAlongAxis = 0,
    skylightLen = 3.2,
    openThetaStart = Math.PI * 0.28,
    openThetaEnd = Math.PI * 0.62
  ): void {
    const radius = spanWidth * 0.5;
    const vaultMat = this.assets.makeTiledMaterial(
      mat,
      Math.max(2, Math.round(spanWidth / 3)),
      Math.max(2, Math.round(length / 3))
    );
    vaultMat.side = THREE.BackSide;
    vaultMat.shadowSide = THREE.DoubleSide;

    const addShell = (segLen: number, axisOffset: number, tStart: number, tLen: number) => {
      if (segLen <= 0.1 || tLen <= 0.02) return;
      const radialSegs = Math.max(6, Math.round((tLen / Math.PI) * 24));
      const geo = new THREE.CylinderGeometry(radius, radius, segLen, radialSegs, 1, true, tStart, tLen);
      const mesh = new THREE.Mesh(geo, vaultMat);
      if (axis === 'z') {
        mesh.rotation.x = Math.PI / 2;
        mesh.rotation.y = Math.PI / 2;
        mesh.position.set(cx, springY, cz + axisOffset);
      } else {
        mesh.rotation.z = Math.PI / 2;
        mesh.position.set(cx + axisOffset, springY, cz);
      }
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      this.upperGroup.add(mesh);
    };

    // Split along axis around the open clerestory skylight bay: [negEnd .. bayMin] [bayMin .. bayMax] [bayMax .. posEnd]
    const halfL = length * 0.5;
    const bayMin = Math.max(-halfL + 1.0, skylightOffsetAlongAxis - skylightLen * 0.5);
    const bayMax = Math.min(halfL - 1.0, skylightOffsetAlongAxis + skylightLen * 0.5);
    const negLen = bayMin - -halfL;
    const posLen = halfL - bayMax;
    const actualBayLen = bayMax - bayMin;
    const actualBayCenter = (bayMin + bayMax) * 0.5;

    // 1. Solid coffered vault end-bays
    addShell(negLen, -halfL + negLen * 0.5, 0, Math.PI);
    addShell(posLen, bayMax + posLen * 0.5, 0, Math.PI);

    // 2. Haunches flanking the open clerestory skylight crown
    addShell(actualBayLen, actualBayCenter, 0, openThetaStart);
    addShell(actualBayLen, actualBayCenter, openThetaEnd, Math.PI - openThetaEnd);

    // 3. Sculpted travertine transverse vault ribs framing the skylight bay + vault rhythm
    const ribOffsets = [-halfL + 0.15, bayMin, bayMax, halfL - 0.15];
    for (const offset of ribOffsets) {
      const ribGeo = new THREE.TorusGeometry(radius - 0.08, 0.15, 10, 24, Math.PI);
      const rib = new THREE.Mesh(ribGeo, ribMat);
      if (axis === 'z') {
        rib.position.set(cx, springY, cz + offset);
      } else {
        rib.rotation.y = Math.PI / 2;
        rib.position.set(cx + offset, springY, cz);
      }
      rib.castShadow = true;
      rib.receiveShadow = true;
      this.upperGroup.add(rib);
    }

    // 4. Bronze transennae lattice bars spanning the clerestory skylight (casts realistic architectural shadow bars!)
    const bronze = this.assets.materials.antiqueBronze;
    for (const tFrac of [0.33, 0.67]) {
      const theta = openThetaStart + (openThetaEnd - openThetaStart) * tFrac;
      const archR = radius - 0.08;
      const barY = springY + Math.sin(theta) * archR;
      const barAcross = Math.cos(theta) * archR;
      if (axis === 'x') {
        this.addUpperBox(actualBayLen + 0.1, 0.08, 0.08, cx + actualBayCenter, barY, cz + barAcross, bronze, true, false, 1, 1);
      } else {
        this.addUpperBox(0.08, 0.08, actualBayLen + 0.1, cx + barAcross, barY, cz + actualBayCenter, bronze, true, false, 1, 1);
      }
    }

    // 5. Tympanum end-wall lunettes (solid double-sided shadow casters so zero stray sunlight leaks in!)
    const lunetteGeo = new THREE.CircleGeometry(radius, 24, 0, Math.PI);
    const lunetteMat = ribMat.clone();
    lunetteMat.onBeforeCompile = ribMat.onBeforeCompile;
    lunetteMat.customProgramCacheKey = ribMat.customProgramCacheKey;
    lunetteMat.side = THREE.DoubleSide;
    lunetteMat.shadowSide = THREE.DoubleSide;
    for (const dir of [-1, 1]) {
      const lun = new THREE.Mesh(lunetteGeo, lunetteMat);
      if (axis === 'z') {
        lun.position.set(cx, springY, cz + dir * (length * 0.5 - 0.05));
      } else {
        lun.rotation.y = Math.PI / 2;
        lun.position.set(cx + dir * (length * 0.5 - 0.05), springY, cz);
      }
      lun.castShadow = true;
      lun.receiveShadow = true;
      this.upperGroup.add(lun);
    }
  }

  private addFrescoWallPanel(x: number, y: number, z: number, w: number, h: number, rotY: number): void {
    // Fresco mural plane batched into ONE draw call
    const plane = new THREE.PlaneGeometry(w, h);
    this.upperBatch.add(plane, this.assets.materials.pompeiiFresco, x, y, z, 0, rotY, 0, false, true);

    // Carved Roman travertine architectural frame around every fresco mural (batched!)
    const trim = this.assets.materials.travertineMolding;
    const border = 0.13;
    const depth = 0.09;
    const cos = Math.cos(rotY);
    const sin = Math.sin(rotY);
    const addLocal = (bw: number, bh: number, bd: number, lx: number, ly: number, lz: number) => {
      const wx = x + lx * cos + lz * sin;
      const wz = z - lx * sin + lz * cos;
      const geo = makeWorldBoxGeo(bw, bh, bd, trim, 2.0, 2.0);
      this.upperBatch.add(geo, trim, wx, y + ly, wz, 0, rotY, 0, false, true);
    };
    addLocal(w + border * 2.2, border, depth, 0, h * 0.5 + border * 0.45, 0.03);
    addLocal(w + border * 2.2, border * 1.15, depth * 1.15, 0, -h * 0.5 - border * 0.5, 0.035);
    addLocal(border, h, depth, -w * 0.5 - border * 0.45, 0, 0.03);
    addLocal(border, h, depth, w * 0.5 + border * 0.45, 0, 0.03);
  }

  private addContactShadow(x: number, y: number, z: number, rx: number, rz = rx): void {
    const geo = new THREE.PlaneGeometry(rx * 2, rz * 2);
    this.upperBatch.add(geo, this.contactShadowMat, x, y + 0.012, z, -Math.PI / 2, 0, 0, false, false);
  }

  private addBaseboard(x: number, z: number, length: number, rotY: number): void {
    // Floor-wall crevice AO is now rendered smoothly inside lightingShader.ts with 0 draw calls!
    const sin = Math.sin(rotY);
    const cos = Math.cos(rotY);
    const wx = x + 0.05 * sin;
    const wz = z + 0.05 * cos;
    this.addUpperBox(length, 0.24, 0.11, wx, UPPER_Y + 0.12, wz, this.assets.materials.travertineMolding, false, true, 2.5, 1.0, false, 0, rotY, 0);
  }

  private addFlameBillboard(x: number, y: number, z: number, scale = 0.26, isSub = false): void {
    const batch = isSub ? this.subBatch : this.upperBatch;
    batch.add(new THREE.PlaneGeometry(scale, scale * 1.45), this.flameMat, x, y, z, 0, 0, 0, false, false);
    batch.add(new THREE.PlaneGeometry(scale, scale * 1.45), this.flameMat, x, y, z, 0, Math.PI / 2, 0, false, false);
  }

  private addFriezeBand(x: number, y: number, z: number, length: number, rotY: number): void {
    this.addUpperBox(
      length,
      0.62,
      0.14,
      x,
      y,
      z,
      this.assets.materials.marbleFrieze,
      false,
      true,
      2.2,
      0.62,
      true,
      0,
      rotY,
      0
    );
  }

  private addWallSegment(x: number, z: number, w: number, h: number, d: number, mat?: THREE.Material): void {
    this.addUpperBox(w, h, d, x, UPPER_Y + h * 0.5, z, mat ?? this.assets.materials.travertine, true, true, 3.2, 2.8);
  }

  private buildUpperRooms(): void {
    const M = this.assets.materials;
    const H = 5.4;

    // ================= 1. GRAND ATRIUM & APODYTERIUM =================
    this.addFloorDeckWithCutout(-9, 9, -5, 11, [POOLS[0]], UPPER_Y, M.opusSectile, false, 4.0);

    // Gaius's Raised Marble Dais (Atrium NE)
    this.addUpperBox(3.8, GAIUS_DAIS.topY, 3.6, 6.7, GAIUS_DAIS.topY * 0.5, -2.8, M.polishedMarble, true, true, 3.0);
    this.addUpperBox(3.9, 0.18, 0.42, 6.7, 0.09, -0.82, M.travertineFine, false, true, 2.0);
    this.addUpperBox(0.42, 0.18, 3.7, 4.62, 0.09, -2.8, M.travertineFine, false, true, 2.0);

    // Atrium Perimeter Walls (all shadow-casting!)
    this.addWallSegment(-5.0, 11.15, 8.2, H, 0.45);
    this.addWallSegment(5.0, 11.15, 8.2, H, 0.45);
    this.addUpperBox(2.2, H - 2.66, 0.45, 0, 2.66 + (H - 2.66) * 0.5, 11.15, M.travertine, true, true, 3.2, 2.8);

    // North wall (Z = -5): Caldarium door at X=0, Staff Door A at X=-8.1
    this.addWallSegment(-4.05, -5.0, 6.45, H, 0.45);
    this.addUpperBox(1.8, H - 2.66, 0.45, 0, 2.66 + (H - 2.66) * 0.5, -5.0, M.travertine, true, true, 3.2, 2.8);
    this.addUpperBox(1.8, H - 2.66, 0.45, -8.1, 2.66 + (H - 2.66) * 0.5, -5.0, M.travertine, true, true, 3.2, 2.8);
    this.addWallSegment(4.95, -5.0, 8.2, H, 0.45);

    // West & East walls with Open Grand Arches to Frigidarium / Tepidarium
    this.addWallSegment(-9.0, -3.3, 0.45, H, 3.4);
    this.addWallSegment(-9.0, 6.3, 0.45, H, 9.4);
    this.addUpperBox(0.45, H - 3.9, 3.4, -9.0, 3.9 + (H - 3.9) * 0.5, 0, M.travertine, true, true, 3.2, 2.8);

    this.addWallSegment(9.0, -3.3, 0.45, H, 3.4);
    this.addWallSegment(9.0, 6.3, 0.45, H, 9.4);
    this.addUpperBox(0.45, H - 3.9, 3.4, 9.0, 3.9 + (H - 3.9) * 0.5, 0, M.travertine, true, true, 3.2, 2.8);

    // SHADOW-CASTING Atrium Coffered Ceiling with genuine open Compluvium Skylight!
    // Blocks sunlight across colonnades so ONLY the open Compluvium pours dramatic Mediterranean sun onto the Impluvium!
    const ceilY = 5.45;
    this.addFloorDeckWithCutout(
      -9.3,
      9.3,
      -5.3,
      11.3,
      [{ minX: -2.8, maxX: 2.8, minZ: 0.6, maxZ: 6.2 }],
      ceilY + 0.25,
      M.cofferedCeiling,
      true,
      4.0
    );
    // Skylight parapet coaming (shadow-casting!)
    this.addUpperBox(6.2, 0.85, 0.35, 0, ceilY + 0.62, 0.45, M.travertineFine, true, true, 2.5);
    this.addUpperBox(6.2, 0.85, 0.35, 0, ceilY + 0.62, 6.35, M.travertineFine, true, true, 2.5);
    this.addUpperBox(0.35, 0.85, 6.2, -2.95, ceilY + 0.62, 3.4, M.travertineFine, true, true, 2.5);
    this.addUpperBox(0.35, 0.85, 6.2, 2.95, ceilY + 0.62, 3.4, M.travertineFine, true, true, 2.5);

    // Pompeii Fresco Panels & Carved Marble Friezes in Atrium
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
    this.addFloorDeckWithCutout(-21, -9, -5, 5, [POOLS[1]], UPPER_Y, M.opusSectile, false, 4.0);
    const neptuneMesh = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 3.1), M.mosaicNeptune);
    neptuneMesh.rotation.x = -Math.PI / 2;
    neptuneMesh.position.set(-10.75, 0.008, 0.0);
    neptuneMesh.receiveShadow = true;
    this.upperGroup.add(neptuneMesh);

    this.addWallSegment(-21.15, 0, 0.45, H, 10.4);
    this.addWallSegment(-15.0, -5.15, 12.4, H, 0.45);
    this.addWallSegment(-15.0, 5.15, 12.4, H, 0.45);
    this.addFriezeBand(-15.0, 4.65, -4.88, 11.8, 0);
    this.addFriezeBand(-15.0, 4.65, 4.88, 11.8, 0);
    this.addFriezeBand(-20.88, 4.65, 0, 9.8, Math.PI / 2);
    // Clerestory skylight offset slightly East (+2.2m) so angled morning/midday sun strikes dead-center on Cold Plunge Pool!
    this.addBarrelVault(-15.0, 0, 10.2, 12.2, 4.9, 'x', M.cofferedCeiling, M.travertineFine, 2.1, 3.4, Math.PI * 0.28, Math.PI * 0.62);

    // ================= 3. TEPIDARIUM (EAST WING) =================
    this.addFloorDeckWithCutout(9, 21, -5, 5, [POOLS[2]], UPPER_Y, M.mosaicGeometric, false, 4.0);
    this.addWallSegment(21.15, 0, 0.45, H, 10.4);
    this.addWallSegment(15.0, 5.15, 12.4, H, 0.45);
    this.addWallSegment(11.85, -5.15, 5.7, H, 0.45);
    this.addWallSegment(18.75, -5.15, 4.9, H, 0.45);
    this.addUpperBox(1.8, H - 2.66, 0.45, 15.5, 2.66 + (H - 2.66) * 0.5, -5.15, M.travertine, true, true, 3.2, 2.8);

    this.addFrescoWallPanel(20.88, 2.25, 0, 6.2, 3.3, -Math.PI / 2);
    this.addFrescoWallPanel(15.2, 2.25, 4.88, 6.2, 3.3, Math.PI);
    this.addFrescoWallPanel(11.8, 2.25, -4.88, 4.6, 3.3, 0);
    this.addFriezeBand(15.0, 4.65, 4.88, 11.8, 0);
    this.addFriezeBand(15.0, 4.65, -4.88, 11.8, 0);
    this.addBarrelVault(15.0, 0, 10.2, 12.2, 4.9, 'x', M.cofferedCeiling, M.travertineFine, 2.1, 3.4, Math.PI * 0.28, Math.PI * 0.62);

    // ================= 4. CALDARIUM (NORTH STEAM WING) =================
    this.addFloorDeckWithCutout(-7.2, 7.2, -17.5, -5.0, [POOLS[3], POOLS[4]], UPPER_Y, M.opusSectile, false, 4.0);
    this.addWallSegment(0, -17.65, 14.8, H, 0.45);
    this.addWallSegment(-7.35, -11.25, 0.45, H, 12.8);
    this.addWallSegment(7.35, -9.75, 0.45, H, 9.5);
    this.addWallSegment(7.35, -16.85, 0.45, H, 1.5);
    this.addUpperBox(0.45, H - 2.66, 1.8, 7.35, 2.66 + (H - 2.66) * 0.5, -15.3, M.travertine, true, true, 3.2, 2.8);

    this.addFrescoWallPanel(-7.08, 2.25, -10.8, 5.4, 3.2, Math.PI / 2);
    this.addFrescoWallPanel(7.08, 2.25, -10.8, 5.4, 3.2, -Math.PI / 2);
    this.addFrescoWallPanel(-4.0, 2.25, -17.38, 4.4, 3.2, 0);
    this.addFrescoWallPanel(4.0, 2.25, -17.38, 4.4, 3.2, 0);
    this.addFriezeBand(0, 4.65, -17.38, 14.2, 0);
    this.addBarrelVault(0, -11.25, 14.6, 12.6, 4.8, 'z', M.cofferedCeiling, M.travertineFine, 1.8, 3.6, Math.PI * 0.24, Math.PI * 0.56);

    // Sealed Future Wing Arches
    this.buildSealedWingArch(8.78, 0, 7.8, -Math.PI / 2, 'PALAESTRA');
    this.buildSealedWingArch(-7.12, 0, -15.2, Math.PI / 2, 'LACONICUM');

    // Carved Marble Baseboards across all 4 sunlit chambers (batched into 1 draw call!)
    this.addBaseboard(-5.0, 10.9, 7.6, Math.PI);
    this.addBaseboard(5.0, 10.9, 7.6, Math.PI);
    this.addBaseboard(-4.0, -4.75, 6.2, 0);
    this.addBaseboard(4.6, -4.75, 7.6, 0);
    this.addBaseboard(-8.75, 6.2, 9.0, Math.PI / 2);
    this.addBaseboard(8.75, 6.2, 9.0, -Math.PI / 2);
    this.addBaseboard(-15.0, -4.9, 11.6, 0);
    this.addBaseboard(-15.0, 4.9, 11.6, Math.PI);
    this.addBaseboard(-20.9, 0.0, 9.6, Math.PI / 2);
    this.addBaseboard(15.0, 4.9, 11.6, Math.PI);
    this.addBaseboard(11.8, -4.9, 5.2, 0);
    this.addBaseboard(18.6, -4.9, 4.4, 0);
    this.addBaseboard(20.9, 0.0, 9.6, -Math.PI / 2);
    this.addBaseboard(0.0, -17.4, 14.2, 0);
    this.addBaseboard(-7.1, -11.25, 12.2, Math.PI / 2);
    this.addBaseboard(7.1, -9.8, 9.2, -Math.PI / 2);

    // Exterior Terracotta Roof Eaves (shadow-casting!) & Mediterranean Cypress silhouettes above Compluvium
    const roofTileMat = new THREE.MeshStandardMaterial({ color: 0x9b4528, roughness: 0.78, metalness: 0.04 });
    const eaveY = 6.35;
    this.addUpperBox(6.8, 0.16, 1.0, 0, eaveY, 0.25, roofTileMat, true, false, 2, 2, false, 0.36, 0, 0);
    this.addUpperBox(6.8, 0.16, 1.0, 0, eaveY, 6.55, roofTileMat, true, false, 2, 2, false, -0.36, 0, 0);
    this.addUpperBox(1.0, 0.16, 6.8, -3.15, eaveY, 3.4, roofTileMat, true, false, 2, 2, false, 0, 0, -0.36);
    this.addUpperBox(1.0, 0.16, 6.8, 3.15, eaveY, 3.4, roofTileMat, true, false, 2, 2, false, 0, 0, 0.36);

    const cypressMat = new THREE.MeshStandardMaterial({ color: 0x264427, roughness: 0.9 });
    const cypressPos: Array<[number, number, number]> = [
      [-6.5, 9.8, -2.5],
      [6.8, 10.5, -1.8],
      [-5.8, 9.2, 9.5],
      [6.4, 10.0, 8.8],
    ];
    for (const [cx, cy, cz] of cypressPos) {
      this.upperBatch.add(new THREE.ConeGeometry(1.1, 6.5, 9), cypressMat, cx, cy, cz, 0, 0, 0, false, false);
    }
  }

  private buildSealedWingArch(x: number, y: number, z: number, rotY: number, title: string): void {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.y = rotY;

    const frame = this.assets.cloneModel('roman_door_frame');
    frame.scale.set(0.95, 0.95, 0.6);
    g.add(frame);

    const slab = new THREE.Mesh(new THREE.BoxGeometry(1.55, 2.55, 0.24), this.assets.materials.travertineFine);
    slab.position.set(0, 1.28, -0.05);
    slab.receiveShadow = true;
    g.add(slab);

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

    this.upperGroup.add(g);
  }

  private buildSubterraneanPraefurnium(): void {
    const M = this.assets.materials;
    const H = 2.55;

    // Floor, ceiling & walls batched cleanly into subGroup!
    this.addSubBox(13.2, 0.24, 8.6, 0, SUB_Y - 0.12, -12.65, M.sootBrick, false, true, 3.0);
    this.addSubBox(13.2, 0.24, 8.6, 0, SUB_Y + H + 0.12, -12.65, M.sootBrick, false, true, 3.0);

    this.addSubBox(13.2, H, 0.45, 0, SUB_Y + H * 0.5, -16.9, M.sootBrick, false, true, 2.8);
    this.addSubBox(13.2, H, 0.45, 0, SUB_Y + H * 0.5, -8.4, M.sootBrick, false, true, 2.8);

    this.addSubBox(0.45, H, 4.4, -6.5, SUB_Y + H * 0.5, -14.7, M.sootBrick, false, true, 2.8);
    this.addSubBox(0.45, H, 2.3, -6.5, SUB_Y + H * 0.5, -9.55, M.sootBrick, false, true, 2.8);
    this.addSubBox(0.45, H, 6.2, 6.5, SUB_Y + H * 0.5, -13.8, M.sootBrick, false, true, 2.8);

    // Low vaulted brick ceiling ribs (shadow-casting for dramatic subterranean ceiling streaks!)
    for (let z = -15.8; z <= -9.5; z += 2.1) {
      this.addSubBox(12.8, 0.28, 0.34, 0, SUB_Y + H - 0.12, z, M.sootBrick, true, true, 2.5);
    }

    // Authentic Roman Hypocaust Pilae Stacks (cast dramatic long shadows from furnaceLight!)
    const pilaeCoords: Array<[number, number]> = [
      [-5.3, -15.8],
      [-3.9, -15.8],
      [3.9, -15.8],
      [5.3, -15.8],
      [-5.3, -9.4],
      [5.3, -13.5],
      [-2.8, -11.4],
      [2.8, -11.4],
    ];
    for (const [px, pz] of pilaeCoords) {
      const pilae = this.assets.cloneModel('hypocaust_pilae');
      pilae.position.set(px, SUB_Y, pz);
      this.subGroup.add(pilae);
      this.colliders.push({ x: px, z: pz, r: 0.48, yMin: SUB_Y - 0.5, yMax: SUB_Y + 2.5 });
    }

    // Hero Hypocaust Furnace (.glb)
    const furnace = this.assets.cloneModel('hypocaust_furnace');
    furnace.position.set(0, SUB_Y, -15.3);
    this.subGroup.add(furnace);
    this.fireboxDoor = furnace.getObjectByName('FireboxDoor') ?? undefined;
    this.bellowsTop = furnace.getObjectByName('BellowsTop') ?? undefined;
    this.colliders.push({ x: 0, z: -15.4, r: 1.35, yMin: SUB_Y - 0.5, yMax: SUB_Y + 2.6 });

    // Woodpile rack stacked with firewood bundles
    for (let i = 0; i < 6; i++) {
      const bundle = this.assets.cloneModel('firewood_bundle');
      const row = Math.floor(i / 3);
      const col = i % 3;
      bundle.position.set(-4.9 + col * 0.42 - row * 0.12, SUB_Y + 0.16 + row * 0.25, -13.4);
      bundle.rotation.y = (i % 2) * 0.18 - 0.08;
      this.subGroup.add(bundle);
    }

    // Underground Contraband & Wax-Sealed Contract Table
    const table = this.assets.cloneModel('linen_stand');
    table.position.set(4.5, SUB_Y, -11.4);
    table.rotation.y = -Math.PI / 2;
    for (let i = 0; i < 3; i++) {
      const t = table.getObjectByName(`TowelStack_${i}`);
      if (t) t.visible = false;
    }
    this.subGroup.add(table);
    this.colliders.push({ x: 4.5, z: -11.4, r: 0.65, yMin: SUB_Y - 0.5, yMax: SUB_Y + 2.0 });

    const scroll = this.assets.cloneModel('contract_scroll');
    scroll.position.set(4.45, SUB_Y + 0.98, -11.2);
    scroll.rotation.y = 0.4;
    this.subGroup.add(scroll);
    this.contractScrollMesh = scroll;

    const hemlockStash = this.assets.cloneModel('tool_hemlock');
    hemlockStash.position.set(4.52, SUB_Y + 0.99, -11.7);
    this.subGroup.add(hemlockStash);

    this.placeOilLamp(4.2, SUB_Y + H, -11.4, 0.72, true);
    this.placeOilLamp(-4.2, SUB_Y + H, -13.2, 0.72, true);
    this.placeOilLamp(-2.5, SUB_Y + H, -10.8, 0.62, true);
    this.placeOilLamp(2.5, SUB_Y + H, -10.8, 0.62, true);
  }

  private buildServiceTunnels(): void {
    const M = this.assets.materials;
    const sconceMat = new THREE.MeshBasicMaterial({ color: 0xffb35c });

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
      const slopeAngle = Math.atan2(dy, dz);
      const midZ = (zStart + zEnd) * 0.5;
      const midY = (yStart + yEnd) * 0.5;

      this.addSubBox(width, 0.24, slopeLen + 0.5, x, midY - 0.12, midZ, M.sootBrick, false, true, 2.4, 2.4, -slopeAngle, 0, 0);
      this.addSubBox(width + 0.3, 0.24, slopeLen + 0.5, x, midY + 2.55, midZ, M.sootBrick, false, true, 2.4, 2.4, -slopeAngle, 0, 0);

      const steps = 14;
      for (let i = 0; i < steps; i++) {
        const t = (i + 0.5) / steps;
        const sz = zStart + dz * t;
        const sy = yStart + dy * t;
        this.addSubBox(width - 0.12, 0.14, horizLen / steps + 0.08, x, sy - 0.05, sz, M.travertineFine, false, true, 1.5);
      }

      const wallH = Math.abs(dy) + 3.0;
      const wallMidY = Math.min(yStart, yEnd) + wallH * 0.5 - 0.2;
      this.addSubBox(0.3, wallH, horizLen + 1.4, x - width * 0.5 - 0.15, wallMidY, midZ, M.sootBrick, false, true, 2.5);
      this.addSubBox(0.3, wallH, horizLen + 1.4, x + width * 0.5 + 0.15, wallMidY, midZ, M.sootBrick, false, true, 2.5);

      this.subBatch.add(new THREE.SphereGeometry(0.11, 8, 8), sconceMat, x, midY + 2.1, midZ, 0, 0, 0, false, false);
    };

    buildRampCorridor(-8.35, -5.4, -11.6, UPPER_Y, SUB_Y, 1.85);
    this.addSubBox(3.4, 0.24, 1.9, -7.7, SUB_Y - 0.12, -11.6, M.sootBrick);
    this.addSubBox(3.4, 0.24, 1.9, -7.7, SUB_Y + 2.55, -11.6, M.sootBrick);
    this.addSubBox(3.4, 2.7, 0.3, -7.7, SUB_Y + 1.3, -12.6, M.sootBrick);
    this.addSubBox(3.4, 2.7, 0.3, -7.7, SUB_Y + 1.3, -10.6, M.sootBrick);
    this.addSubBox(0.3, 2.7, 2.2, -9.35, SUB_Y + 1.3, -11.6, M.sootBrick);

    this.addSubBox(2.6, 0.24, 2.2, 8.4, UPPER_Y - 0.12, -15.3, M.sootBrick);
    this.addSubBox(2.6, 0.24, 2.2, 8.4, UPPER_Y + 2.75, -15.3, M.sootBrick);
    this.addSubBox(2.8, 2.9, 0.3, 8.4, UPPER_Y + 1.4, -16.45, M.sootBrick);
    this.addSubBox(0.3, 2.9, 2.4, 9.7, UPPER_Y + 1.4, -15.3, M.sootBrick);
    buildRampCorridor(8.65, -14.5, -10.0, UPPER_Y, SUB_Y, 1.85);

    buildRampCorridor(15.5, -5.4, -9.8, UPPER_Y, SUB_Y, 1.85);

    this.addSubBox(10.5, 0.24, 1.95, 11.4, SUB_Y - 0.12, -9.8, M.sootBrick);
    this.addSubBox(10.5, 0.24, 1.95, 11.4, SUB_Y + 2.55, -9.8, M.sootBrick);
    this.addSubBox(10.5, 2.7, 0.3, 11.4, SUB_Y + 1.3, -8.8, M.sootBrick);
    this.addSubBox(5.2, 2.7, 0.3, 12.0, SUB_Y + 1.3, -10.8, M.sootBrick);
    this.addSubBox(0.3, 2.7, 2.2, 16.55, SUB_Y + 1.3, -9.8, M.sootBrick);
  }

  private buildPools(): void {
    const M = this.assets.materials;
    for (const rect of POOLS) {
      const w = rect.maxX - rect.minX;
      const d = rect.maxZ - rect.minZ;
      const cx = (rect.minX + rect.maxX) * 0.5;
      const cz = (rect.minZ + rect.maxZ) * 0.5;
      const depth = UPPER_Y - rect.floorY;

      // Basin floor & 4 walls batched into ONE poolMarble draw call!
      this.addUpperBox(w + 0.3, 0.22, d + 0.3, cx, rect.floorY - 0.11, cz, M.poolMarble, false, true, 2.0);
      this.addUpperBox(w + 0.2, depth + 0.16, 0.18, cx, rect.floorY + depth * 0.5, rect.minZ - 0.06, M.poolMarble, false, true, 2.0);
      this.addUpperBox(w + 0.2, depth + 0.16, 0.18, cx, rect.floorY + depth * 0.5, rect.maxZ + 0.06, M.poolMarble, false, true, 2.0);
      this.addUpperBox(0.18, depth + 0.16, d + 0.2, rect.minX - 0.06, rect.floorY + depth * 0.5, cz, M.poolMarble, false, true, 2.0);
      this.addUpperBox(0.18, depth + 0.16, d + 0.2, rect.maxX + 0.06, rect.floorY + depth * 0.5, cz, M.poolMarble, false, true, 2.0);

      // Raised bevelled wet-sheen marble coping rim (batched!)
      const rimH = 0.12;
      const rimW = 0.28;
      this.addUpperBox(w + rimW * 2, rimH, rimW, cx, rimH * 0.5, rect.minZ - rimW * 0.4, M.wetMarble, false, true, 2.0);
      this.addUpperBox(w + rimW * 2, rimH, rimW, cx, rimH * 0.5, rect.maxZ + rimW * 0.4, M.wetMarble, false, true, 2.0);
      this.addUpperBox(rimW, rimH, d, rect.minX - rimW * 0.4, rimH * 0.5, cz, M.wetMarble, false, true, 2.0);
      this.addUpperBox(rimW, rimH, d, rect.maxX + rimW * 0.4, rimH * 0.5, cz, M.wetMarble, false, true, 2.0);

      // Recessed marble steps descending into the pool (batched!)
      for (let s = 0; s < 3; s++) {
        const sy = -0.28 * (s + 1);
        const stepDepth = 0.34;
        if (rect.stepSide === 'south') {
          this.addUpperBox(w * 0.55, 0.28, stepDepth, cx, sy + 0.14, rect.maxZ - stepDepth * (s + 0.5), M.polishedMarble, false, true, 2.0);
        } else if (rect.stepSide === 'east') {
          this.addUpperBox(stepDepth, 0.28, d * 0.55, rect.maxX - stepDepth * (s + 0.5), sy + 0.14, cz, M.polishedMarble, false, true, 2.0);
        } else if (rect.stepSide === 'west') {
          this.addUpperBox(stepDepth, 0.28, d * 0.55, rect.minX + stepDepth * (s + 0.5), sy + 0.14, cz, M.polishedMarble, false, true, 2.0);
        }
      }

      // Custom GLSL Roman water surface
      const waterMat = createRomanWaterMaterial(this.assets.causticsTex);
      waterMat.uniforms.uTempNorm.value = Math.min(1, Math.max(0, (rect.targetTemp - 14) / 34));
      const waterGeo = new THREE.PlaneGeometry(w - 0.04, d - 0.04, 20, 20);
      const waterMesh = new THREE.Mesh(waterGeo, waterMat);
      waterMesh.rotation.x = -Math.PI / 2;
      waterMesh.position.set(cx, rect.waterY, cz);
      this.upperGroup.add(waterMesh);

      const poolState: PoolState = {
        id: rect.id,
        roomId: rect.roomId,
        name: rect.name,
        clarity: rect.id === 'impluvium' ? 54 : 92,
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

      if (rect.id === 'impluvium' || rect.id === 'frigidarium') {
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
          this.addUpperBox(0.95, 1.25, 0.55, 0, 0.62, 0.35, M.travertineFine, true, true, 1.5);
          spout.position.set(0, 0.92, 0.63);
          jet.position.set(0, 0.38, 0.96);
          jet.rotation.x = 0.35;
        } else {
          this.addUpperBox(0.95, 1.25, 0.55, -18.85, 0.62, 0, M.travertineFine, true, true, 1.5, 1.5, false, 0, Math.PI / 2, 0);
          spout.position.set(-18.56, 0.92, 0);
          spout.rotation.y = Math.PI / 2;
          jet.position.set(-18.22, 0.38, 0);
          jet.rotation.z = -0.35;
        }
        this.upperGroup.add(spout, jet);
        runtime.waterJet = jet;
      }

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
        this.upperGroup.add(valve);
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

      const pivot = new THREE.Group();
      pivot.position.set(-spec.width * 0.49, 0, 0);
      const leaf = this.assets.cloneModel('roman_door_leaf');
      pivot.add(leaf);
      doorGroup.add(pivot);

      let barMesh: THREE.Object3D | undefined;
      if (spec.barrable) {
        barMesh = this.assets.cloneModel('door_bar');
        barMesh.position.set(1.22, 0.92, 0.34);
        barMesh.rotation.z = Math.PI / 2 - 0.14;
        doorGroup.add(barMesh);
      }

      this.upperGroup.add(doorGroup);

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
      this.upperGroup.add(col);
      this.colliders.push({ x: cx, z: cz, r: 0.44, yMin: -0.5, yMax: 5.5 });
    }

    // 2. Monumental Arched Colonnade Portals
    const archWest = this.assets.cloneModel('arch_colonnade');
    archWest.position.set(-9.0, UPPER_Y, 0);
    archWest.rotation.y = Math.PI / 2;
    archWest.scale.set(1.04, 1.0, 1.2);
    this.upperGroup.add(archWest);

    const archEast = this.assets.cloneModel('arch_colonnade');
    archEast.position.set(9.0, UPPER_Y, 0);
    archEast.rotation.y = Math.PI / 2;
    archEast.scale.set(1.04, 1.0, 1.2);
    this.upperGroup.add(archEast);

    // 3. Carved Alcove Niches + Sculpted Classical Marble Statues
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
      this.upperGroup.add(niche);

      const statue = this.assets.cloneModel(al.bust ? 'bust_imperial' : 'statue_classical');
      statue.position.set(al.x, UPPER_Y + 0.96, al.z);
      statue.rotation.y = al.rotY;
      statue.scale.setScalar(al.bust ? 0.68 : 0.72);
      this.upperGroup.add(statue);
    }

    // Imperial Bust & Gaius's Lectern on Atrium Dais
    const daisBust = this.assets.cloneModel('bust_imperial');
    daisBust.position.set(8.0, GAIUS_DAIS.topY, -4.0);
    daisBust.rotation.y = -Math.PI * 0.75;
    this.upperGroup.add(daisBust);

    const desk = this.assets.cloneModel('linen_stand');
    desk.position.set(5.6, GAIUS_DAIS.topY, -2.5);
    desk.rotation.y = Math.PI / 2;
    for (let i = 0; i < 3; i++) {
      const t = desk.getObjectByName(`TowelStack_${i}`);
      if (t) t.visible = false;
    }
    this.upperGroup.add(desk);
    const ledgerScroll = this.assets.cloneModel('contract_scroll');
    ledgerScroll.position.set(5.6, GAIUS_DAIS.topY + 0.98, -2.5);
    this.upperGroup.add(ledgerScroll);
    this.colliders.push({ x: 5.6, z: -2.5, r: 0.6, yMin: 0, yMax: 2.0 });

    // 4. Apodyterium Wooden Cubby Racks
    let slotCounter = 0;
    for (const rackSpec of CUBBY_RACKS) {
      const rack = this.assets.cloneModel('cubby_rack');
      rack.position.set(rackSpec.x, UPPER_Y, rackSpec.z);
      rack.rotation.y = rackSpec.rotY;
      this.upperGroup.add(rack);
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
      for (let s = 2; s < 6; s++) {
        const extra = rack.getObjectByName(`LootPurse_${s}`);
        if (extra) extra.visible = false;
      }
    }

    // 5. Marble Benches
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
      this.upperGroup.add(b);
      this.colliders.push({ x: bx, z: bz, r: 0.72, yMin: -0.5, yMax: 1.0 });
    }

    // 6. Tepidarium Oil & Strigil Grooming Alcoves
    for (const alc of OIL_ALCOVES) {
      const bench = this.assets.cloneModel('bench_marble');
      bench.position.set(alc.benchX, UPPER_Y, alc.benchZ);
      bench.rotation.y = alc.rotY;
      this.upperGroup.add(bench);

      const amphora = this.assets.cloneModel('amphora_oil');
      amphora.position.set(alc.x + 1.15, UPPER_Y, alc.z);
      this.upperGroup.add(amphora);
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
      this.upperGroup.add(glow);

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

    // 7. Linen Service Stands & Marble Labrum Wash Basin
    const atriumStand = this.assets.cloneModel('linen_stand');
    atriumStand.position.set(6.2, UPPER_Y, 4.2);
    atriumStand.rotation.y = -Math.PI / 2;
    this.upperGroup.add(atriumStand);
    for (let i = 0; i < 3; i++) {
      const t = atriumStand.getObjectByName(`TowelStack_${i}`);
      if (t) this.atriumLinenStacks.push(t);
    }
    this.colliders.push({ x: 6.2, z: 4.2, r: 0.65, yMin: -0.5, yMax: 1.5 });

    const tepStand = this.assets.cloneModel('linen_stand');
    tepStand.position.set(10.8, UPPER_Y, 3.6);
    tepStand.rotation.y = Math.PI;
    this.upperGroup.add(tepStand);
    for (let i = 0; i < 3; i++) {
      const t = tepStand.getObjectByName(`TowelStack_${i}`);
      if (t) this.tepidariumLinenStacks.push(t);
    }
    this.colliders.push({ x: 10.8, z: 3.6, r: 0.65, yMin: -0.5, yMax: 1.5 });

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
    labrumMesh.castShadow = true;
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
    this.upperGroup.add(labrumMesh, labrumRim, basinWater);
    this.colliders.push({ x: 3.55, z: 4.2, r: 0.52, yMin: -0.5, yMax: 1.3 });

    // 8. Pool Skimmer
    const skimmer = this.assets.cloneModel('tool_skimmer');
    skimmer.position.set(-3.75, 0.72, 1.5);
    skimmer.rotation.x = Math.PI * 0.44;
    skimmer.rotation.z = 0.18;
    this.upperGroup.add(skimmer);
    this.skimmerWorldMesh = skimmer;

    // 9. Caldarium Bronze Steam Damper Vent
    const damper = this.assets.cloneModel('steam_damper');
    damper.position.set(0.0, 1.65, -17.35);
    this.upperGroup.add(damper);
    this.damperLever = damper.getObjectByName('DamperLever') ?? undefined;

    // 10. Grounded Contact Shadows (batched into 1 draw call!)
    for (const [cx, cz] of COLUMN_POSITIONS) {
      this.addContactShadow(cx, UPPER_Y, cz, 0.78, 0.78);
    }
    this.addContactShadow(3.55, UPPER_Y, 4.2, 0.62, 0.62);
    this.addContactShadow(6.2, UPPER_Y, 4.2, 0.95, 0.65);
    this.addContactShadow(10.8, UPPER_Y, 3.6, 0.95, 0.65);
    for (const rack of CUBBY_RACKS) {
      this.addContactShadow(rack.x + 0.18, UPPER_Y, rack.z, 0.62, 1.15);
    }
    for (const alc of OIL_ALCOVES) {
      this.addContactShadow(alc.benchX, UPPER_Y, alc.benchZ, 1.25, 0.58);
      this.addContactShadow(alc.x + 1.15, UPPER_Y, alc.z, 0.44, 0.44);
    }

    // Iron Ember Braziers + Dancing HDR Flames (batched!)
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
      this.upperGroup.add(br);
      this.addContactShadow(bx, UPPER_Y, bz, 0.56, 0.56);
      this.addFlameBillboard(bx, UPPER_Y + 1.18, bz, 0.36, false);
      this.colliders.push({ x: bx, z: bz, r: 0.36, yMin: -0.5, yMax: 1.4 });
    }

    // Hanging Roman Bronze Oil Lamps
    const lamps: Array<[number, number, number]> = [
      [-6.5, 5.4, 3.5],
      [6.5, 5.4, 3.5],
      [-15.0, 5.4, 0.0],
      [15.0, 5.4, 0.0],
      [0.0, 5.4, -11.5],
    ];
    for (const [lx, ly, lz] of lamps) {
      this.placeOilLamp(lx, ly, lz, 1.0, false);
    }

    this.syncLinenVisuals();
  }

  private placeOilLamp(x: number, ceilY: number, z: number, scale = 1.0, isSub = false): void {
    const lamp = this.assets.cloneModel('oil_lamp_hanging');
    lamp.position.set(x, ceilY, z);
    lamp.scale.setScalar(scale);
    (isSub ? this.subGroup : this.upperGroup).add(lamp);
    this.addFlameBillboard(x, ceilY - 0.96 * scale, z, 0.25 * scale, isSub);
  }

  private buildAtmosphericEffects(): void {
    this.skyDome = new MediterraneanSkyDome();
    this.upperGroup.add(this.skyDome.mesh);

    const softParticleTex = createSoftParticleTexture();
    this.dustMotes = new SunlitDustMotes(140, softParticleTex);
    this.upperGroup.add(this.dustMotes.points);

    // Subterranean furnace mouth glowing fire tongues
    this.addFlameBillboard(0.0, SUB_Y + 0.92, -14.7, 0.68, true);

    // Volumetric Mediterranean Sunlight Shafts dynamically aligned to sunDir from every skylight aperture!
    const addShaft = (topX: number, topY: number, topZ: number, rTop: number, rBot: number, len: number) => {
      const mat = createGodRayMaterial();
      const geo = new THREE.CylinderGeometry(rTop, rBot, len, 18, 1, true);
      const mesh = new THREE.Mesh(geo, mat);
      this.upperGroup.add(mesh);
      this.godRayShafts.push({ mesh, mat, topPos: new THREE.Vector3(topX, topY, topZ), len });
    };

    // Atrium Compluvium twin shafts (sleek ethereal beams that illuminate air without hazing frescoes!)
    addShaft(-0.5, 5.8, 3.4, 1.1, 1.85, 7.0);
    addShaft(1.0, 5.8, 3.9, 0.9, 1.6, 6.8);
    // Frigidarium barrel-vault clerestory shaft
    addShaft(-12.9, 9.4, 0.6, 1.1, 2.0, 10.6);
    // Tepidarium barrel-vault clerestory shaft
    addShaft(17.1, 9.4, 0.6, 1.1, 2.0, 10.6);
    // Caldarium vaulted steam clerestory shaft
    addShaft(1.8, 10.8, -9.5, 1.25, 2.35, 12.2);

    // Dense Rising Steam Fields (Caldarium + light wisps in Tepidarium)
    this.caldariumSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: -6.4, maxX: 6.4, minZ: -16.0, maxZ: -6.8, baseY: 0.15 },
      34,
      3.8,
      [2.6, 4.6]
    );
    this.upperGroup.add(this.caldariumSteam.group);

    this.tepidariumSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: 12.6, maxX: 17.6, minZ: -2.0, maxZ: 2.0, baseY: 0.1 },
      8,
      2.2,
      [1.8, 2.8]
    );
    this.upperGroup.add(this.tepidariumSteam.group);

    // Subterranean Furnace Rising Ember Sparks (silky circular glowing embers!)
    const sparkCount = 42;
    this.sparkPositions = new Float32Array(sparkCount * 3);
    this.sparkPhases = new Float32Array(sparkCount);
    for (let i = 0; i < sparkCount; i++) {
      this.sparkPhases[i] = Math.random();
    }
    const sparkGeo = new THREE.BufferGeometry();
    sparkGeo.setAttribute('position', new THREE.BufferAttribute(this.sparkPositions, 3));
    const sparkMat = new THREE.PointsMaterial({
      color: 0xff922e,
      map: softParticleTex,
      size: 0.15,
      transparent: true,
      opacity: 0.92,
      alphaTest: 0.01,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    this.furnaceSparks = new THREE.Points(sparkGeo, sparkMat);
    this.subGroup.add(this.furnaceSparks);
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
    (y < -1.5 ? this.subGroup : this.upperGroup).add(mesh);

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
      entry.mesh.parent?.remove(entry.mesh);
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
      b.mesh.parent?.remove(b.mesh);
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
        const crossesZ = (z - sz) * (nextZ - sz) <= 0 || Math.abs(nextZ - sz) < 0.34;
        if (crossesZ && Math.abs(nextX - sx) < halfW) return true;
      } else {
        const crossesX = (x - sx) * (nextX - sx) <= 0 || Math.abs(nextX - sx) < 0.34;
        if (crossesX && Math.abs(nextZ - sz) < halfW) return true;
      }
    }
    return false;
  }

  public update(
    dt: number,
    time: number,
    furnaceHeat: number,
    dayProgress: number,
    phase: DayPhase,
    quality: GraphicsQuality,
    focusPos?: THREE.Vector3,
    roomId: RoomId = 'atrium'
  ): void {
    // 0. Level visibility & dynamic shadow light culling
    this.setActiveLevel(roomId);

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

    // 3. Dramatic Diurnal Sunlight & Tight Player-Following Shadow Frustum
    const sunArc = phase === 'dawn' ? 0.16 : phase === 'dusk' ? 0.90 : 0.22 + dayProgress * 0.66;
    const sunDirX = Math.cos(sunArc * Math.PI) * 0.26 + 0.22;
    const sunDirY = 0.86 + Math.sin(sunArc * Math.PI) * 0.10;
    const sunDirZ = 0.24;
    this.sunDir.set(sunDirX, sunDirY, sunDirZ).normalize();

    this.tmpVecA.set(focusPos ? focusPos.x : 0, 0, focusPos ? focusPos.z : 2);
    this.updateSunShadowFocus(this.tmpVecA);

    let sunStrength = 1.0;
    let duskFactor = 0.0;
    if (sunArc < 0.25) {
      // Rich Golden Mediterranean Morning — blazing warm shafts against cool blue colonnade shadows!
      this.sunLight.color.setRGB(1.0, 0.82, 0.52);
      this.sunLight.intensity = 3.55;
      this.hemiLight.color.setRGB(0.50, 0.68, 0.92);
      this.hemiLight.intensity = 0.21;
      sunStrength = 0.96;
    } else if (sunArc < 0.72) {
      // Radiant High Imperial Mediterranean Sun
      this.sunLight.color.setRGB(1.0, 0.91, 0.72);
      this.sunLight.intensity = 3.9;
      this.hemiLight.color.setRGB(0.56, 0.74, 0.96);
      this.hemiLight.intensity = 0.24;
      sunStrength = 1.08;
    } else {
      // Crimson Roman Dusk — sun fades while glowing oil lamps & braziers dominate the chambers!
      const duskT = Math.min(1, (sunArc - 0.72) / 0.28);
      duskFactor = duskT;
      this.sunLight.color.setRGB(1.0, 0.56 - duskT * 0.22, 0.30 - duskT * 0.14);
      this.sunLight.intensity = 2.6 - duskT * 1.9;
      this.hemiLight.color.setRGB(0.32, 0.42, 0.68);
      this.hemiLight.intensity = 0.18 - duskT * 0.08;
      sunStrength = 0.75 - duskT * 0.55;
    }

    // 4. Push live linear-HDR GI, caustics & flickering firelight shader uniforms!
    const lu = this.assets.lightingUniforms;
    lu.uTime.value = time;
    lu.uFurnaceHeat.value = furnaceHeat;
    lu.uSunStrength.value = sunStrength;
    lu.uDuskFactor.value = duskFactor;

    this.flameMat.uniforms.uTime.value = time;

    // 5. Upper-level atmospheric shaders & pools (skipped cleanly when underground!)
    if (this.upperGroup.visible) {
      this.skyDome.update(time, this.sunDir, sunArc);
      this.dustMotes.update(time, quality !== 'low');

      const sunColor = this.sunLight.color;
      for (const pr of this.pools.values()) {
        pr.waterMat.uniforms.uTime.value = time;
        pr.waterMat.uniforms.uClarity.value = pr.state.clarity / 100;
        pr.waterMat.uniforms.uBlood.value = pr.state.bloodLevel / 100;
        pr.waterMat.uniforms.uSunColor.value.copy(sunColor);
        pr.waterMat.uniforms.uSkyColor.value.copy(this.skyDome.material.uniforms.uZenithColor.value);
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

      // Align volumetric god-ray cylinders physically along the exact diagonal sunDir from every skylight!
      const rayOp = quality === 'low' ? 0.0 : (phase === 'dusk' ? 0.022 : 0.044) * (quality === 'medium' ? 0.75 : 1.0);
      this.tmpVecB.copy(this.sunDir).negate(); // points downward along light travel direction
      for (const sh of this.godRayShafts) {
        sh.mesh.visible = rayOp > 0.005;
        if (!sh.mesh.visible) continue;
        sh.mesh.position.copy(sh.topPos).addScaledVector(this.tmpVecB, sh.len * 0.5);
        sh.mesh.quaternion.setFromUnitVectors(this.tmpUp, this.sunDir);
        sh.mat.uniforms.uTime.value = time;
        sh.mat.uniforms.uColor.value.copy(this.sunLight.color);
        sh.mat.uniforms.uOpacity.value = rayOp;
      }

      const qScale = quality === 'high' ? 1.0 : quality === 'medium' ? 0.65 : 0.35;
      this.caldariumSteam.update(dt, this.climates.caldarium.steamDensity, time, qScale);
      this.tepidariumSteam.update(dt, this.climates.tepidarium.steamDensity, time, qScale);

      for (const alc of this.oilAlcoves) {
        alc.poisonGlow.visible = alc.state.poisoned;
        if (alc.state.poisoned) {
          alc.poisonGlow.scale.setScalar(0.92 + Math.sin(time * 4.2) * 0.12);
        }
      }
    }

    // 6. Subterranean shadow-casting furnace firelight & rising ember sparks (skipped cleanly when upstairs!)
    const flicker = 0.84 + Math.sin(time * 14.3) * 0.09 + Math.cos(time * 24.7) * 0.07;
    this.assets.materials.emberGlow.emissiveIntensity = 0.8 + furnaceHeat * 4.6 * flicker;

    if (this.subGroup.visible) {
      this.furnaceLight.intensity = (6.0 + furnaceHeat * 34.0) * flicker;
      // Subtle organic firelight dance so hypocaust pilae shadows breathe vividly on the brick floor!
      this.furnaceLight.position.set(
        Math.sin(time * 9.2) * 0.08,
        SUB_Y + 1.15 + Math.cos(time * 11.4) * 0.05,
        -13.85 + Math.sin(time * 7.8) * 0.06
      );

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
    }
  }
}
