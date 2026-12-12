import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { ArchModelName, AssetBank } from '../core/assets';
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
import {
  createFlameMaterial,
  createGodRayMaterial,
  createRiverAvonMaterial,
  createRomanWaterMaterial,
  SteamField,
} from './shaders';

export interface DoorRuntime {
  spec: DoorSpec;
  pivot: THREE.Object3D;
  pivotRight?: THREE.Object3D;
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
  extraWaterMesh?: THREE.Mesh;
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
 * Merges static auxiliary geometry sharing the same material & shadow flags
 * into a single WebGL draw call to keep frame times fast alongside the 6 Aquae Sulis .glb wings.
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

export class BathhouseWorld {
  public group = new THREE.Group();
  public upperGroup = new THREE.Group();
  public subGroup = new THREE.Group();

  public doors = new Map<string, DoorRuntime>();
  public pools = new Map<string, PoolRuntime>();
  public climates: Record<RoomId, RoomClimate> = {
    atrium: { temperature: 29, steamDensity: 0.14 },
    sacred_spring: { temperature: 45, steamDensity: 0.48 },
    temple_precinct: { temperature: 18, steamDensity: 0.0 },
    frigidarium: { temperature: 15, steamDensity: 0.0 },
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
  private sunDir = new THREE.Vector3(0.42, 0.86, 0.28).normalize();
  private godRayShafts: Array<{ mesh: THREE.Mesh; mat: THREE.ShaderMaterial; topPos: THREE.Vector3; len: number }> = [];
  private flameMat!: THREE.ShaderMaterial;
  private skyDome!: MediterraneanSkyDome;
  private dustMotes!: SunlitDustMotes;
  private contactShadowMat!: THREE.MeshBasicMaterial;
  private sacredSpringWaterMat!: THREE.ShaderMaterial;
  private springOverflowJet?: THREE.Mesh;
  private greatBathSteam!: SteamField;
  private sacredSpringSteam!: SteamField;
  private caldariumSteam!: SteamField;
  private tepidariumSteam!: SteamField;
  private furnaceSparks!: THREE.Points;
  private sparkPositions!: Float32Array;
  private sparkPhases!: Float32Array;

  public colliders: Array<{ x: number; z: number; r: number; yMin: number; yMax: number }> = [];

  private assets: AssetBank;
  private wingGroups = new Map<string, THREE.Object3D>();
  private landscapeGroup = new THREE.Group();
  private riverAvonMat?: THREE.ShaderMaterial;
  private shadowModeAerial = false;
  private upperBatch = new StaticBatcher();
  private subBatch = new StaticBatcher();
  private tmpVecA = new THREE.Vector3();
  private tmpVecB = new THREE.Vector3();
  private tmpUp = new THREE.Vector3(0, 1, 0);

  constructor(assets: AssetBank) {
    this.assets = assets;
    this.group.add(this.upperGroup);
    this.group.add(this.subGroup);
    this.upperGroup.add(this.landscapeGroup);

    this.flameMat = createFlameMaterial();
    this.contactShadowMat = new THREE.MeshBasicMaterial({
      map: this.assets.contactShadowTex,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
    });

    this.buildLighting();
    this.buildAquaeSulisArchitecture();
    this.buildSomersetLandscapeAndForest();
    this.buildSubterraneanProps();
    this.buildPools();
    this.buildDoors();
    this.buildPropsAndFixtures();
    this.buildAtmosphericEffects();

    // Flush merged static flames, contact shadows, sconces & auxiliary meshes into single draw calls
    this.upperBatch.flush(this.upperGroup);
    this.subBatch.flush(this.subGroup);

    this.registerStaticInteractables();
    this.setActiveLevel('atrium');
  }

  private buildLighting(): void {
    // Crisp Romano-British sky bounce with warm Bath limestone shadow fill
    this.hemiLight = new THREE.HemisphereLight(0x8bb6e4, 0x453522, 0.28);
    this.group.add(this.hemiLight);

    // Golden sun with a wide 38m x 38m player-following 2048x2048 shadow frustum (~1.8cm texels!)
    // Dynamically expands to 136m x 136m in Aerial Overview so the entire complex, bridge & forest cast cohesive shadows!
    this.sunLight = new THREE.DirectionalLight(0xffe2a8, 3.6);
    this.sunLight.position.set(16, 30, 12);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(2048, 2048);
    this.sunLight.shadow.camera.near = 1;
    this.sunLight.shadow.camera.far = 76;
    this.sunLight.shadow.camera.left = -19.0;
    this.sunLight.shadow.camera.right = 19.0;
    this.sunLight.shadow.camera.top = 19.0;
    this.sunLight.shadow.camera.bottom = -19.0;
    this.sunLight.shadow.bias = -0.0004;
    this.sunLight.shadow.normalBias = 0.032;
    this.sunLight.shadow.radius = 2.4;
    this.group.add(this.sunLight);
    this.group.add(this.sunLight.target);

    // Subterranean shadow-casting roaring West Hypocaust furnace light (active only underground!)
    this.furnaceLight = new THREE.PointLight(0xff5e14, 34.0, 22, 1.4);
    this.furnaceLight.position.set(-32.15, SUB_Y + 1.18, 0.0);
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
   * Level & portal-aware wing + Somerset landscape visibility culling + dynamic light toggling:
   * - Upstairs skips subterranean brick/furnace shadow map; Praefurnium skips sunlit Bath-stone halls!
   * - Keeps Somerset valley, River Avon & instanced forest visible in temple_precinct, sacred_spring,
   *   atrium (glimpsed through Great Bath clerestory windows!), and ALWAYS in aerial mode, while
   *   culling it inside enclosed rooms (frigidarium, caldarium, tepidarium, praefurnium, tunnel)!
   */
  public setActiveLevel(roomId: RoomId, cameraY = 0, cameraX = 0, cameraZ = 0): void {
    const inPraefurnium = roomId === 'praefurnium';
    const inTunnel = roomId === 'tunnel';
    const isAerial = cameraY > 6.0;
    const isExteriorGround =
      roomId === 'temple_precinct' && (cameraX > 8.0 || cameraX < -24.5 || cameraZ < -40.2);
    const showAllWings = isAerial || isExteriorGround;
    const anyServiceDoorOpen =
      (this.doors.get('door_staff_atrium')?.angle ?? 0) > 0.05 ||
      (this.doors.get('door_staff_tepidarium')?.angle ?? 0) > 0.05 ||
      (this.doors.get('door_staff_caldarium')?.angle ?? 0) > 0.05;

    this.upperGroup.visible = !inPraefurnium || isAerial;
    this.subGroup.visible = !isAerial && (inPraefurnium || inTunnel || anyServiceDoorOpen);

    this.sunLight.visible = !inPraefurnium || isAerial;
    this.furnaceLight.visible = !isAerial && (inPraefurnium || inTunnel);

    if (this.upperGroup.visible) {
      const setWing = (name: string, vis: boolean) => {
        const w = this.wingGroups.get(name);
        if (w) w.visible = vis;
      };
      setWing('bath_great_hall', true);
      setWing('bath_temple_precinct', showAllWings || roomId === 'temple_precinct' || roomId === 'sacred_spring');
      setWing(
        'bath_sacred_spring',
        showAllWings || roomId === 'sacred_spring' || roomId === 'temple_precinct' || roomId === 'atrium'
      );
      setWing('bath_west_baths', showAllWings || roomId === 'frigidarium' || roomId === 'caldarium' || roomId === 'atrium');
      setWing('bath_east_baths', showAllWings || roomId === 'tepidarium' || roomId === 'atrium');

      this.landscapeGroup.visible =
        isAerial || roomId === 'temple_precinct' || roomId === 'sacred_spring' || roomId === 'atrium';
    } else {
      this.landscapeGroup.visible = false;
    }
  }

  /**
   * Dynamically manages the directional sun shadow frustum:
   * - Ground level: razor-sharp 38m x 38m frustum texel-snapped around the player (~1.8cm texels!).
   * - Aerial Overview (cameraY > 6.0): expansive 136m x 136m frustum (-68..+68, far = 160, centered on (-4, 0, -14))
   *   so the entire Aquae Sulis complex, Temple of Sulis Minerva, 3-arch Roman Bridge & woodland cast cohesive shadows!
   */
  public updateSunShadowFocus(focusPos: THREE.Vector3, isAerial = false): void {
    const cam = this.sunLight.shadow.camera;
    if (isAerial !== this.shadowModeAerial) {
      this.shadowModeAerial = isAerial;
      if (isAerial) {
        cam.left = -68.0;
        cam.right = 68.0;
        cam.top = 68.0;
        cam.bottom = -68.0;
        cam.near = 1.0;
        cam.far = 160.0;
        this.sunLight.shadow.bias = -0.0006;
        this.sunLight.shadow.normalBias = 0.062;
      } else {
        cam.left = -19.0;
        cam.right = 19.0;
        cam.top = 19.0;
        cam.bottom = -19.0;
        cam.near = 1.0;
        cam.far = 76.0;
        this.sunLight.shadow.bias = -0.0004;
        this.sunLight.shadow.normalBias = 0.032;
      }
      cam.updateProjectionMatrix();
    }

    if (isAerial) {
      const ax = -4.0;
      const az = -14.0;
      this.sunLight.target.position.set(ax, 0.0, az);
      this.sunLight.position.set(
        ax + this.sunDir.x * 72,
        this.sunDir.y * 72,
        az + this.sunDir.z * 72
      );
      this.sunLight.target.updateMatrixWorld();
      return;
    }

    const mapW = this.sunLight.shadow.mapSize.x || 2048;
    const frustumSpan = 38.0;
    const texelSize = frustumSpan / mapW;
    const sx = Math.round(focusPos.x / texelSize) * texelSize;
    const sz = Math.round(focusPos.z / texelSize) * texelSize;
    this.sunLight.target.position.set(sx, 2.0, sz);
    this.sunLight.position.set(
      sx + this.sunDir.x * 32,
      2.0 + this.sunDir.y * 32,
      sz + this.sunDir.z * 32
    );
    this.sunLight.target.updateMatrixWorld();
  }

  private addContactShadow(x: number, y: number, z: number, rx: number, rz = rx): void {
    const geo = new THREE.PlaneGeometry(rx * 2, rz * 2);
    this.upperBatch.add(geo, this.contactShadowMat, x, y + 0.014, z, -Math.PI / 2, 0, 0, false, false);
  }

  private addFlameBillboard(x: number, y: number, z: number, scale = 0.26, isSub = false): void {
    const batch = isSub ? this.subBatch : this.upperBatch;
    batch.add(new THREE.PlaneGeometry(scale, scale * 1.45), this.flameMat, x, y, z, 0, 0, 0, false, false);
    batch.add(new THREE.PlaneGeometry(scale, scale * 1.45), this.flameMat, x, y, z, 0, Math.PI / 2, 0, false, false);
  }

  /**
   * Mounts all 6 modular Blender 4.0 Aquae Sulis architectural .glb wings:
   *  1. The Great Bath Basilica Hall (28m x 17.6m, 13.75m hollow-voussoir barrel vault, 7 clerestory bays, 6 exedrae)
   *  2. The Sacred Spring Enclosure (King's Spring octagonal reservoir, iron-oxide sinter masonry, viewing arches)
   *  3. Temple of Sulis Minerva & Precinct Courtyard (Bath Gorgon Pediment, gilded cult statue, Altar, Tholos)
   *  4. West Baths (Circular Bath Frigidarium, West Caldarium with box-flues & South Apse, Domed Laconicum)
   *  5. East Baths (Lucas Bath, Bath Hippocamp Mosaic, North & East Apse alcoves)
   *  6. Subterranean West Hypocaust, Praefurnium & Vaulted Roman Great Drain Tunnels
   */
  private buildAquaeSulisArchitecture(): void {
    const upperWings = [
      'bath_great_hall',
      'bath_sacred_spring',
      'bath_temple_precinct',
      'bath_west_baths',
      'bath_east_baths',
    ] as const;

    for (const wingName of upperWings) {
      const wing = this.assets.cloneModel(wingName);
      this.wingGroups.set(wingName, wing);
      this.upperGroup.add(wing);
    }

    const subWing = this.assets.cloneModel('bath_subterranean_hypocaust');
    this.wingGroups.set('bath_subterranean_hypocaust', subWing);
    this.subGroup.add(subWing);
  }

  /**
   * Mounts the sculpted Blender Somerset / Cotswold valley (`bath_somerset_landscape.glb`),
   * constructs the live custom-shader flowing River Avon ribbon water surface, and scatters
   * ~418 raycast-grounded instanced 3D English Oaks, Roman Cypresses, Weeping Willows,
   * Hedgerow Bushes & Riverbank Reeds in only 9 WebGL InstancedMesh draw calls!
   */
  private buildSomersetLandscapeAndForest(): void {
    // 1. Mount Sculpted Somerset Valley, 3-Arch Roman Bridge, Fosse Way, Quay, Wharf & Town Buildings
    const landscape = this.assets.cloneModel('bath_somerset_landscape');
    this.landscapeGroup.add(landscape);
    this.upperGroup.updateMatrixWorld(true);
    landscape.updateMatrixWorld(true);

    const landscapeMeshes: THREE.Mesh[] = [];
    landscape.traverse((obj) => {
      if (obj instanceof THREE.Mesh) {
        obj.geometry.computeBoundingBox();
        obj.geometry.computeBoundingSphere();
        landscapeMeshes.push(obj);
      }
    });

    // 2. Build River Avon Centripetal Catmull-Rom Centerline & Flowing Water Ribbon Mesh
    const riverCtrl: Array<[number, number]> = [
      [65, -182],
      [62, -145],
      [58, -95],
      [55, -60],
      [53, -32],
      [49, 0],
      [36, 30],
      [8, 47],
      [-32, 54],
      [-85, 62],
      [-145, 74],
      [-182, 82],
    ];
    const riverWaterY = -2.15;
    const riverCurve = new THREE.CatmullRomCurve3(
      riverCtrl.map(([x, z]) => new THREE.Vector3(x, riverWaterY, z)),
      false,
      'centripetal',
      0.5
    );
    this.buildRiverAvonMesh(riverCurve, riverWaterY);

    // 3. Pre-sample River Avon & East Fosse Way curves for fast analytical clearance & bank queries
    interface RiverSample {
      x: number;
      z: number;
      tx: number;
      tz: number;
      nxWest: number;
      nzWest: number;
    }
    const rawRiverPts = riverCurve.getSpacedPoints(240);
    const riverSamples: RiverSample[] = [];
    for (let i = 0; i < rawRiverPts.length; i++) {
      const pPrev = rawRiverPts[Math.max(0, i - 1)];
      const pNext = rawRiverPts[Math.min(rawRiverPts.length - 1, i + 1)];
      let tx = pNext.x - pPrev.x;
      let tz = pNext.z - pPrev.z;
      const len = Math.hypot(tx, tz) || 1;
      tx /= len;
      tz /= len;
      // Normal pointing toward inner Aquae Sulis (West / North) bank: (-tz, tx)
      riverSamples.push({
        x: rawRiverPts[i].x,
        z: rawRiverPts[i].z,
        tx,
        tz,
        nxWest: -tz,
        nzWest: tx,
      });
    }

    const queryRiver = (x: number, z: number): { dist: number; side: number } => {
      let bestD2 = Infinity;
      let bestSide = 0;
      for (let i = 0; i < riverSamples.length; i++) {
        const s = riverSamples[i];
        const dx = x - s.x;
        const dz = z - s.z;
        const d2 = dx * dx + dz * dz;
        if (d2 < bestD2) {
          bestD2 = d2;
          bestSide = dx * s.nxWest + dz * s.nzWest;
        }
      }
      return { dist: Math.sqrt(bestD2), side: bestSide };
    };

    const fosseEastCurve = new THREE.CatmullRomCurve3(
      [
        new THREE.Vector3(67.0, 0, -32.0),
        new THREE.Vector3(80.0, 0, -32.4),
        new THREE.Vector3(96.0, 0, -35.0),
        new THREE.Vector3(114.0, 0, -39.5),
        new THREE.Vector3(132.0, 0, -43.0),
        new THREE.Vector3(148.0, 0, -44.8),
      ],
      false,
      'centripetal',
      0.5
    );
    const fosseEastPts = fosseEastCurve.getSpacedPoints(80);
    const distToEastFosseWay = (x: number, z: number): number => {
      if (x < 64.0 || x > 154.0 || z < -54.0 || z > -22.0) return 999;
      let bestD2 = Infinity;
      for (let i = 0; i < fosseEastPts.length; i++) {
        const dx = x - fosseEastPts[i].x;
        const dz = z - fosseEastPts[i].z;
        const d2 = dx * dx + dz * dz;
        if (d2 < bestD2) bestD2 = d2;
      }
      return Math.sqrt(bestD2);
    };

    // 4. Deterministic Seeded PRNG + One-Time Startup Downward Raycaster onto bath_somerset_landscape
    let seed = 0xa0ae5011;
    const rand = (): number => {
      seed = (seed + 0x6d2b79f5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    const randRange = (lo: number, hi: number): number => lo + rand() * (hi - lo);

    const raycaster = new THREE.Raycaster();
    const rayOrigin = new THREE.Vector3();
    const rayDown = new THREE.Vector3(0, -1, 0);
    const raycastLandscape = (x: number, z: number): { y: number; ny: number; matName: string } | null => {
      if (x < -160 || x > 160 || z < -160 || z > 160) return null;
      rayOrigin.set(x, 60.0, z);
      raycaster.set(rayOrigin, rayDown);
      const hits = raycaster.intersectObjects(landscapeMeshes, false);
      if (hits.length === 0) return null;
      const top = hits[0];
      const m = top.object as THREE.Mesh;
      const matName = String(
        m.userData.sourceMaterial || (Array.isArray(m.material) ? '' : m.material?.name) || ''
      );
      const ny = top.face ? top.face.normal.y : 1.0;
      return { y: top.point.y, ny, matName };
    };

    // Strict architectural exclusion checks (bathhouse wings, town buildings, roads, bridge & wharf)
    const inRect = (x: number, z: number, x0: number, x1: number, z0: number, z1: number, pad = 0): boolean =>
      x >= x0 - pad && x <= x1 + pad && z >= z0 - pad && z <= z1 + pad;

    const isBlockedByMainComplex = (x: number, z: number, pad: number): boolean =>
      inRect(x, z, -15.5, 15.5, -12.0, 12.0, pad) || // Great Bath Basilica Hall + Exedrae
      inRect(x, z, -19.0, -4.5, -24.8, -11.5, pad) || // Sacred Spring Enclosure
      inRect(x, z, -25.5, 9.2, -41.0, -23.2, pad) || // Temple Precinct & Temple of Sulis Minerva
      inRect(x, z, -42.5, -13.5, -7.2, 10.2, pad) || // Circular Bath, Caldarium, Apse & Laconicum
      inRect(x, z, 13.5, 31.2, -9.8, 7.6, pad); // East Baths & Lucas Bath

    const isBlockedByTownOrRoad = (x: number, z: number, pad: number, allowGarden = false): boolean => {
      if (isBlockedByMainComplex(x, z, pad)) return true;
      // NE Basilica Courtyard
      if (inRect(x, z, 11.2, 34.8, -56.8, -40.2, pad)) return true;
      // Basilica South Flagstone Apron to Fosse Way
      if (inRect(x, z, 20.0, 26.0, -41.5, -36.5, pad * 0.5)) return true;
      // SE Mansio Villa & Thermal Garden
      if (!allowGarden && inRect(x, z, 13.5, 34.8, -23.6, -11.4, pad)) return true;
      if (allowGarden && inRect(x, z, 14.0, 25.0, -23.0, -15.6, 0.8)) return true; // Villa block itself
      if (allowGarden && inRect(x, z, 30.8, 34.4, -23.0, -12.0, 0.4)) return true; // East pergolas & steps
      // West Palaestra Colonnade
      if (inRect(x, z, -55.0, -42.6, -36.6, -11.4, pad)) return true;
      // Riverside Wharf Shed, Timber Pier & Moored Barge
      if (inRect(x, z, 33.8, 48.0, -9.2, 4.2, pad)) return true;
      // 3-Arch Roman Bridge & Splayed Wing Walls
      if (inRect(x, z, 34.8, 71.2, -38.8, -25.2, pad * 0.6)) return true;
      // West Straight Fosse Way Road + Flagstone Sidewalks (Z = -32 ± 4.92)
      if (x >= 7.5 && x <= 39.5 && Math.abs(z + 32.0) < 4.95 + pad * 0.45) return true;
      // East Winding Fosse Way Country Road
      if (distToEastFosseWay(x, z) < 4.4 + pad * 0.45) return true;
      return false;
    };

    interface PlantTransform {
      x: number;
      y: number;
      z: number;
      rotY: number;
      sx: number;
      sy: number;
      sz: number;
      tiltX: number;
      tiltZ: number;
    }

    const oakList: PlantTransform[] = [];
    const cypressList: PlantTransform[] = [];
    const willowList: PlantTransform[] = [];
    const bushList: PlantTransform[] = [];
    const reedList: PlantTransform[] = [];

    const farEnough = (list: PlantTransform[], x: number, z: number, minDist: number): boolean => {
      const d2Min = minDist * minDist;
      for (let i = 0; i < list.length; i++) {
        const dx = x - list[i].x;
        const dz = z - list[i].z;
        if (dx * dx + dz * dz < d2Min) return false;
      }
      return true;
    };

    const tryPlaceOak = (x: number, z: number, minScale = 0.78, maxScale = 1.32, minSpace = 7.6): boolean => {
      if (isBlockedByTownOrRoad(x, z, 4.0)) return false;
      const rv = queryRiver(x, z);
      if (rv.dist < 16.5) return false;
      if (!farEnough(oakList, x, z, minSpace)) return false;
      const hit = raycastLandscape(x, z);
      if (!hit || hit.matName !== 'SomersetGrass' || hit.y < -0.55 || hit.ny < 0.72) return false;
      const s = randRange(minScale, maxScale);
      oakList.push({
        x,
        y: hit.y - 0.08,
        z,
        rotY: rand() * Math.PI * 2,
        sx: s * randRange(0.92, 1.08),
        sy: s * randRange(0.92, 1.08),
        sz: s * randRange(0.92, 1.08),
        tiltX: randRange(-0.045, 0.045),
        tiltZ: randRange(-0.045, 0.045),
      });
      return true;
    };

    const tryPlaceCypress = (
      x: number,
      z: number,
      minScale = 0.78,
      maxScale = 1.24,
      minSpace = 3.2,
      allowGarden = false,
      roadSafe = false
    ): boolean => {
      if (!roadSafe && isBlockedByTownOrRoad(x, z, 1.4, allowGarden)) return false;
      const rv = queryRiver(x, z);
      if (rv.dist < 14.5) return false;
      if (!farEnough(cypressList, x, z, minSpace)) return false;
      if (!farEnough(oakList, x, z, 4.2)) return false;
      const hit = raycastLandscape(x, z);
      if (!hit || hit.matName !== 'SomersetGrass' || hit.y < -0.55 || hit.ny < 0.75) return false;
      const s = randRange(minScale, maxScale);
      cypressList.push({
        x,
        y: hit.y - 0.06,
        z,
        rotY: rand() * Math.PI * 2,
        sx: s * randRange(0.92, 1.08),
        sy: s * randRange(0.94, 1.08),
        sz: s * randRange(0.92, 1.08),
        tiltX: randRange(-0.02, 0.02),
        tiltZ: randRange(-0.02, 0.02),
      });
      return true;
    };

    // --- A. ROMAN CYPRESSES (~55 instances): Fosse Way Avenues, SE Thermal Garden, Basilica & Temple Frame ---
    // 1. Formal West Fosse Way avenue (Z = -32 ± 5.45, clear of NE Basilica gateway apron X[20.2..25.8] on North side)
    for (const cx of [11.6, 16.4, 19.6, 26.8, 31.4, 35.6]) {
      tryPlaceCypress(cx, -32.0 - 5.45, 0.86, 1.14, 2.8, false, true);
    }
    for (const cx of [11.6, 16.4, 21.2, 26.0, 30.8, 35.6]) {
      tryPlaceCypress(cx, -32.0 + 5.45, 0.86, 1.14, 2.8, false, true);
    }
    // 2. Formal East Countryside Fosse Way avenue leading up into the Cotswolds (X = 73..122)
    for (let i = 0; i < 7; i++) {
      const t = 0.08 + i * 0.115;
      const pt = fosseEastCurve.getPointAt(Math.min(0.96, t));
      const tan = fosseEastCurve.getTangentAt(Math.min(0.96, t));
      const nx = -tan.z;
      const nz = tan.x;
      tryPlaceCypress(pt.x + nx * 5.4, pt.z + nz * 5.4, 0.82, 1.18, 3.2, false, true);
      tryPlaceCypress(pt.x - nx * 5.4, pt.z - nz * 5.4, 0.82, 1.18, 3.2, false, true);
    }
    // 3. Inside the SE Thermal Garden parterre beds (X[15..31], Z[-22..-13])
    const gardenCypresses: Array<[number, number]> = [
      [26.2, -20.5],
      [29.8, -20.5],
      [26.2, -14.5],
      [29.8, -14.5],
      [16.8, -14.0],
      [22.2, -14.0],
    ];
    for (const [gx, gz] of gardenCypresses) {
      tryPlaceCypress(gx, gz, 0.74, 0.90, 2.5, true, true);
    }
    // 4. Framing NE Basilica Courtyard outer walls & Temple Precinct North / West outer walls + West Palaestra
    const landmarkCypresses: Array<[number, number]> = [
      // Temple Precinct North & West outer walls
      [-23.5, -42.8], [-17.5, -43.2], [-11.5, -43.0], [-5.2, -43.2], [1.0, -43.0], [6.8, -43.0],
      [-28.5, -38.5], [-28.5, -32.0], [-28.5, -25.5], [-34.5, -35.5], [-34.5, -27.5],
      [-37.5, -20.0], [-32.0, -16.5],
      // NE Basilica Courtyard flanking groves
      [9.4, -46.5], [9.4, -53.0], [16.5, -58.5], [23.0, -58.8], [29.5, -58.5],
      [37.2, -53.5], [37.2, -47.0], [37.2, -42.2],
      // South-West & South-East formal bathhouse framing
      [-20.5, 13.8], [-10.0, 14.5], [10.5, 14.5], [22.0, 12.8], [31.5, -9.8],
    ];
    for (const [lx, lz] of landmarkCypresses) {
      if (cypressList.length >= 56) break;
      tryPlaceCypress(lx, lz, 0.80, 1.24, 3.6, false, false);
    }

    // --- B. ENGLISH OAKS (~110 instances): Hero Somerset Framing Oaks + Rolling Cotswold Woodland Groves ---
    const heroOaks: Array<[number, number]> = [
      // North & North-West Lansdown hills rising behind Temple of Sulis Minerva
      [-36, -54], [-18, -58], [0, -64], [-48, -48], [-64, -34], [-66, -14],
      [-58, -64], [-28, -74], [12, -74], [34, -74],
      // East Bathwick hills rising beyond the River Avon & 3-arch Roman Bridge
      [82, -56], [88, -16], [80, 6], [74, 30], [92, -6], [106, -20], [104, -56],
      // South Beechen Cliff banks across the sweeping River Avon
      [42, 62], [10, 74], [-28, 78], [-68, 86], [-108, 92],
      // Near-ground picturesque pastures framing Aquae Sulis (clear of buildings & roads!)
      [-34, 18], [-14, 22], [14, 22], [-48, 8], [-58, 22], [-24, -18],
    ];
    for (const [ox, oz] of heroOaks) {
      tryPlaceOak(ox, oz, 0.88, 1.32, 7.8);
    }

    // Organic woodland grove clusters across rolling Somerset hills (R = 52..155m)
    const groveCenters: Array<[number, number, number]> = [
      [-92, -96, 28], [-22, -108, 30], [28, -112, 26], [108, -96, 28],
      [118, -12, 28], [102, 54, 30], [32, 102, 32], [-46, 112, 30],
      [-118, 24, 28], [-112, -46, 28], [-76, 18, 22], [86, -74, 22],
    ];
    for (const [gx, gz, rad] of groveCenters) {
      let placedInGrove = 0;
      for (let attempt = 0; attempt < 26 && placedInGrove < 6 && oakList.length < 110; attempt++) {
        const ang = rand() * Math.PI * 2;
        const dist = Math.sqrt(rand()) * rad;
        if (tryPlaceOak(gx + Math.cos(ang) * dist, gz + Math.sin(ang) * dist, 0.75, 1.35, 8.2)) {
          placedInGrove++;
        }
      }
    }
    // Fill remaining scattered hillside oaks up to 110
    for (let attempt = 0; attempt < 420 && oakList.length < 110; attempt++) {
      const ang = rand() * Math.PI * 2;
      const dist = 48 + Math.sqrt(rand()) * 108;
      const ox = -6 + Math.cos(ang) * dist;
      const oz = -15 + Math.sin(ang) * dist;
      tryPlaceOak(ox, oz, 0.75, 1.35, 8.5);
    }

    // --- C. WEEPING WILLOWS (~28 instances): Gracefully Lining Both Banks of the Winding River Avon ---
    for (let i = 0; i < 92 && willowList.length < 28; i++) {
      const frac = 0.06 + (i / 91) * 0.88;
      const sIdx = Math.min(riverSamples.length - 1, Math.floor(frac * (riverSamples.length - 1)));
      const s = riverSamples[sIdx];
      const bankSign = i % 2 === 0 ? 1.0 : -1.0; // +1 = West/Inner bank, -1 = East/Outer bank
      const lateral = randRange(12.2, 14.8);
      const wx = s.x + s.nxWest * bankSign * lateral + randRange(-1.0, 1.0);
      const wz = s.z + s.nzWest * bankSign * lateral + randRange(-1.0, 1.0);

      // Strictly clear of the 3-arch Roman Bridge (Z in [-39.5..-24.5]) & West Stone Quay/Wharf (side > 0, Z in [-20.5..+14])
      if (wz >= -39.5 && wz <= -24.5 && wx >= 34.0 && wx <= 72.0) continue;
      if (bankSign > 0 && wz >= -20.5 && wz <= 14.0 && wx >= 30.0 && wx <= 56.0) continue;
      if (isBlockedByTownOrRoad(wx, wz, 2.5)) continue;
      if (!farEnough(willowList, wx, wz, 8.8)) continue;

      const hit = raycastLandscape(wx, wz);
      if (!hit) continue;
      if (hit.matName !== 'SomersetRiverbank' && hit.matName !== 'SomersetGrass') continue;
      if (hit.y < -1.75 || hit.y > -0.22) continue;

      const sc = randRange(0.85, 1.25);
      willowList.push({
        x: wx,
        y: hit.y - 0.10,
        z: wz,
        rotY: rand() * Math.PI * 2,
        sx: sc * randRange(0.92, 1.08),
        sy: sc * randRange(0.92, 1.08),
        sz: sc * randRange(0.92, 1.08),
        tiltX: randRange(-0.04, 0.04),
        tiltZ: randRange(-0.04, 0.04),
      });
    }

    // --- D. HEDGEROW BUSHES (~95 instances): Woodland Edge Undergrowth, Roman Gardens & Hedgerow Lines ---
    const tryPlaceBush = (
      x: number,
      z: number,
      minScale = 0.75,
      maxScale = 1.45,
      minSpace = 2.0,
      allowGarden = false,
      roadSafe = false
    ): boolean => {
      if (!roadSafe && isBlockedByTownOrRoad(x, z, 1.1, allowGarden)) return false;
      const rv = queryRiver(x, z);
      if (rv.dist < 13.8) return false;
      if (!farEnough(bushList, x, z, minSpace)) return false;
      const hit = raycastLandscape(x, z);
      if (!hit || hit.matName !== 'SomersetGrass' || hit.y < -0.55 || hit.ny < 0.70) return false;
      const s = randRange(minScale, maxScale);
      bushList.push({
        x,
        y: hit.y - 0.05,
        z,
        rotY: rand() * Math.PI * 2,
        sx: s * randRange(0.90, 1.15),
        sy: s * randRange(0.85, 1.10),
        sz: s * randRange(0.90, 1.15),
        tiltX: randRange(-0.04, 0.04),
        tiltZ: randRange(-0.04, 0.04),
      });
      return true;
    };

    // 1. Formal SE Thermal Garden parterre hedges & Bathhouse garden borders (~25 bushes)
    const gardenBushes: Array<[number, number]> = [
      [27.4, -21.2], [28.8, -21.2], [27.4, -19.8], [28.8, -19.8],
      [27.4, -15.2], [28.8, -15.2], [27.4, -13.8], [28.8, -13.8],
      [18.6, -14.0], [20.4, -14.0],
      // Flanking West Fosse Way verge & Temple/Basilica/Palaestra gardens
      [14.0, -37.8], [29.0, -37.8], [14.0, -26.2], [24.0, -26.2], [33.5, -26.2],
      [-21.0, -42.5], [-8.5, -42.5], [4.0, -42.5], [-28.0, -35.0], [-28.0, -28.8],
      [-35.0, -14.0], [-23.0, -14.5], [16.0, 11.2], [-15.0, 13.0], [-36.0, 13.0],
    ];
    for (const [bx, bz] of gardenBushes) {
      const inSeGarden = bx >= 15.0 && bx <= 31.2 && bz >= -22.2 && bz <= -12.8;
      tryPlaceBush(bx, bz, inSeGarden ? 0.62 : 0.78, inSeGarden ? 0.84 : 1.15, 1.5, inSeGarden, true);
    }
    // 2. Roadside hedgerow lines along East Fosse Way (~20 bushes)
    for (let i = 0; i < 12 && bushList.length < 48; i++) {
      const t = 0.12 + i * 0.075;
      const pt = fosseEastCurve.getPointAt(Math.min(0.96, t));
      const tan = fosseEastCurve.getTangentAt(Math.min(0.96, t));
      const nx = -tan.z;
      const nz = tan.x;
      const off = randRange(5.8, 7.6);
      tryPlaceBush(pt.x + nx * off, pt.z + nz * off, 0.82, 1.35, 2.6, false, true);
      tryPlaceBush(pt.x - nx * off, pt.z - nz * off, 0.82, 1.35, 2.6, false, true);
    }
    // 3. Woodland edge undergrowth clustered naturally around English Oaks (~47 bushes -> total ~95)
    for (let attempt = 0; attempt < 260 && bushList.length < 95 && oakList.length > 0; attempt++) {
      const oak = oakList[Math.floor(rand() * oakList.length)];
      const ang = rand() * Math.PI * 2;
      const dist = randRange(3.2, 8.8);
      tryPlaceBush(oak.x + Math.cos(ang) * dist, oak.z + Math.sin(ang) * dist, 0.75, 1.45, 2.4);
    }

    // --- E. RIVER AVON REEDS & CATTAILS (~130 instances): Lush Marshy Bank Clumps ---
    for (let attempt = 0; attempt < 560 && reedList.length < 130; attempt++) {
      // Cluster reeds organically along shallow marshy reaches on both riverbanks
      const frac = 0.05 + rand() * 0.90;
      const sIdx = Math.min(riverSamples.length - 1, Math.floor(frac * (riverSamples.length - 1)));
      const s = riverSamples[sIdx];
      const bankSign = rand() < 0.5 ? 1.0 : -1.0;
      const lateral = randRange(10.6, 12.2);
      const rx = s.x + s.nxWest * bankSign * lateral + randRange(-0.7, 0.7);
      const rz = s.z + s.nzWest * bankSign * lateral + randRange(-0.7, 0.7);

      // Strictly clear of the West stone quay & timber wharf/barge AND bridge piers/abutments!
      if (bankSign > 0 && rz >= -19.8 && rz <= 13.8 && rx >= 32.0 && rx <= 56.0) continue;
      if (rz >= -37.5 && rz <= -26.5 && rx >= 36.0 && rx <= 70.0) continue;
      if (!farEnough(reedList, rx, rz, 1.15)) continue;

      const hit = raycastLandscape(rx, rz);
      if (!hit || hit.matName !== 'SomersetRiverbank') continue;
      if (hit.y < -2.26 || hit.y > -1.70) continue;

      const sc = randRange(0.80, 1.35);
      reedList.push({
        x: rx,
        y: hit.y - 0.03,
        z: rz,
        rotY: rand() * Math.PI * 2,
        sx: sc * randRange(0.88, 1.14),
        sy: sc * randRange(0.86, 1.18),
        sz: sc * randRange(0.88, 1.14),
        tiltX: randRange(-0.06, 0.06),
        tiltZ: randRange(-0.06, 0.06),
      });
    }

    // 5. Build GPU-Instanced Meshes for all 5 species (~9 draw calls total for ~418 plants!)
    this.mountInstancedSpecies('tree_oak', oakList);
    this.mountInstancedSpecies('tree_cypress', cypressList);
    this.mountInstancedSpecies('tree_willow', willowList);
    this.mountInstancedSpecies('bush_hedgerow', bushList);
    this.mountInstancedSpecies('river_reeds', reedList);
  }

  /**
   * Generates a smooth subdivided flowing water ribbon BufferGeometry matching the carved River Avon
   * riverbed inside `bath_somerset_landscape.glb` (Y = -2.15, half-width = 11.8m, ~180 x 10 segments).
   */
  private buildRiverAvonMesh(curve: THREE.CatmullRomCurve3, waterY: number): void {
    const rawPts = curve.getSpacedPoints(360);
    // Clip cleanly inside the [-164.6..+164.6] sculpted terrain bounds so zero water overhangs the world edge
    const clipped: THREE.Vector3[] = [];
    for (const p of rawPts) {
      if (p.x >= -164.6 && p.x <= 164.6 && p.z >= -164.6 && p.z <= 164.6) {
        clipped.push(p);
      }
    }
    if (clipped.length < 4) return;

    const lengthSegs = 180;
    const crossSegs = 10;
    const halfWidth = 11.8;

    // Resample clipped centerline into exact lengthSegs + 1 stations with uniform arc-length UVs
    const clippedCurve = new THREE.CatmullRomCurve3(clipped, false, 'centripetal', 0.5);
    const stations = clippedCurve.getSpacedPoints(lengthSegs);

    const stride = crossSegs + 1;
    const vertCount = (lengthSegs + 1) * stride;
    const positions = new Float32Array(vertCount * 3);
    const normals = new Float32Array(vertCount * 3);
    const uvs = new Float32Array(vertCount * 2);
    const indices: number[] = [];

    let arcLen = 0;
    for (let i = 0; i <= lengthSegs; i++) {
      const c = stations[i];
      if (i > 0) {
        arcLen += Math.hypot(c.x - stations[i - 1].x, c.z - stations[i - 1].z);
      }
      const pPrev = stations[Math.max(0, i - 1)];
      const pNext = stations[Math.min(lengthSegs, i + 1)];
      let tx = pNext.x - pPrev.x;
      let tz = pNext.z - pPrev.z;
      const tLen = Math.hypot(tx, tz) || 1;
      tx /= tLen;
      tz /= tLen;
      // Right/West lateral axis perpendicular to downstream tangent (tx, 0, tz): (-tz, 0, tx)
      const rx = -tz;
      const rz = tx;
      const vCoord = arcLen / 18.0;

      for (let j = 0; j <= crossSegs; j++) {
        const uCoord = j / crossSegs;
        const offset = (uCoord - 0.5) * 2.0 * halfWidth;
        const vIdx = i * stride + j;

        positions[vIdx * 3] = c.x + rx * offset;
        positions[vIdx * 3 + 1] = waterY;
        positions[vIdx * 3 + 2] = c.z + rz * offset;

        normals[vIdx * 3] = 0;
        normals[vIdx * 3 + 1] = 1;
        normals[vIdx * 3 + 2] = 0;

        uvs[vIdx * 2] = uCoord;
        uvs[vIdx * 2 + 1] = vCoord;
      }
    }

    for (let i = 0; i < lengthSegs; i++) {
      for (let j = 0; j < crossSegs; j++) {
        const a = i * stride + j;
        const b = (i + 1) * stride + j;
        const c = (i + 1) * stride + (j + 1);
        const d = i * stride + (j + 1);
        // Upward (+Y) triangle winding matching (right x tangent) = +Y
        indices.push(a, d, b);
        indices.push(d, c, b);
      }
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(normals, 3));
    geo.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
    geo.setIndex(indices);
    geo.computeBoundingBox();
    geo.computeBoundingSphere();

    this.riverAvonMat = createRiverAvonMaterial(this.assets.causticsTex);
    const riverMesh = new THREE.Mesh(geo, this.riverAvonMat);
    riverMesh.name = 'RiverAvonWater';
    riverMesh.receiveShadow = false;
    riverMesh.castShadow = false;
    this.landscapeGroup.add(riverMesh);
  }

  /**
   * Converts every sub-mesh (trunk bark + alpha-cutout leaf cards) of an organic vegetation .glb
   * into a single GPU-instanced `THREE.InstancedMesh` added to `this.landscapeGroup`.
   */
  private mountInstancedSpecies(
    modelName: ArchModelName,
    transforms: Array<{
      x: number;
      y: number;
      z: number;
      rotY: number;
      sx: number;
      sy: number;
      sz: number;
      tiltX: number;
      tiltZ: number;
    }>
  ): void {
    if (transforms.length === 0) return;
    const template = this.assets.cloneModel(modelName);
    template.updateMatrixWorld(true);

    const subMeshes: THREE.Mesh[] = [];
    template.traverse((obj) => {
      if (obj instanceof THREE.Mesh) subMeshes.push(obj);
    });
    if (subMeshes.length === 0) return;

    const dummyMat = new THREE.Matrix4();
    const pos = new THREE.Vector3();
    const quat = new THREE.Quaternion();
    const euler = new THREE.Euler(0, 0, 0, 'YXZ');
    const scale = new THREE.Vector3();

    for (const sub of subMeshes) {
      const geo = sub.geometry.clone();
      if (!sub.matrixWorld.equals(new THREE.Matrix4())) {
        geo.applyMatrix4(sub.matrixWorld);
      }
      const inst = new THREE.InstancedMesh(geo, sub.material, transforms.length);
      inst.name = `${modelName}_${sub.name || 'part'}`;
      inst.castShadow = sub.castShadow;
      inst.receiveShadow = sub.receiveShadow;

      for (let i = 0; i < transforms.length; i++) {
        const t = transforms[i];
        pos.set(t.x, t.y, t.z);
        euler.set(t.tiltX, t.rotY, t.tiltZ);
        quat.setFromEuler(euler);
        scale.set(t.sx, t.sy, t.sz);
        dummyMat.compose(pos, quat, scale);
        inst.setMatrixAt(i, dummyMat);
      }
      inst.instanceMatrix.needsUpdate = true;
      inst.computeBoundingSphere();
      this.landscapeGroup.add(inst);
    }
  }

  private buildSubterraneanProps(): void {
    const H = 2.65;

    // Colliders matching the exact brick pilae stacks & stone column drums inside bath_subterranean_hypocaust.glb
    const brickPilaeCoords: Array<[number, number]> = [
      [-28.4, -4.6], [-27.0, -4.6], [-25.6, -4.6],
      [-28.4, -3.2], [-27.0, -3.2], [-25.6, -3.2],
      [-33.6,  4.6], [-32.2,  4.6], [-30.8,  4.6], [-29.4,  4.6],
      [-33.6,  3.2], [-32.2,  3.2], [-30.8,  3.2],
    ];
    const stoneDrumCoords: Array<[number, number]> = [
      [-25.6, -1.6], [-25.6, 1.6], [-29.4, 3.2], [-30.2, -4.6],
    ];
    for (const [px, pz] of [...brickPilaeCoords, ...stoneDrumCoords]) {
      this.colliders.push({ x: px, z: pz, r: 0.38, yMin: SUB_Y - 0.5, yMax: SUB_Y + H });
    }

    // Hero Interactive Hypocaust Furnace (.glb) recessed into the West arched Bath-stone flue facing East (+X)
    const furnace = this.assets.cloneModel('hypocaust_furnace');
    furnace.position.set(-33.6, SUB_Y, 0.0);
    furnace.rotation.y = Math.PI / 2;
    this.subGroup.add(furnace);
    this.fireboxDoor = furnace.getObjectByName('FireboxDoor') ?? undefined;
    this.bellowsTop = furnace.getObjectByName('BellowsTop') ?? undefined;
    this.colliders.push({ x: -33.8, z: 0.0, r: 1.35, yMin: SUB_Y - 0.5, yMax: SUB_Y + H });

    // Oak Firewood Bundle Stack (North-West of Hypocaust work floor)
    for (let i = 0; i < 6; i++) {
      const bundle = this.assets.cloneModel('firewood_bundle');
      const row = Math.floor(i / 3);
      const col = i % 3;
      bundle.position.set(-31.8 + col * 0.42 - row * 0.10, SUB_Y + 0.16 + row * 0.25, -3.4);
      bundle.rotation.y = (i % 2) * 0.18 - 0.08;
      this.subGroup.add(bundle);
    }

    // Underground Contraband & Wax-Sealed Contract Table (South-East of Hypocaust work floor)
    const table = this.assets.cloneModel('linen_stand');
    table.position.set(-27.2, SUB_Y, 3.2);
    table.rotation.y = Math.PI;
    for (let i = 0; i < 3; i++) {
      const t = table.getObjectByName(`TowelStack_${i}`);
      if (t) t.visible = false;
    }
    this.subGroup.add(table);
    this.colliders.push({ x: -27.2, z: 3.2, r: 0.65, yMin: SUB_Y - 0.5, yMax: SUB_Y + 2.0 });

    const scroll = this.assets.cloneModel('contract_scroll');
    scroll.position.set(-27.0, SUB_Y + 0.98, 3.18);
    scroll.rotation.y = 0.4;
    this.subGroup.add(scroll);
    this.contractScrollMesh = scroll;

    const hemlockStash = this.assets.cloneModel('tool_hemlock');
    hemlockStash.position.set(-27.48, SUB_Y + 0.99, 3.24);
    this.subGroup.add(hemlockStash);

    // Hanging Roman Oil Lamps in the West Hypocaust & Praefurnium
    this.placeOilLamp(-27.2, SUB_Y + H, 2.8, 0.72, true);
    this.placeOilLamp(-31.4, SUB_Y + H, -3.1, 0.72, true);
    this.placeOilLamp(-26.8, SUB_Y + H, 0.0, 0.66, true);
    this.placeOilLamp(-29.8, SUB_Y + H, 0.0, 0.66, true);

    // Warm glowing sconces along Tunnel A, the Roman Great Drain Culvert (Tunnel B), and Tunnel C
    const sconceMat = new THREE.MeshBasicMaterial({ color: 0xffb35c });
    const tunnelSconces: Array<[number, number, number]> = [
      [-18.0, -1.9 + 2.0, 10.7],   // Tunnel A ramp mid
      [-25.8, SUB_Y + 2.2, 8.5],   // Tunnel A/B junction
      [-12.0, SUB_Y + 2.2, 12.9],  // Great Drain West-Mid
      [  0.0, SUB_Y + 2.2, 12.9],  // Great Drain Center beneath Great Bath!
      [ 10.8, -1.9 + 2.0, 12.9],   // Tunnel B ramp mid
      [-30.0, -1.9 + 2.0, -7.5],   // Tunnel C ramp mid
    ];
    for (const [sx, sy, sz] of tunnelSconces) {
      this.subBatch.add(new THREE.SphereGeometry(0.11, 8, 8), sconceMat, sx, sy, sz, 0, 0, 0, false, false);
      this.addFlameBillboard(sx, sy + 0.14, sz, 0.24, true);
    }
  }

  private buildPools(): void {
    const jetMat = new THREE.MeshStandardMaterial({
      color: 0x8de0cf,
      transparent: true,
      opacity: 0.72,
      roughness: 0.12,
    });

    for (const rect of POOLS) {
      const w = rect.maxX - rect.minX;
      const d = rect.maxZ - rect.minZ;
      const cx = (rect.minX + rect.maxX) * 0.5;
      const cz = (rect.minZ + rect.maxZ) * 0.5;

      // Authentic Aquae Sulis mineral water shader (emerald-jade Great Bath, pale aqua Circular Bath, etc.)
      const isCircle = Boolean(rect.circle);
      const waterMat = createRomanWaterMaterial(this.assets.causticsTex, rect.waterStyle, isCircle);
      waterMat.uniforms.uTempNorm.value = Math.min(1, Math.max(0, (rect.targetTemp - 14) / 34));

      const waterGeo = rect.circle
        ? new THREE.CircleGeometry(rect.circle.radius - 0.03, 36)
        : new THREE.PlaneGeometry(w - 0.06, d - 0.06, rect.id === 'impluvium' ? 32 : 18, rect.id === 'impluvium' ? 20 : 18);

      const waterMesh = new THREE.Mesh(waterGeo, waterMat);
      waterMesh.rotation.x = -Math.PI / 2;
      waterMesh.position.set(rect.circle ? rect.circle.cx : cx, rect.waterY, rect.circle ? rect.circle.cz : cz);
      this.upperGroup.add(waterMesh);

      // Seamless water extension into the South semicircular apse of the West Caldarium!
      let extraWaterMesh: THREE.Mesh | undefined;
      if (rect.id === 'caldarium_east') {
        const apseGeo = new THREE.CircleGeometry(2.54, 24, Math.PI, Math.PI);
        extraWaterMesh = new THREE.Mesh(apseGeo, waterMat);
        extraWaterMesh.rotation.x = -Math.PI / 2;
        extraWaterMesh.position.set(-29.0, rect.waterY, 6.2);
        this.upperGroup.add(extraWaterMesh);
      }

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
        extraWaterMesh,
        waterMat,
      };

      // Animated Thermal Inflow Jets (Great Bath NW oblique fountain + Circular Bath cold spout)
      if (rect.id === 'impluvium') {
        const spout = this.assets.cloneModel('lion_spout');
        spout.position.set(-9.18, 0.78, -4.32);
        spout.rotation.y = Math.PI * 0.25; // angled diagonally SE into the Great Bath (authentic 39-deg orientation!)
        const jet = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.095, 1.35, 10), jetMat);
        jet.position.set(-8.82, 0.24, -3.96);
        jet.rotation.order = 'YXZ';
        jet.rotation.y = Math.PI * 0.25;
        jet.rotation.x = 0.42;
        this.upperGroup.add(spout, jet);
        runtime.waterJet = jet;
      } else if (rect.id === 'frigidarium') {
        const spout = this.assets.cloneModel('lion_spout');
        spout.position.set(-22.62, 0.62, 0.0);
        spout.rotation.y = Math.PI / 2;
        const jet = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.068, 0.95, 10), jetMat);
        jet.position.set(-22.25, 0.22, 0.0);
        jet.rotation.z = -0.38;
        this.upperGroup.add(spout, jet);
        runtime.waterJet = jet;
      }

      // Interactive Bronze Aqueduct Sluice Valves
      if (rect.id === 'impluvium' || rect.id === 'frigidarium' || rect.id === 'tepidarium') {
        const valve = this.assets.cloneModel('aqueduct_valve');
        if (rect.id === 'impluvium') {
          // Beside the Mendip lead supply channel feeding the Great Bath NW corner from the Sacred Spring!
          valve.position.set(-10.85, 0.0, -5.85);
          valve.rotation.y = Math.PI * 0.25;
        } else if (rect.id === 'frigidarium') {
          valve.position.set(-15.5, 0.0, -4.4);
          valve.rotation.y = 0;
        } else {
          valve.position.set(16.8, 0.0, 4.6);
          valve.rotation.y = Math.PI;
        }
        this.upperGroup.add(valve);
        runtime.valveWheel = valve.getObjectByName('ValveWheel') ?? valve;
        this.interactables.push({
          id: `valve_${rect.id}`,
          kind: 'valve',
          label: `${rect.name} Thermal Sluice Valve`,
          position: valve.position.clone().add(new THREE.Vector3(0, 0.65, 0)),
          radius: 2.35,
          refId: rect.id,
        });
      }

      this.pools.set(rect.id, runtime);
    }

    // 6th Aquae Sulis Water Body: THE SACRED SPRING (King's Spring 46°C Octagonal Thermal Reservoir!)
    this.sacredSpringWaterMat = createRomanWaterMaterial(this.assets.causticsTex, 'sacred_spring_teal', false);
    this.sacredSpringWaterMat.uniforms.uTempNorm.value = 1.0;
    this.sacredSpringWaterMat.uniforms.uClarity.value = 0.88;
    const springMesh = new THREE.Mesh(new THREE.PlaneGeometry(7.52, 6.72, 20, 20), this.sacredSpringWaterMat);
    springMesh.rotation.x = -Math.PI / 2;
    springMesh.position.set(-12.0, -0.35, -18.6);
    this.upperGroup.add(springMesh);

    // Animated geothermal thermal rush pouring out through the arched brick Spring Overflow Culvert!
    const overflowJet = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 0.95, 10), jetMat);
    overflowJet.position.set(-8.12, -0.05, -18.6);
    overflowJet.rotation.z = Math.PI * 0.42;
    this.upperGroup.add(overflowJet);
    this.springOverflowJet = overflowJet;
  }

  private buildDoors(): void {
    const bronze = this.assets.materials.antiqueBronze;
    const iron = this.assets.materials.forgedIron;

    for (const spec of DOORS) {
      const doorGroup = new THREE.Group();
      doorGroup.position.set(spec.x, spec.y, spec.z);
      doorGroup.rotation.y = spec.rotY;

      let pivot: THREE.Object3D;
      let pivotRight: THREE.Object3D | undefined;
      let barMesh: THREE.Object3D | undefined;

      if (spec.isEntranceGate) {
        // Monumental Twin-Leaf Roman Bronze Grille Gate fitting the 3.6m Temple Precinct East Archway!
        const leafW = 1.72;
        const leafH = 3.15;
        const buildGateLeaf = (dir: number): THREE.Group => {
          const leafPivot = new THREE.Group();
          leafPivot.position.set(dir * -1.75, 0, 0);
          const buildBar = (w: number, h: number, d: number, lx: number, ly: number, mat: THREE.Material) => {
            const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
            m.position.set(dir * lx, ly, 0);
            m.castShadow = true;
            m.receiveShadow = true;
            leafPivot.add(m);
          };
          // Outer bronze frame rails
          buildBar(0.10, leafH, 0.10, 0.05, leafH * 0.5, bronze);
          buildBar(0.10, leafH, 0.10, leafW - 0.05, leafH * 0.5, bronze);
          buildBar(leafW, 0.12, 0.12, leafW * 0.5, 0.10, bronze);
          buildBar(leafW, 0.12, 0.12, leafW * 0.5, 1.55, bronze);
          buildBar(leafW, 0.12, 0.12, leafW * 0.5, leafH - 0.06, bronze);
          // Vertical forged-iron spear pickets
          for (let i = 1; i <= 5; i++) {
            buildBar(0.045, leafH - 0.16, 0.045, (leafW / 6) * i, leafH * 0.5, iron);
          }
          return leafPivot;
        };
        pivot = buildGateLeaf(1);
        pivotRight = buildGateLeaf(-1);
        doorGroup.add(pivot, pivotRight);
      } else {
        const frame = this.assets.cloneModel('roman_door_frame');
        doorGroup.add(frame);

        pivot = new THREE.Group();
        pivot.position.set(-spec.width * 0.49, 0, 0);
        const leaf = this.assets.cloneModel('roman_door_leaf');
        pivot.add(leaf);
        doorGroup.add(pivot);

        if (spec.barrable) {
          barMesh = this.assets.cloneModel('door_bar');
          barMesh.position.set(1.22, 0.92, 0.34);
          barMesh.rotation.z = Math.PI / 2 - 0.14;
          doorGroup.add(barMesh);
        }
      }

      this.upperGroup.add(doorGroup);

      const runtime: DoorRuntime = {
        spec,
        pivot,
        pivotRight,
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
        radius: spec.isEntranceGate ? 3.2 : 2.4,
        refId: spec.id,
      });

      if (spec.barrable) {
        // Transform exterior locking bar offset (lx=+0.85, lz=+0.42) into world space using spec.rotY!
        const cosR = Math.cos(spec.rotY);
        const sinR = Math.sin(spec.rotY);
        const barWorldX = spec.x + 0.85 * cosR + 0.42 * sinR;
        const barWorldZ = spec.z - 0.85 * sinR + 0.42 * cosR;
        this.interactables.push({
          id: `${spec.id}_bar`,
          kind: 'door_bar',
          label: 'Caldarium Exterior Timber Bar',
          position: new THREE.Vector3(barWorldX, spec.y + 1.25, barWorldZ),
          radius: 2.35,
          refId: spec.id,
        });
      }
    }
  }

  private buildPropsAndFixtures(): void {
    // 1. Register exact colliders for Great Bath piers, Drinking Pedestal, Temple Altar, Tholos & Portico Columns!
    for (const [cx, cz] of COLUMN_POSITIONS) {
      if (cx === -7.2 && cz === -32.0) {
        // Temple Precinct Sacrificial Altar
        this.colliders.push({ x: cx, z: cz, r: 1.35, yMin: -0.5, yMax: 2.5 });
      } else if (cx === 1.5 && cz === -32.0) {
        // Circular Peripteral Tholos Shrine
        this.colliders.push({ x: cx, z: cz, r: 3.15, yMin: -0.5, yMax: 6.5 });
      } else if (cx === 0.0 && cz === -5.15) {
        // Great Bath North Drinking Pedestal
        this.colliders.push({ x: cx, z: cz, r: 0.72, yMin: -0.5, yMax: 2.5 });
      } else {
        // Great Bath stepped masonry piers
        this.colliders.push({ x: cx, z: cz, r: 0.62, yMin: -0.5, yMax: 6.0 });
        this.addContactShadow(cx, UPPER_Y, cz, 0.86, 0.86);
      }
    }

    // Temple Precinct North & East Portico columns + Temple raised podium columns
    for (const cx of [-21.0, -17.5, -14.0, -10.5, -7.0, -3.5, 0.0, 3.5]) {
      this.colliders.push({ x: cx, z: -37.0, r: 0.34, yMin: -0.5, yMax: 5.0 });
    }
    for (const cz of [-37.0, -34.4, -29.6, -26.8]) {
      this.colliders.push({ x: 5.2, z: cz, r: 0.34, yMin: -0.5, yMax: 5.0 });
    }
    for (const fz of [-35.45, -33.15, -30.85, -28.55]) {
      this.colliders.push({ x: -15.35, z: fz, r: 0.44, yMin: 1.5, yMax: 9.5 });
    }
    this.colliders.push({ x: -17.25, z: -35.45, r: 0.44, yMin: 1.5, yMax: 9.5 });
    this.colliders.push({ x: -17.25, z: -28.55, r: 0.44, yMin: 1.5, yMax: 9.5 });

    // 2. Sculpted Classical Marble Statues & Busts in authentic niches (Circular Bath, East Baths, Great Bath!)
    const statues: Array<{ x: number; y: number; z: number; rotY: number; bust?: boolean; scale?: number }> = [
      // Circular Bath North & South wall alcoves
      { x: -19.2, y: 0.0, z: -5.05, rotY: 0, scale: 0.85 },
      { x: -19.2, y: 0.0, z: 5.05, rotY: Math.PI, scale: 0.85 },
      // East Baths North Apse plinth statue
      { x: 20.4, y: 0.48, z: -8.12, rotY: 0, scale: 0.82 },
      // Great Bath East & West schola flanking busts
      { x: -13.1, y: 0.0, z: -4.2, rotY: Math.PI / 2, bust: true, scale: 0.92 },
      { x: 13.1, y: 0.0, z: -4.2, rotY: -Math.PI / 2, bust: true, scale: 0.92 },
    ];
    for (const st of statues) {
      const m = this.assets.cloneModel(st.bust ? 'bust_imperial' : 'statue_classical');
      m.position.set(st.x, st.y, st.z);
      m.rotation.y = st.rotY;
      m.scale.setScalar(st.scale ?? 0.82);
      this.upperGroup.add(m);
      this.addContactShadow(st.x, st.y, st.z, 0.55, 0.55);
      this.colliders.push({ x: st.x, z: st.z, r: 0.45, yMin: st.y - 0.4, yMax: st.y + 2.5 });
    }

    // 3. Gaius's Architect Dais inside Great Bath South-Central Rectangular Exedra (X[-2.55..2.55], Z[8.85..10.95])
    const daisBust = this.assets.cloneModel('bust_imperial');
    daisBust.position.set(1.85, GAIUS_DAIS.topY, 10.25);
    daisBust.rotation.y = -Math.PI * 0.78;
    this.upperGroup.add(daisBust);

    const desk = this.assets.cloneModel('linen_stand');
    desk.position.set(-1.25, GAIUS_DAIS.topY, 9.65);
    desk.rotation.y = Math.PI;
    for (let i = 0; i < 3; i++) {
      const t = desk.getObjectByName(`TowelStack_${i}`);
      if (t) t.visible = false;
    }
    this.upperGroup.add(desk);
    const ledgerScroll = this.assets.cloneModel('contract_scroll');
    ledgerScroll.position.set(-1.25, GAIUS_DAIS.topY + 0.98, 9.65);
    this.upperGroup.add(ledgerScroll);
    this.colliders.push({ x: -1.25, z: 9.65, r: 0.55, yMin: 0, yMax: 2.0 });

    // 4. Apodyterium Wooden Cubby Racks inside Great Bath North-Central Exedra (Z = -10.35, facing South +Z!)
    let slotCounter = 0;
    for (const rackSpec of CUBBY_RACKS) {
      const rack = this.assets.cloneModel('cubby_rack');
      rack.position.set(rackSpec.x, UPPER_Y, rackSpec.z);
      rack.rotation.y = rackSpec.rotY;
      this.upperGroup.add(rack);
      this.addContactShadow(rackSpec.x, UPPER_Y, rackSpec.z + 0.14, 0.78, 0.48);
      this.colliders.push({ x: rackSpec.x, z: rackSpec.z, r: 0.52, yMin: -0.5, yMax: 2.5 });

      for (let s = 0; s < 2; s++) {
        const purseNode = rack.getObjectByName(`LootPurse_${s}`) ?? undefined;
        if (purseNode) purseNode.visible = false;
        const cId = `cubby_${rackSpec.index}_${s}`;
        const worldPos = new THREE.Vector3(
          rackSpec.x + (s === 0 ? -0.36 : 0.36),
          1.05,
          rackSpec.z + 0.45
        );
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
          label: `Apodyterium Changing Cubby #${slotCounter}`,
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

    // 5. Classical Stone & Marble Benches across the Great Bath Schola, Circular Bath & Caldarium
    const benches: Array<[number, number, number]> = [
      [-12.2, -2.8, Math.PI / 2],
      [ 12.2, -2.8, -Math.PI / 2],
      [ -4.2, -7.8, 0],
      [  4.2, -7.8, 0],
      [ -4.2,  7.8, Math.PI],
      [  4.2,  7.8, Math.PI],
      [-23.2, -3.4, Math.PI / 2],
      [-23.2,  3.4, Math.PI / 2],
      [-25.6,  3.8, -Math.PI / 2],
    ];
    for (const [bx, bz, rot] of benches) {
      const b = this.assets.cloneModel('bench_marble');
      b.position.set(bx, UPPER_Y, bz);
      b.rotation.y = rot;
      this.upperGroup.add(b);
      this.addContactShadow(bx, UPPER_Y, bz, 0.95, 0.48);
      this.colliders.push({ x: bx, z: bz, r: 0.65, yMin: -0.5, yMax: 1.0 });
    }

    // 6. East Baths (Lucas Bath) Campanian Oil & Strigil Grooming Alcoves
    for (const alc of OIL_ALCOVES) {
      const bench = this.assets.cloneModel('bench_marble');
      bench.position.set(alc.benchX, UPPER_Y, alc.benchZ);
      bench.rotation.y = alc.rotY;
      this.upperGroup.add(bench);
      this.addContactShadow(alc.benchX, UPPER_Y, alc.benchZ, 1.15, 0.55);

      // Position bath oil amphora right alongside the grooming bench, always clear of pool & walls!
      const amphX = alc.id === 'alcove_oil_2' ? alc.benchX + 0.15 : alc.benchX + 1.22;
      const amphZ = alc.id === 'alcove_oil_2' ? alc.benchZ + 1.22 : alc.benchZ;

      const amphora = this.assets.cloneModel('amphora_oil');
      amphora.position.set(amphX, UPPER_Y, amphZ);
      this.upperGroup.add(amphora);
      this.addContactShadow(amphX, UPPER_Y, amphZ, 0.42, 0.42);
      this.colliders.push({ x: amphX, z: amphZ, r: 0.40, yMin: -0.5, yMax: 1.3 });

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
      glow.position.set(amphX, 0.86, amphZ);
      glow.visible = false;
      this.upperGroup.add(glow);

      const state: OilAlcoveState = {
        id: alc.id,
        x: amphX,
        z: amphZ,
        poisoned: false,
        poisonedByPlayer: false,
      };
      this.oilAlcoves.push({ state, mesh: amphora, poisonGlow: glow });
      this.interactables.push({
        id: alc.id,
        kind: 'oil_amphora',
        label: 'Campanian Bath Oil Amphora',
        position: new THREE.Vector3(amphX, 0.75, amphZ),
        radius: 2.2,
        refId: alc.id,
      });
    }

    // 7. Linen Service Stands & Carved Roman Labrum Rinse Basin
    const atriumStand = this.assets.cloneModel('linen_stand');
    atriumStand.position.set(12.2, UPPER_Y, 4.4);
    atriumStand.rotation.y = -Math.PI / 2;
    this.upperGroup.add(atriumStand);
    for (let i = 0; i < 3; i++) {
      const t = atriumStand.getObjectByName(`TowelStack_${i}`);
      if (t) this.atriumLinenStacks.push(t);
    }
    this.addContactShadow(12.2, UPPER_Y, 4.4, 0.92, 0.62);
    this.colliders.push({ x: 12.2, z: 4.4, r: 0.62, yMin: -0.5, yMax: 1.5 });

    const tepStand = this.assets.cloneModel('linen_stand');
    tepStand.position.set(16.2, UPPER_Y, -5.2);
    tepStand.rotation.y = 0;
    this.upperGroup.add(tepStand);
    for (let i = 0; i < 3; i++) {
      const t = tepStand.getObjectByName(`TowelStack_${i}`);
      if (t) this.tepidariumLinenStacks.push(t);
    }
    this.addContactShadow(16.2, UPPER_Y, -5.2, 0.92, 0.62);
    this.colliders.push({ x: 16.2, z: -5.2, r: 0.62, yMin: -0.5, yMax: 1.5 });

    // Classical Lathe Marble Labrum Rinse Basin on Great Bath East Schola (10.8, 0, 2.4)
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
    labrumMesh.position.set(10.85, 0.0, 2.4);
    labrumMesh.castShadow = true;
    labrumMesh.receiveShadow = true;
    const labrumRim = new THREE.Mesh(
      new THREE.TorusGeometry(0.47, 0.025, 10, 24),
      this.assets.materials.antiqueBronze
    );
    labrumRim.rotation.x = Math.PI / 2;
    labrumRim.position.set(10.85, 0.90, 2.4);
    const basinWater = new THREE.Mesh(
      new THREE.CircleGeometry(0.42, 20),
      new THREE.MeshStandardMaterial({ color: 0x26826d, roughness: 0.14, metalness: 0.12 })
    );
    basinWater.rotation.x = -Math.PI / 2;
    basinWater.position.set(10.85, 0.85, 2.4);
    this.upperGroup.add(labrumMesh, labrumRim, basinWater);
    this.addContactShadow(10.85, UPPER_Y, 2.4, 0.62, 0.62);
    this.colliders.push({ x: 10.85, z: 2.4, r: 0.52, yMin: -0.5, yMax: 1.3 });

    // 8. Bronze Pool Skimmer resting along the Great Bath West Schola
    const skimmer = this.assets.cloneModel('tool_skimmer');
    skimmer.position.set(-10.85, 0.72, 2.2);
    skimmer.rotation.x = Math.PI * 0.44;
    skimmer.rotation.z = 0.18;
    this.upperGroup.add(skimmer);
    this.skimmerWorldMesh = skimmer;

    // 9. West Caldarium Bronze Steam Damper Vent (mounted on West box-flue heated wall!)
    const damper = this.assets.cloneModel('steam_damper');
    damper.position.set(-35.38, 1.65, -3.0);
    damper.rotation.y = Math.PI / 2;
    this.upperGroup.add(damper);
    this.damperLever = damper.getObjectByName('DamperLever') ?? undefined;

    // 10. Standing Roman Iron Braziers + Flickering HDR Flames (aligned to lightingShader.ts firelights!)
    const braziers: Array<[number, number, number]> = [
      // Great Bath Hall 4 corners + Gaius Dais flanker
      [-11.4, UPPER_Y, -6.4],
      [ 11.4, UPPER_Y, -6.4],
      [-11.4, UPPER_Y,  6.4],
      [ 11.4, UPPER_Y,  6.4],
      [-2.05, GAIUS_DAIS.topY, 9.2],
      // Sacred Spring viewing galleries
      [ -5.75, UPPER_Y, -16.2],
      [ -9.4, UPPER_Y, -13.6],
      // Temple of Sulis Minerva Cella flanking the gilded cult statue
      [-19.2, 2.0, -33.15],
      [-19.2, 2.0, -30.85],
      // West Caldarium & Circular Domed Laconicum central charcoal brazier
      [-28.0, UPPER_Y, -4.4],
      [-38.4, UPPER_Y,  1.8],
      // East Baths (Lucas Bath) East Apse brazier
      [ 26.2, UPPER_Y, -2.8],
    ];
    for (const [bx, by, bz] of braziers) {
      const br = this.assets.cloneModel('brazier_iron');
      br.position.set(bx, by, bz);
      this.upperGroup.add(br);
      this.addContactShadow(bx, by, bz, 0.52, 0.52);
      this.addFlameBillboard(bx, by + 1.18, bz, 0.36, false);
      this.colliders.push({ x: bx, z: bz, r: 0.36, yMin: by - 0.5, yMax: by + 1.5 });
    }

    // Sacred Flame burning atop the bronze fire-bowl of the Temple Sacrificial Altar (-7.2, 1.94, -32.0)!
    this.addFlameBillboard(-7.2, 2.22, -32.0, 0.58, false);
    this.addFlameBillboard(-7.15, 2.15, -31.95, 0.42, false);

    // Hanging Roman Bronze Oil Lamps suspended cleanly from solid aisle ceilings & vault ribs
    const lamps: Array<[number, number, number]> = [
      [-8.0, 6.85, -6.9],
      [ 8.0, 6.85, -6.9],
      [-8.0, 6.85,  6.9],
      [ 8.0, 6.85,  6.9],
      [-6.5, 5.10, -19.5],
      [-12.0, 5.10, -13.6],
      [-22.2, 5.60, 0.0],
      [-16.2, 5.60, 0.0],
      [ 16.0, 5.60, 0.0],
      [ 24.8, 5.60, 0.0],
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
    this.dustMotes = new SunlitDustMotes(180, softParticleTex);
    this.upperGroup.add(this.dustMotes.points);

    // Subterranean West Hypocaust Furnace mouth roaring fire tongues (faces East +X at -32.98, SUB_Y + 0.92, 0.0!)
    this.addFlameBillboard(-32.98, SUB_Y + 0.92, 0.0, 0.70, true);

    // Volumetric Clerestory & Oculus Sunlight Shafts across Aquae Sulis!
    const addShaft = (topX: number, topY: number, topZ: number, rTop: number, rBot: number, len: number) => {
      const mat = createGodRayMaterial();
      const geo = new THREE.CylinderGeometry(rTop, rBot, len, 18, 1, true);
      const mesh = new THREE.Mesh(geo, mat);
      this.upperGroup.add(mesh);
      this.godRayShafts.push({ mesh, mat, topPos: new THREE.Vector3(topX, topY, topZ), len });
    };

    // Great Bath Hall soaring South clerestory arched window sunbeams plunging diagonally onto the emerald pool!
    addShaft(-8.0, 10.1, 4.9, 1.05, 1.95, 11.4);
    addShaft(-4.0, 10.1, 4.9, 1.15, 2.05, 11.4);
    addShaft( 0.0, 10.1, 4.9, 1.15, 2.05, 11.4);
    addShaft( 4.0, 10.1, 4.9, 1.15, 2.05, 11.4);
    addShaft( 8.0, 10.1, 4.9, 1.05, 1.95, 11.4);
    // Circular Bath (Frigidarium) barrel-vault skylight shaft
    addShaft(-19.1, 10.6, 0.3, 1.15, 2.1, 11.4);
    // East Baths (Lucas Bath) barrel-vault skylight shaft
    addShaft(20.4, 11.3, 0.3, 1.2, 2.2, 12.0);
    // West Caldarium skylight shaft
    addShaft(-29.8, 10.8, 0.3, 1.2, 2.3, 11.8);
    // Circular Domed Laconicum central roof oculus shaft!
    addShaft(-38.4, 7.1, 1.8, 0.85, 1.55, 7.8);

    // 1. Iconic gentle geothermal steam drifting across the emerald Great Bath water!
    this.greatBathSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: -9.2, maxX: 9.2, minZ: -4.2, maxZ: 4.2, baseY: 0.02 },
      18,
      2.6,
      [2.4, 4.2]
    );
    this.upperGroup.add(this.greatBathSteam.group);

    // 2. Dense billowing 46°C geothermal steam inside the arched Sacred Spring (King's Spring)!
    this.sacredSpringSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: -15.2, maxX: -8.8, minZ: -21.4, maxZ: -15.8, baseY: -0.1 },
      20,
      4.4,
      [2.6, 4.4]
    );
    this.upperGroup.add(this.sacredSpringSteam.group);

    // 3. Thick Caldarium & Laconicum steam clouds (stealth shroud!)
    this.caldariumSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: -39.2, maxX: -25.4, minZ: -5.4, maxZ: 5.8, baseY: 0.15 },
      34,
      3.8,
      [2.6, 4.6]
    );
    this.upperGroup.add(this.caldariumSteam.group);

    // 4. Light warm wisps rising over the East Lucas Bath
    this.tepidariumSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: 17.8, maxX: 23.0, minZ: -3.4, maxZ: 3.4, baseY: 0.08 },
      9,
      2.2,
      [1.8, 2.9]
    );
    this.upperGroup.add(this.tepidariumSteam.group);

    // Subterranean West Hypocaust Furnace Rising Ember Sparks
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
        label: 'West Caldarium Steam Damper Vent',
        position: new THREE.Vector3(-35.2, 1.65, -3.0),
        radius: 2.5,
        refId: 'caldarium',
      },
      {
        id: 'furnace_firebox',
        kind: 'furnace',
        label: 'West Hypocaust Furnace Firebox',
        position: new THREE.Vector3(-32.5, SUB_Y + 0.95, 0.0),
        radius: 2.9,
        refId: 'furnace',
      },
      {
        id: 'furnace_bellows',
        kind: 'bellows',
        label: 'Hypocaust Draft Bellows',
        position: new THREE.Vector3(-32.8, SUB_Y + 0.9, -1.55),
        radius: 2.4,
        refId: 'bellows',
      },
      {
        id: 'praefurnium_woodpile',
        kind: 'woodpile',
        label: 'Oak Firewood Stack',
        position: new THREE.Vector3(-31.5, SUB_Y + 0.5, -3.4),
        radius: 2.4,
        refId: 'woodpile',
      },
      {
        id: 'linen_stand_atrium',
        kind: 'linen_stand',
        label: 'Great Bath Linen Service Stand',
        position: new THREE.Vector3(12.0, 0.9, 4.4),
        radius: 2.35,
        refId: 'atrium',
      },
      {
        id: 'linen_stand_tepidarium',
        kind: 'linen_stand',
        label: 'East Baths Linen Stand',
        position: new THREE.Vector3(16.2, 0.9, -5.0),
        radius: 2.35,
        refId: 'tepidarium',
      },
      {
        id: 'atrium_wash_basin',
        kind: 'wash_basin',
        label: 'Marble Labrum Rinse Basin',
        position: new THREE.Vector3(10.85, 0.85, 2.4),
        radius: 2.25,
        refId: 'wash_basin',
      },
      {
        id: 'atrium_skimmer_rack',
        kind: 'skimmer_rack',
        label: 'Bronze Pool Skimmer',
        position: new THREE.Vector3(-10.85, 0.9, 2.2),
        radius: 2.25,
        refId: 'skimmer',
      },
      {
        id: 'praefurnium_contracts',
        kind: 'contract_table',
        label: 'Wax-Sealed Roman Contract',
        position: new THREE.Vector3(-27.0, SUB_Y + 1.0, 3.18),
        radius: 2.35,
        refId: 'contract',
      },
      {
        id: 'praefurnium_hemlock',
        kind: 'hemlock_stash',
        label: 'Hidden Hemlock Apothecary Phial',
        position: new THREE.Vector3(-27.48, SUB_Y + 1.0, 3.24),
        radius: 2.2,
        refId: 'hemlock',
      }
    );

    for (const p of POOLS) {
      this.interactables.push({
        id: `pool_${p.id}`,
        kind: 'pool',
        label: p.name,
        position: new THREE.Vector3((p.minX + p.maxX) * 0.5, 0.0, (p.minZ + p.maxZ) * 0.5),
        radius: Math.max(p.maxX - p.minX, p.maxZ - p.minZ) * 0.62 + 1.4,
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
      label: 'Bloodstain on Flagstone',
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
        d.barMesh.position.set(1.22, 0.92, 0.34);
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
    // 0. Level & portal-aware wing + Somerset landscape visibility culling + dynamic shadow light toggling
    const camY = focusPos ? focusPos.y : 0;
    const camX = focusPos ? focusPos.x : 0;
    const camZ = focusPos ? focusPos.z : 0;
    const isAerial = camY > 6.0;
    this.setActiveLevel(roomId, camY, camX, camZ);

    // 1. Smooth door animations (including twin-leaf Temple Precinct bronze archway gates!)
    for (const d of this.doors.values()) {
      d.angle += (d.targetAngle - d.angle) * Math.min(1, dt * 7.5);
      d.pivot.rotation.y = d.angle;
      if (d.pivotRight) {
        d.pivotRight.rotation.y = -d.angle;
      }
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

    // 3. Dramatic Diurnal Sunlight (southern angle pours crisp shafts through Great Bath South clerestory & illuminates East-facing Bath Gorgon Pediment!)
    const sunArc = phase === 'dawn' ? 0.16 : phase === 'dusk' ? 0.90 : 0.22 + dayProgress * 0.66;
    const sunDirX = Math.cos(sunArc * Math.PI) * 0.34 + 0.32; // Eastward bias illuminates the Temple of Sulis Minerva East facade & Gorgon Pediment!
    const sunDirY = 0.78 + Math.sin(sunArc * Math.PI) * 0.14;
    const sunDirZ = 0.36; // Southward angle sends dramatic shafts through the Great Bath South clerestory windows!
    this.sunDir.set(sunDirX, sunDirY, sunDirZ).normalize();

    this.tmpVecA.set(camX, 0, camZ);
    this.updateSunShadowFocus(this.tmpVecA, isAerial);

    let sunStrength = 1.0;
    let duskFactor = 0.0;
    if (sunArc < 0.25) {
      this.sunLight.color.setRGB(1.0, 0.84, 0.56);
      this.sunLight.intensity = 3.55;
      this.hemiLight.color.setRGB(0.52, 0.70, 0.94);
      this.hemiLight.intensity = 0.26;
      sunStrength = 0.96;
    } else if (sunArc < 0.72) {
      this.sunLight.color.setRGB(1.0, 0.92, 0.76);
      this.sunLight.intensity = 3.9;
      this.hemiLight.color.setRGB(0.58, 0.76, 0.96);
      this.hemiLight.intensity = 0.30;
      sunStrength = 1.08;
    } else {
      const duskT = Math.min(1, (sunArc - 0.72) / 0.28);
      duskFactor = duskT;
      this.sunLight.color.setRGB(1.0, 0.56 - duskT * 0.22, 0.30 - duskT * 0.14);
      this.sunLight.intensity = 2.6 - duskT * 1.9;
      this.hemiLight.color.setRGB(0.32, 0.42, 0.68);
      this.hemiLight.intensity = 0.20 - duskT * 0.09;
      sunStrength = 0.75 - duskT * 0.55;
    }

    // 4. Push live linear-HDR Bath limestone GI, emerald caustics & flickering firelight shader uniforms!
    const lu = this.assets.lightingUniforms;
    lu.uTime.value = time;
    lu.uFurnaceHeat.value = furnaceHeat;
    lu.uSunStrength.value = sunStrength;
    lu.uDuskFactor.value = duskFactor;

    this.flameMat.uniforms.uTime.value = time;

    // 5. Upper-level atmospheric shaders, River Avon & all 6 thermal water bodies (skipped cleanly when underground!)
    if (this.upperGroup.visible) {
      this.skyDome.update(time, this.sunDir, sunArc);
      this.dustMotes.update(time, quality !== 'low');

      const sunColor = this.sunLight.color;
      const skyZenith = this.skyDome.material.uniforms.uZenithColor.value;
      const skyHorizon = this.skyDome.material.uniforms.uHorizonColor.value;

      if (this.riverAvonMat && this.landscapeGroup.visible) {
        this.riverAvonMat.uniforms.uTime.value = time;
        this.riverAvonMat.uniforms.uSunDir.value.copy(this.sunDir);
        this.riverAvonMat.uniforms.uSunColor.value.copy(sunColor);
        this.riverAvonMat.uniforms.uSkyColor.value.copy(skyZenith);
        this.riverAvonMat.uniforms.uHorizonColor.value.copy(skyHorizon);
      }

      for (const pr of this.pools.values()) {
        pr.waterMat.uniforms.uTime.value = time;
        pr.waterMat.uniforms.uClarity.value = pr.state.clarity / 100;
        pr.waterMat.uniforms.uBlood.value = pr.state.bloodLevel / 100;
        pr.waterMat.uniforms.uSunDir.value.copy(this.sunDir);
        pr.waterMat.uniforms.uSunColor.value.copy(sunColor);
        pr.waterMat.uniforms.uSkyColor.value.copy(skyZenith);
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

      // Sacred Spring live animated thermal surface & overflow rush
      this.sacredSpringWaterMat.uniforms.uTime.value = time;
      this.sacredSpringWaterMat.uniforms.uSunDir.value.copy(this.sunDir);
      this.sacredSpringWaterMat.uniforms.uSunColor.value.copy(sunColor);
      this.sacredSpringWaterMat.uniforms.uSkyColor.value.copy(skyZenith);
      if (this.springOverflowJet) {
        this.springOverflowJet.scale.x = 0.90 + Math.sin(time * 20) * 0.10;
        this.springOverflowJet.scale.z = 0.90 + Math.cos(time * 18) * 0.10;
      }

      // Align volumetric god-ray cylinders physically along the exact diagonal sunDir from every clerestory/oculus!
      const rayOp = quality === 'low' ? 0.0 : (phase === 'dusk' ? 0.02 : 0.042) * (quality === 'medium' ? 0.75 : 1.0);
      this.tmpVecB.copy(this.sunDir).negate();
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
      this.greatBathSteam.group.visible = isAerial || roomId === 'atrium' || roomId === 'frigidarium' || roomId === 'tepidarium';
      this.sacredSpringSteam.group.visible = isAerial || roomId === 'sacred_spring' || roomId === 'temple_precinct' || roomId === 'atrium';
      this.caldariumSteam.group.visible = roomId === 'caldarium' || roomId === 'frigidarium';
      this.tepidariumSteam.group.visible = roomId === 'tepidarium' || roomId === 'atrium';

      if (this.greatBathSteam.group.visible) {
        this.greatBathSteam.update(dt, this.climates.atrium.steamDensity, time, qScale);
      }
      if (this.sacredSpringSteam.group.visible) {
        this.sacredSpringSteam.update(dt, this.climates.sacred_spring.steamDensity, time, qScale);
      }
      if (this.caldariumSteam.group.visible) {
        this.caldariumSteam.update(dt, this.climates.caldarium.steamDensity, time, qScale);
      }
      if (this.tepidariumSteam.group.visible) {
        this.tepidariumSteam.update(dt, this.climates.tepidarium.steamDensity, time, qScale);
      }

      for (const alc of this.oilAlcoves) {
        alc.poisonGlow.visible = alc.state.poisoned;
        if (alc.state.poisoned) {
          alc.poisonGlow.scale.setScalar(0.92 + Math.sin(time * 4.2) * 0.12);
        }
      }
    }

    // 6. Subterranean shadow-casting West Hypocaust furnace firelight & rising ember sparks
    const flicker = 0.84 + Math.sin(time * 14.3) * 0.09 + Math.cos(time * 24.7) * 0.07;
    this.assets.materials.emberGlow.emissiveIntensity = 0.8 + furnaceHeat * 4.6 * flicker;

    if (this.subGroup.visible) {
      this.furnaceLight.intensity = (6.0 + furnaceHeat * 34.0) * flicker;
      this.furnaceLight.position.set(
        -32.15 + Math.sin(time * 7.8) * 0.06,
        SUB_Y + 1.18 + Math.cos(time * 11.4) * 0.05,
        Math.sin(time * 9.2) * 0.08
      );

      const posAttr = this.furnaceSparks.geometry.getAttribute('position') as THREE.BufferAttribute;
      for (let i = 0; i < this.sparkPhases.length; i++) {
        this.sparkPhases[i] = (this.sparkPhases[i] + dt * (0.35 + furnaceHeat * 0.85)) % 1.0;
        const p = this.sparkPhases[i];
        this.sparkPositions[i * 3] = -33.0 + Math.cos(time * 1.9 + i * 2.3) * 0.32 + p * 0.62;
        this.sparkPositions[i * 3 + 1] = SUB_Y + 0.55 + p * 1.65;
        this.sparkPositions[i * 3 + 2] = Math.sin(time * 2.1 + i * 3.7) * 0.42;
      }
      posAttr.needsUpdate = true;
      this.furnaceSparks.visible = furnaceHeat > 0.1;
    }
  }
}
