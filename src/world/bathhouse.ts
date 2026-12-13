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
  Y_FURNACE_E,
  Y_FURNACE_W,
  Y_HYP_FLOOR,
  Y_LATRINE,
  Y_SPRING_WATER,
  Y_TEMPLE_COURT,
  Y_TEMPLE_PODIUM,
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
    north_plaza: { temperature: 18, steamDensity: 0.0 },
    south_gym: { temperature: 20, steamDensity: 0.0 },
    frigidarium: { temperature: 15, steamDensity: 0.0 },
    tepidarium: { temperature: 34, steamDensity: 0.14 },
    east_womens: { temperature: 40, steamDensity: 0.34 },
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
  public eastFurnaceLight!: THREE.PointLight;
  private sunDir = new THREE.Vector3(0.42, 0.86, 0.28).normalize();
  private godRayShafts: Array<{ mesh: THREE.Mesh; mat: THREE.ShaderMaterial; topPos: THREE.Vector3; len: number }> = [];
  private flameMat!: THREE.ShaderMaterial;
  private skyDome!: MediterraneanSkyDome;
  private dustMotes!: SunlitDustMotes;
  private contactShadowMat!: THREE.MeshBasicMaterial;
  private sacredSpringWaterMat!: THREE.ShaderMaterial;
  private latrineWaterMat?: THREE.ShaderMaterial;
  private greatDrainWaterMat?: THREE.ShaderMaterial;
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

    // Flush merged static flames, contact shadows & auxiliary meshes into single draw calls
    this.upperBatch.flush(this.upperGroup);
    this.subBatch.flush(this.subGroup);

    this.registerStaticInteractables();
    this.setActiveLevel('atrium');
  }

  private buildLighting(): void {
    // Crisp Romano-British sky bounce with warm Bath limestone shadow fill
    this.hemiLight = new THREE.HemisphereLight(0x8bb6e4, 0x453522, 0.34);
    this.group.add(this.hemiLight);

    // Golden sun with a razor-sharp 38m x 38m player-following 2048x2048 shadow frustum (~1.8cm texels!)
    // Dynamically expands to 250m x 250m in Aerial Overview so the walled Roman town, sanctuary, theatre & woodland cast cohesive shadows!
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

    // Exterior sunken SW West Furnace Stoking Yard (S2) firelight (-47.35, Y_FURNACE_W + 1.15, 11.2)
    this.furnaceLight = new THREE.PointLight(0xff5e14, 26.0, 20, 1.4);
    this.furnaceLight.position.set(-47.35, Y_FURNACE_W + 1.15, 11.2);
    this.furnaceLight.castShadow = true;
    this.furnaceLight.shadow.mapSize.set(512, 512);
    this.furnaceLight.shadow.camera.near = 0.3;
    this.furnaceLight.shadow.camera.far = 18;
    this.furnaceLight.shadow.bias = -0.002;
    this.furnaceLight.shadow.normalBias = 0.035;
    this.furnaceLight.visible = true;
    this.subGroup.add(this.furnaceLight);

    // Exterior sunken NE East Furnace Stoking Yard (S1) firelight (34.3, Y_FURNACE_E + 0.95, -10.0)
    this.eastFurnaceLight = new THREE.PointLight(0xff5e14, 24.0, 18, 1.4);
    this.eastFurnaceLight.position.set(34.3, Y_FURNACE_E + 0.95, -10.0);
    this.eastFurnaceLight.castShadow = false;
    this.eastFurnaceLight.visible = true;
    this.subGroup.add(this.eastFurnaceLight);
  }

  /**
   * Stage 1 Open-Top Cutaway Visibility:
   * Because Stage 1 is an open-top architectural cutaway AND our Furnaces (S1 NE, S2 SW) and
   * North Great Drain (Z = -17.0, Y = -2.0) are open-air cutaway staff zones, keep BOTH
   * `upperGroup` AND `subGroup`, ALL 7 upper wings, `as_subterranean_hypocausts`, AND
   * `landscapeGroup` visible AT ALL TIMES so nothing ever vanishes!
   */
  public setActiveLevel(_roomId: RoomId, _cameraY = 0, _cameraX = 0, _cameraZ = 0): void {
    this.upperGroup.visible = true;
    this.subGroup.visible = true;
    this.sunLight.visible = true;
    this.furnaceLight.visible = true;
    this.eastFurnaceLight.visible = true;
    this.landscapeGroup.visible = true;

    for (const wing of this.wingGroups.values()) {
      wing.visible = true;
    }
  }

  /**
   * Dynamically manages the directional sun shadow frustum:
   * - Ground level: razor-sharp 38m x 38m frustum texel-snapped around the player (~1.8cm texels!).
   * - Aerial Overview (cameraY > 6.0): expansive 250m x 250m frustum (-125..+125, far = 290, centered on (-5, 0, -14))
   *   so the entire walled Roman town of Aquae Sulis, sanctuary, theatre, bridge & valley woodland cast cohesive shadows!
   */
  public updateSunShadowFocus(focusPos: THREE.Vector3, isAerial = false): void {
    const cam = this.sunLight.shadow.camera;
    if (isAerial !== this.shadowModeAerial) {
      this.shadowModeAerial = isAerial;
      if (isAerial) {
        cam.left = -125.0;
        cam.right = 125.0;
        cam.top = 125.0;
        cam.bottom = -125.0;
        cam.near = 1.0;
        cam.far = 290.0;
        this.sunLight.shadow.bias = -0.0007;
        this.sunLight.shadow.normalBias = 0.085;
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
      const ax = -5.0;
      const az = -14.0;
      this.sunLight.target.position.set(ax, 0.0, az);
      this.sunLight.position.set(
        ax + this.sunDir.x * 125,
        this.sunDir.y * 125,
        az + this.sunDir.z * 125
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
   * Mounts all 8 modular 1:1 4th-century AD Blender 4.0 Aquae Sulis v2 architectural .glb wings:
   *  1. The Great Bath Basilica Hall (`as_great_bath`)
   *  2. The Sacred Spring Reservoir & Vaulted Passage (`as_sacred_spring`)
   *  3. Temple of Sulis Minerva, Outer U-Peristyle & Flanking Chapels (`as_temple_precinct`)
   *  4. North-East Civic Plaza, Freestanding Corinthian Tholos & Market Shops (`as_north_plaza_tholos`)
   *  5. Men's West Baths, Circular Bath & SW Domed Laconicum (`as_west_baths_mens`)
   *  6. Women's East Baths, Lucas Bath, Hippocamp Mosaic & Changing Suite (`as_east_baths_womens`)
   *  7. South Outdoor Roman Gym (Palaestra), Vestibule & Flushed Latrines (`as_south_gym_palaestra`)
   *  8. Dual Subterranean West & East Hypocausts, Praefurnia & Vaulted Great Drain (`as_subterranean_hypocausts`)
   */
  private buildAquaeSulisArchitecture(): void {
    const upperWings = [
      'as_great_bath',
      'as_sacred_spring',
      'as_temple_precinct',
      'as_north_plaza_tholos',
      'as_west_baths_mens',
      'as_east_baths_womens',
      'as_south_gym_palaestra',
    ] as const;

    for (const wingName of upperWings) {
      const wing = this.assets.cloneModel(wingName);
      this.wingGroups.set(wingName, wing);
      this.upperGroup.add(wing);
    }

    const subWing = this.assets.cloneModel('as_subterranean_hypocausts');
    this.wingGroups.set('as_subterranean_hypocausts', subWing);
    this.subGroup.add(subWing);
  }

  /**
   * Mounts the sculpted 250m-radius Blender walled Roman town of Aquae Sulis & Somerset/Cotswold
   * valley (`as_somerset_town_valley.glb`), constructs the live custom-shader flowing River Avon
   * ribbon water surface (`Y = -2.40, halfWidth = 13.5m`), and scatters ~600 raycast-grounded
   * instanced 3D English Oaks, Roman Cypresses, Weeping Willows, Hedgerow Bushes & Riverbank Reeds
   * in only 9 WebGL InstancedMesh draw calls!
   */
  private buildSomersetLandscapeAndForest(): void {
    // 1. Mount Walled Roman Town of Aquae Sulis, Theatre, Forum, Mansio, Bridge, Wharf & 250m Cotswold Valley
    const landscape = this.assets.cloneModel('as_somerset_town_valley');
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
    // Exact RIVER_CONTROL_POINTS matched 1:1 with blender_scripts/aquae_sulis_v2/build_somerset_town_valley.py
    const riverCtrl: Array<[number, number]> = [
      [110.0, -268.0],
      [118.0, -220.0],
      [128.0, -170.0],
      [132.0, -120.0],
      [133.5, -78.0],
      [132.0, -36.0],  // 3-Arch Roman Bridge center
      [130.5, 6.0],    // Riverside Stone Quay & Wharf reach
      [126.0, 55.0],
      [96.0, 102.0],
      [48.0, 132.0],
      [-4.0, 145.0],
      [-55.0, 148.0],
      [-125.0, 144.0],
      [-195.0, 138.0],
      [-268.0, 132.0],
    ];
    const riverWaterY = -2.40;
    const riverHalfWidth = 13.5;
    const riverCurve = new THREE.CatmullRomCurve3(
      riverCtrl.map(([x, z]) => new THREE.Vector3(x, riverWaterY, z)),
      false,
      'centripetal',
      0.5
    );
    this.buildRiverAvonMesh(riverCurve, riverWaterY, riverHalfWidth);

    // 3. Pre-sample River Avon & All 4 Extra-Mural Roman Approach Roads for Fast Analytical Clearance Queries
    interface RiverSample {
      x: number;
      z: number;
      tx: number;
      tz: number;
      nxWest: number;
      nzWest: number;
    }
    const rawRiverPts = riverCurve.getSpacedPoints(320);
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

    const makeRoadCurve = (ctrl: ReadonlyArray<[number, number]>) =>
      new THREE.CatmullRomCurve3(
        ctrl.map(([x, z]) => new THREE.Vector3(x, 0, z)),
        false,
        'centripetal',
        0.5
      );

    const fosseEastCurve = makeRoadCurve([
      [148.0, -36.0],
      [164.0, -37.2],
      [182.0, -41.5],
      [202.0, -48.5],
      [224.0, -57.0],
      [246.0, -65.0],
    ]);
    const walcotNorthCurve = makeRoadCurve([
      [6.0, -108.0],
      [6.5, -132.0],
      [9.5, -162.0],
      [15.5, -196.0],
      [24.0, -238.0],
    ]);
    const mendipWestCurve = makeRoadCurve([
      [-104.0, -18.0],
      [-128.0, -18.5],
      [-158.0, -21.5],
      [-196.0, -26.5],
      [-238.0, -32.0],
    ]);
    const southMeadowCurve = makeRoadCurve([
      [-8.0, 82.0],
      [-8.0, 94.0],
      [-7.5, 108.0],
      [-6.5, 121.0],
    ]);

    const roadPolys: Array<{ pts: THREE.Vector3[]; minX: number; maxX: number; minZ: number; maxZ: number }> = [
      fosseEastCurve,
      walcotNorthCurve,
      mendipWestCurve,
      southMeadowCurve,
    ].map((curve) => {
      const pts = curve.getSpacedPoints(72);
      let minX = Infinity;
      let maxX = -Infinity;
      let minZ = Infinity;
      let maxZ = -Infinity;
      for (const p of pts) {
        if (p.x < minX) minX = p.x;
        if (p.x > maxX) maxX = p.x;
        if (p.z < minZ) minZ = p.z;
        if (p.z > maxZ) maxZ = p.z;
      }
      return { pts, minX: minX - 16, maxX: maxX + 16, minZ: minZ - 16, maxZ: maxZ + 16 };
    });

    const distToExtraMuralRoad = (x: number, z: number): number => {
      let bestD2 = Infinity;
      for (const r of roadPolys) {
        if (x < r.minX || x > r.maxX || z < r.minZ || z > r.maxZ) continue;
        const pts = r.pts;
        for (let i = 0; i < pts.length; i++) {
          const dx = x - pts[i].x;
          const dz = z - pts[i].z;
          const d2 = dx * dx + dz * dz;
          if (d2 < bestD2) bestD2 = d2;
        }
      }
      return Math.sqrt(bestD2);
    };

    // Exact 3rd-century irregular octagonal Roman town wall polygon (strictly convex, clockwise in XZ)
    const TOWN_WALL_POLY: ReadonlyArray<[number, number]> = [
      [-86.0, -108.0],  // NW Corner
      [52.0, -108.0],   // NE-North Corner
      [102.0, -76.0],   // NE-East Corner
      [102.0, 22.0],    // SE-East Corner
      [58.0, 82.0],     // SE-South Corner
      [-62.0, 82.0],    // SW-South Corner
      [-104.0, 34.0],   // SW-West Corner
      [-104.0, -74.0],  // NW-West Corner
    ];

    /**
     * Exact signed distance to the convex Roman town fortification polygon:
     *   < 0 : inside the walled town (magnitude = inward wall clearance)
     *   > 0 : outside the town wall (distance to nearest wall curtain/bastion)
     */
    const signedDistTownWall = (x: number, z: number): number => {
      const n = TOWN_WALL_POLY.length;
      let inside = true;
      let maxNeg = -1e9;
      let minD2 = 1e18;
      for (let i = 0; i < n; i++) {
        const [ax, az] = TOWN_WALL_POLY[i];
        const [bx, bz] = TOWN_WALL_POLY[(i + 1) % n];
        const dx = bx - ax;
        const dz = bz - az;
        const l2 = dx * dx + dz * dz;
        const len = Math.sqrt(l2);
        // Outward unit normal for clockwise XZ polygon
        const ox = dz / len;
        const oz = -dx / len;
        const sd = (x - ax) * ox + (z - az) * oz;
        if (sd > 0) inside = false;
        if (sd > maxNeg) maxNeg = sd;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2));
        const cx = ax + dx * t;
        const cz = az + dz * t;
        const d2 = (x - cx) * (x - cx) + (z - cz) * (z - cz);
        if (d2 < minD2) minD2 = d2;
      }
      return inside ? maxNeg : Math.sqrt(minD2);
    };

    // Exact 25 EXCLUSION_RECTS (expanded sanctuary_cutout to exact Aquae Sulis v3 1:1 footprint!)
    const EXCLUSION_RECTS: ReadonlyArray<[number, number, number, number]> = [
      [-56.5, 45.2, -56.5, 29.5],    // sanctuary_cutout (1:1 v3 metric complex!)
      [-61.0, 46.5, -63.0, 31.0],    // ring_road_outer
      [-91.5, -56.5, -95.5, -60.5],  // nw_theatre
      [-49.0, -23.0, -100.0, -69.0], // nw_domus
      [-15.0, -0.5, -99.0, -65.0],   // nw_tabernae_cardo
      [11.5, 24.0, -99.0, -65.0],    // ne_tabernae_cardo
      [27.0, 59.0, -97.0, -65.0],    // ne_forum_basilica
      [61.0, 79.0, -85.0, -65.0],    // ne_domus_corner
      [45.0, 89.0, -62.0, -41.5],    // ne_mansio_inn
      [45.0, 68.0, -31.0, -15.0],    // se_tabernae_w
      [70.0, 93.0, -31.0, -15.0],    // se_tabernae_e
      [47.0, 89.0, -11.0, 25.0],     // se_noble_domus
      [1.0, 37.0, 34.0, 69.0],       // south_central_domus
      [41.0, 67.0, 32.0, 57.0],      // se_horreum_granary
      [-55.0, -15.0, 34.0, 71.0],    // sw_noble_domus
      [-93.0, -63.0, -11.0, 8.0],    // sw_artisan_north
      [-93.0, -63.0, 10.0, 29.0],    // sw_artisan_south
      [-95.0, -63.0, -55.0, -24.0],  // west_mansio_tabernae
      [112.0, 152.0, -43.0, -29.0],  // bridge_avon
      [106.0, 129.0, -11.5, 19.5],   // wharf_quay_barge
      [104.5, 113.5, -36.0, 4.0],    // wharf_spur_road
      [27.5, 117.0, -41.2, -30.8],   // east_decumanus
      [1.0, 11.0, -112.0, -51.5],    // north_cardo
      [-12.5, -3.5, 28.0, 125.0],    // south_cardo
      [-108.0, -59.5, -22.5, -13.5], // west_decumanus
    ];

    const inRect = (x: number, z: number, x0: number, x1: number, z0: number, z1: number, pad = 0): boolean =>
      x >= x0 - pad && x <= x1 + pad && z >= z0 - pad && z <= z1 + pad;

    const inAnyExclusionRect = (x: number, z: number, pad: number): boolean => {
      // Explicit sanctuary cutout guard X:[-56.5..+45.2], Z:[-56.5..+29.5]
      if (inRect(x, z, -56.5, 45.2, -56.5, 29.5, pad)) return true;
      for (let i = 0; i < EXCLUSION_RECTS.length; i++) {
        const [x0, x1, z0, z1] = EXCLUSION_RECTS[i];
        if (x >= x0 - pad && x <= x1 + pad && z >= z0 - pad && z <= z1 + pad) return true;
      }
      return false;
    };

    const isNearBridgeOrQuay = (x: number, z: number): boolean =>
      inRect(x, z, 112.0, 154.0, -48.0, -24.0, 0) ||
      inRect(x, z, 104.0, 128.0, -16.0, 24.0, 0);

    // 4. Deterministic Seeded PRNG + One-Time Startup Downward Raycaster onto as_somerset_town_valley
    let seed = 0xa0ae5012;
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
    const tmpNormalMat = new THREE.Matrix3();
    const tmpNormal = new THREE.Vector3();
    const raycastLandscape = (x: number, z: number): { y: number; ny: number; matName: string } | null => {
      if (x < -246 || x > 246 || z < -246 || z > 246) return null;
      rayOrigin.set(x, 85.0, z);
      raycaster.set(rayOrigin, rayDown);
      const hits = raycaster.intersectObjects(landscapeMeshes, false);
      if (hits.length === 0) return null;
      const top = hits[0];
      const m = top.object as THREE.Mesh;
      const matName = String(
        m.userData.sourceMaterial || (Array.isArray(m.material) ? '' : m.material?.name) || ''
      );
      let ny = 1.0;
      if (top.face) {
        tmpNormalMat.getNormalMatrix(m.matrixWorld);
        tmpNormal.copy(top.face.normal).applyMatrix3(tmpNormalMat).normalize();
        ny = tmpNormal.y;
      }
      return { y: top.point.y, ny, matName };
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

    const tryPlaceOak = (x: number, z: number, minScale = 0.80, maxScale = 1.38, minSpace = 8.4): boolean => {
      if (x < -244 || x > 244 || z < -244 || z > 244) return false;
      if (signedDistTownWall(x, z) <= 7.5) return false;
      if (inAnyExclusionRect(x, z, 3.8) || isNearBridgeOrQuay(x, z)) return false;
      const rv = queryRiver(x, z);
      if (rv.dist < 20.0) return false;
      if (distToExtraMuralRoad(x, z) < 7.2) return false;
      if (!farEnough(oakList, x, z, minSpace)) return false;
      const hit = raycastLandscape(x, z);
      if (!hit || hit.matName !== 'SomersetGrass' || hit.y < -0.55 || hit.ny < 0.72) return false;
      const s = randRange(minScale, maxScale);
      oakList.push({
        x,
        y: hit.y - 0.10,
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
      mode: 'avenue' | 'town_garden' = 'avenue'
    ): boolean => {
      if (x < -244 || x > 244 || z < -244 || z > 244) return false;
      const sd = signedDistTownWall(x, z);
      if (mode === 'town_garden') {
        if (sd > -6.0) return false;
        if (inAnyExclusionRect(x, z, 1.4)) return false;
      } else {
        if (sd < 6.0) return false;
        if (inAnyExclusionRect(x, z, 1.5) || isNearBridgeOrQuay(x, z)) return false;
        const rv = queryRiver(x, z);
        if (rv.dist < 18.2) return false;
      }
      if (!farEnough(cypressList, x, z, minSpace)) return false;
      if (!farEnough(oakList, x, z, 4.4)) return false;
      const hit = raycastLandscape(x, z);
      if (!hit || hit.matName !== 'SomersetGrass' || hit.y < -0.55 || hit.ny < 0.72) return false;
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

    // --- A. ROMAN CYPRESSES (~75 instances): 4 Extra-Mural Roman Road Avenues + Manicured Town Gardens ---
    const placeRoadAvenue = (curve: THREE.CatmullRomCurve3, pairs: number, tStart: number, tEnd: number, offset: number) => {
      for (let i = 0; i < pairs; i++) {
        const t = pairs <= 1 ? tStart : tStart + ((tEnd - tStart) * i) / (pairs - 1);
        const pt = curve.getPointAt(Math.min(0.97, Math.max(0.03, t)));
        const tan = curve.getTangentAt(Math.min(0.97, Math.max(0.03, t)));
        const nx = -tan.z;
        const nz = tan.x;
        tryPlaceCypress(pt.x + nx * offset, pt.z + nz * offset, 0.84, 1.18, 3.2, 'avenue');
        tryPlaceCypress(pt.x - nx * offset, pt.z - nz * offset, 0.84, 1.18, 3.2, 'avenue');
      }
    };
    placeRoadAvenue(fosseEastCurve, 7, 0.10, 0.90, 5.8);
    placeRoadAvenue(walcotNorthCurve, 6, 0.10, 0.88, 5.8);
    placeRoadAvenue(mendipWestCurve, 6, 0.10, 0.88, 5.8);
    placeRoadAvenue(southMeadowCurve, 4, 0.22, 0.86, 5.4);

    // Manicured Roman courtyard & town garden cypresses strictly inside TOWN_WALL_POLY (sd < -6.0)
    // and strictly clear of ALL EXCLUSION_RECTS & sanctuary cutout!
    const townGardenCypresses: Array<[number, number]> = [
      // SE Town Gardens (East of Horreum & South of SE Noble Domus)
      [72.0, 32.0], [80.0, 32.0], [72.0, 42.0], [78.0, 48.0],
      [46.0, 62.0], [54.0, 62.0], [62.0, 62.0], [48.0, 71.0], [56.0, 71.0],
      // South Parkland inside South Town Wall (South of Domus insulae)
      [8.0, 73.0], [18.0, 73.0], [28.0, 73.0],
      [-48.0, 74.0], [-36.0, 74.0], [-24.0, 74.0],
      // SW Garden Plots West of SW Noble Domus & South of Artisan Quarters
      [-64.0, 38.0], [-74.0, 38.0], [-64.0, 48.0], [-72.0, 52.0], [-62.0, 60.0],
      // North Town Pocket Gardens flanking NW Domus & NE Forum/Corner Domus
      [-53.0, -74.0], [-53.0, -86.0], [-19.5, -74.0], [-19.5, -86.0],
      [66.0, -91.0], [74.0, -91.0], [84.0, -70.0], [88.0, -66.0],
      [34.0, -64.5], [22.0, -64.5], [-34.0, -66.0],
    ];
    for (const [gx, gz] of townGardenCypresses) {
      if (cypressList.length >= 75) break;
      tryPlaceCypress(gx, gz, 0.74, 1.06, 3.6, 'town_garden');
    }
    // Fill any remaining manicured town garden cypress slots up to 75
    for (let attempt = 0; attempt < 240 && cypressList.length < 75; attempt++) {
      const gx = randRange(-96.0, 94.0);
      const gz = randRange(-100.0, 75.0);
      tryPlaceCypress(gx, gz, 0.74, 1.04, 4.2, 'town_garden');
    }

    // --- B. ENGLISH OAKS (~220 instances): Rolling Lansdown, Bathwick & Beechen Cliff Hills + Framing Groves ---
    const heroOaks: Array<[number, number]> = [
      // North Lansdown slopes framing North Gate & Walcot Road
      [-64, -124], [-34, -128], [-12, -124], [24, -126], [52, -124], [82, -118],
      [-98, -116], [-122, -88], [-126, -54], [-126, 4], [-124, 42], [-96, 86],
      // East Bathwick & Claverton Down hillsides rising across the River Avon
      [162, -115], [168, -74], [166, -12], [164, 24], [160, 68], [142, 114],
      [188, -148], [195, -92], [198, -22], [192, 42], [176, 98],
      // South Beechen Cliff & Odd Down hills across the sweeping southern Avon horseshoe
      [92, 152], [44, 174], [-8, 182], [-56, 184], [-112, 182], [-168, 176],
      // South flood-meadow scenic oaks between South Town Wall & River Avon
      [-48, 102], [28, 102], [58, 98], [-78, 96],
    ];
    for (const [ox, oz] of heroOaks) {
      tryPlaceOak(ox, oz, 0.90, 1.38, 8.2);
    }

    // Scenic Cotswold woodland grove clusters across the 250m valley slopes
    const groveCenters: Array<[number, number, number]> = [
      [-175, -185, 36], [-95, -195, 38], [-25, -205, 34], [58, -195, 34], [185, -185, 36],
      [205, -115, 34], [210, -25, 34], [208, 60, 36], [175, 145, 38], [110, 195, 36],
      [35, 205, 36], [-45, 208, 36], [-125, 202, 36], [-195, 192, 34],
      [-205, 85, 34], [-205, 12, 34], [-200, -78, 36], [-180, -135, 34],
      [-135, -142, 28], [172, -142, 28],
    ];
    for (const [gx, gz, rad] of groveCenters) {
      let placedInGrove = 0;
      for (let attempt = 0; attempt < 30 && placedInGrove < 8 && oakList.length < 220; attempt++) {
        const ang = rand() * Math.PI * 2;
        const dist = Math.sqrt(rand()) * rad;
        if (tryPlaceOak(gx + Math.cos(ang) * dist, gz + Math.sin(ang) * dist, 0.78, 1.38, 8.6)) {
          placedInGrove++;
        }
      }
    }
    // Fill remaining scattered hillside English Oaks across the rolling valley up to 220
    for (let attempt = 0; attempt < 950 && oakList.length < 220; attempt++) {
      const ox = randRange(-242.0, 242.0);
      const oz = randRange(-242.0, 242.0);
      tryPlaceOak(ox, oz, 0.78, 1.38, 9.2);
    }

    // --- C. WEEPING WILLOWS (~42 instances): Gracefully Lining Both Banks of the Sweeping River Avon ---
    for (let i = 0; i < 168 && willowList.length < 42; i++) {
      const frac = 0.03 + (i / 167) * 0.94;
      const sIdx = Math.min(riverSamples.length - 1, Math.floor(frac * (riverSamples.length - 1)));
      const s = riverSamples[sIdx];
      const bankSign = i % 2 === 0 ? 1.0 : -1.0; // +1 = West/Inner bank, -1 = East/Outer bank
      const lateral = randRange(15.0, 18.0);
      const wx = s.x + s.nxWest * bankSign * lateral + randRange(-0.9, 0.9);
      const wz = s.z + s.nzWest * bankSign * lateral + randRange(-0.9, 0.9);

      if (wx < -244 || wx > 244 || wz < -244 || wz > 244) continue;
      if (isNearBridgeOrQuay(wx, wz)) continue;
      if (signedDistTownWall(wx, wz) <= 6.5) continue;
      if (inAnyExclusionRect(wx, wz, 1.5)) continue;
      if (distToExtraMuralRoad(wx, wz) < 6.5) continue;
      const rv = queryRiver(wx, wz);
      if (rv.dist < 14.8 || rv.dist > 18.2) continue;
      if (!farEnough(willowList, wx, wz, 9.2)) continue;

      const hit = raycastLandscape(wx, wz);
      if (!hit) continue;
      if (hit.matName !== 'SomersetRiverbank' && hit.matName !== 'SomersetGrass') continue;
      if (hit.y < -2.05 || hit.y > -0.15) continue;

      const sc = randRange(0.86, 1.28);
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
    // Secondary randomized riverbank fill pass if needed to reach ~42 willows
    for (let attempt = 0; attempt < 260 && willowList.length < 42; attempt++) {
      const frac = 0.03 + rand() * 0.94;
      const sIdx = Math.min(riverSamples.length - 1, Math.floor(frac * (riverSamples.length - 1)));
      const s = riverSamples[sIdx];
      const bankSign = rand() < 0.5 ? 1.0 : -1.0;
      const lateral = randRange(14.9, 18.1);
      const wx = s.x + s.nxWest * bankSign * lateral + randRange(-0.8, 0.8);
      const wz = s.z + s.nzWest * bankSign * lateral + randRange(-0.8, 0.8);

      if (wx < -244 || wx > 244 || wz < -244 || wz > 244) continue;
      if (isNearBridgeOrQuay(wx, wz)) continue;
      if (signedDistTownWall(wx, wz) <= 6.5) continue;
      if (inAnyExclusionRect(wx, wz, 1.5)) continue;
      if (distToExtraMuralRoad(wx, wz) < 6.5) continue;
      const rv = queryRiver(wx, wz);
      if (rv.dist < 14.8 || rv.dist > 18.2) continue;
      if (!farEnough(willowList, wx, wz, 7.6)) continue;

      const hit = raycastLandscape(wx, wz);
      if (!hit) continue;
      if (hit.matName !== 'SomersetRiverbank' && hit.matName !== 'SomersetGrass') continue;
      if (hit.y < -2.05 || hit.y > -0.15) continue;

      const sc = randRange(0.84, 1.24);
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

    // --- D. HEDGEROW BUSHES (~120 instances): Hillside Oak Groves, Road Verges & Open Town Gardens ---
    const tryPlaceBush = (
      x: number,
      z: number,
      minScale = 0.76,
      maxScale = 1.45,
      minSpace = 2.4,
      insideTown = false
    ): boolean => {
      if (x < -244 || x > 244 || z < -244 || z > 244) return false;
      const sd = signedDistTownWall(x, z);
      if (insideTown) {
        if (sd > -6.0) return false;
        if (inAnyExclusionRect(x, z, 1.4)) return false;
      } else {
        if (sd <= 7.0) return false;
        if (inAnyExclusionRect(x, z, 1.8) || isNearBridgeOrQuay(x, z)) return false;
        const rv = queryRiver(x, z);
        if (rv.dist < 17.2) return false;
        if (distToExtraMuralRoad(x, z) < 5.2) return false;
      }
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

    // 1. Road verge hedgerow lines along all 4 extra-mural Roman approach roads (~32 bushes)
    for (const curve of [fosseEastCurve, walcotNorthCurve, mendipWestCurve, southMeadowCurve]) {
      for (let i = 0; i < 6 && bushList.length < 32; i++) {
        const t = 0.14 + (0.76 * i) / 5;
        const pt = curve.getPointAt(t);
        const tan = curve.getTangentAt(t);
        const nx = -tan.z;
        const nz = tan.x;
        const off = randRange(6.0, 8.2);
        tryPlaceBush(pt.x + nx * off, pt.z + nz * off, 0.80, 1.32, 2.8, false);
        tryPlaceBush(pt.x - nx * off, pt.z - nz * off, 0.80, 1.32, 2.8, false);
      }
    }
    // 2. Manicured garden shrubs in open Roman town garden plots (~24 bushes)
    for (let attempt = 0; attempt < 260 && bushList.length < 56; attempt++) {
      const bx = randRange(-95.0, 93.0);
      const bz = randRange(-98.0, 76.0);
      tryPlaceBush(bx, bz, 0.68, 1.08, 3.0, true);
    }
    // 3. Woodland undergrowth clustered naturally around hillside English Oaks (~64 bushes -> total ~120)
    for (let attempt = 0; attempt < 380 && bushList.length < 120 && oakList.length > 0; attempt++) {
      const oak = oakList[Math.floor(rand() * oakList.length)];
      const ang = rand() * Math.PI * 2;
      const dist = randRange(3.2, 9.2);
      tryPlaceBush(oak.x + Math.cos(ang) * dist, oak.z + Math.sin(ang) * dist, 0.78, 1.48, 2.6, false);
    }

    // --- E. RIVER AVON REEDS & CATTAILS (~150 instances): Lush Marshy Bank Clumps ---
    for (let attempt = 0; attempt < 1100 && reedList.length < 150; attempt++) {
      const frac = 0.02 + rand() * 0.96;
      const sIdx = Math.min(riverSamples.length - 1, Math.floor(frac * (riverSamples.length - 1)));
      const s = riverSamples[sIdx];
      const bankSign = rand() < 0.5 ? 1.0 : -1.0;
      const lateral = randRange(12.5, 14.3);
      const rx = s.x + s.nxWest * bankSign * lateral + randRange(-0.6, 0.6);
      const rz = s.z + s.nzWest * bankSign * lateral + randRange(-0.6, 0.6);

      if (rx < -245 || rx > 245 || rz < -245 || rz > 245) continue;
      // Strictly clear of the 3-arch Roman Bridge & Riverside Stone Quay/Wharf/Barge!
      if (isNearBridgeOrQuay(rx, rz)) continue;
      const rv = queryRiver(rx, rz);
      if (rv.dist < 12.4 || rv.dist > 14.4) continue;
      if (!farEnough(reedList, rx, rz, 1.35)) continue;

      const hit = raycastLandscape(rx, rz);
      if (!hit || hit.matName !== 'SomersetRiverbank') continue;
      if (hit.y < -2.55 || hit.y > -1.85) continue;

      const sc = randRange(0.82, 1.38);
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

    // 5. Build GPU-Instanced Meshes for all 5 species (9 draw calls total for ~600 grounded organic plants!)
    this.mountInstancedSpecies('tree_oak', oakList);
    this.mountInstancedSpecies('tree_cypress', cypressList);
    this.mountInstancedSpecies('tree_willow', willowList);
    this.mountInstancedSpecies('bush_hedgerow', bushList);
    this.mountInstancedSpecies('river_reeds', reedList);
  }

  /**
   * Generates a smooth subdivided flowing water ribbon BufferGeometry matching the carved River Avon
   * riverbed inside `as_somerset_town_valley.glb` (Y = -2.40, half-width = 13.5m, 260 x 12 segments).
   */
  private buildRiverAvonMesh(curve: THREE.CatmullRomCurve3, waterY: number, halfWidth: number): void {
    const rawPts = curve.getSpacedPoints(520);
    // Clip cleanly inside the [-249.5..+249.5] sculpted terrain bounds so zero water overhangs the world edge
    const clipped: THREE.Vector3[] = [];
    for (const p of rawPts) {
      if (p.x >= -249.5 && p.x <= 249.5 && p.z >= -249.5 && p.z <= 249.5) {
        clipped.push(p);
      }
    }
    if (clipped.length < 4) return;

    const lengthSegs = 260;
    const crossSegs = 12;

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

        positions[vIdx * 3] = Math.max(-249.8, Math.min(249.8, c.x + rx * offset));
        positions[vIdx * 3 + 1] = waterY;
        positions[vIdx * 3 + 2] = Math.max(-249.8, Math.min(249.8, c.z + rz * offset));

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
    // Stage 1 / Aquae Sulis v3: Exterior Sunken Staff Furnaces (S2 SW at Y_FURNACE_W=-1.30m & S1 NE at Y_FURNACE_E=-1.52m)
    // (Old v2 -4.0m basement pilae colliders, floating lamps & south tunnel sconces removed!)

    // Hero Interactive SW West Furnace (.glb) inside SW Stoking Yard (X=-50.2..-45.4, Z=7.9..15.0, Y=-1.30)
    // Rear brick flue presses flush against X=-44.9 firing East into West Caldarium O/P; firebox opens West toward stoker!
    const furnace = this.assets.cloneModel('hypocaust_furnace');
    furnace.position.set(-46.15, Y_FURNACE_W, 11.2);
    furnace.rotation.y = -Math.PI / 2;
    this.subGroup.add(furnace);
    this.fireboxDoor = furnace.getObjectByName('FireboxDoor') ?? undefined;
    this.bellowsTop = furnace.getObjectByName('BellowsTop') ?? undefined;
    this.colliders.push({ x: -46.15, z: 11.2, r: 1.15, yMin: Y_FURNACE_W - 0.5, yMax: Y_FURNACE_W + 2.4 });

    // NE East Furnace (S1: X=34.3, Z=-10.0, Y=-1.52) masonry firebox collider firing South into Women's Room F
    this.colliders.push({ x: 34.3, z: -8.8, r: 0.95, yMin: Y_FURNACE_E - 0.5, yMax: Y_FURNACE_E + 2.4 });

    // Oak Firewood Bundle Stack inside SW Furnace Stoking Yard (North side, clear of S2 door & central aisle)
    for (let i = 0; i < 6; i++) {
      const bundle = this.assets.cloneModel('firewood_bundle');
      const row = Math.floor(i / 3);
      const col = i % 3;
      bundle.position.set(-48.82 + col * 0.42 - row * 0.08, Y_FURNACE_W + 0.16 + row * 0.25, 8.8);
      bundle.rotation.y = (i % 2) * 0.18 - 0.08;
      this.subGroup.add(bundle);
    }

    // Staff Contraband & Wax-Sealed Contract Table inside SW Furnace Stoking Yard (South side, -48.4, Y_FURNACE_W, 14.0)
    const table = this.assets.cloneModel('linen_stand');
    table.position.set(-48.4, Y_FURNACE_W, 14.0);
    table.rotation.y = Math.PI;
    for (let i = 0; i < 3; i++) {
      const t = table.getObjectByName(`TowelStack_${i}`);
      if (t) t.visible = false;
    }
    this.subGroup.add(table);
    this.colliders.push({ x: -48.4, z: 14.0, r: 0.62, yMin: Y_FURNACE_W - 0.5, yMax: Y_FURNACE_W + 1.8 });

    const scroll = this.assets.cloneModel('contract_scroll');
    scroll.position.set(-48.2, Y_FURNACE_W + 0.98, 13.98);
    scroll.rotation.y = 0.4;
    this.subGroup.add(scroll);
    this.contractScrollMesh = scroll;

    const hemlockStash = this.assets.cloneModel('tool_hemlock');
    hemlockStash.position.set(-48.68, Y_FURNACE_W + 0.99, 14.02);
    this.subGroup.add(hemlockStash);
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

      // Authentic Aquae Sulis mineral water shader across all 7 pools!
      const isCircle = Boolean(rect.circle);
      const waterMat = createRomanWaterMaterial(this.assets.causticsTex, rect.waterStyle, isCircle);
      waterMat.uniforms.uTempNorm.value = Math.min(1, Math.max(0, (rect.targetTemp - 14) / 34));

      let waterGeo: THREE.BufferGeometry;
      if (rect.id === 'east_womens_north') {
        // Semicircular Lucas Bath North Domed Plunge (CX=22.35, CZ=-10.5, R=2.95, bulging North -Z!)
        waterGeo = new THREE.CircleGeometry(2.92, 28, 0, Math.PI);
      } else if (rect.id === 'east_womens_south') {
        // Twin NE Hot Plunge West (CX=30.2, CZ=-9.8, R=1.92 at Y=Y_HYP_FLOOR-0.15=+0.50!)
        waterGeo = new THREE.CircleGeometry(1.92, 28);
      } else if (rect.circle) {
        waterGeo = new THREE.CircleGeometry(rect.circle.radius - 0.03, 36);
      } else if (rect.id === 'caldarium_west') {
        // Apsidal-ended stadium shape matching Men's Oblong Hot Bath (X=-36.5..-29.6, Z=-5.0..-1.2, Y=+0.49)
        const sr = d * 0.5 - 0.03; // 1.87m
        const hs = Math.max(0.1, (w - 0.06) * 0.5 - sr); // 1.55m
        const shape = new THREE.Shape();
        shape.absarc(hs, 0, sr, -Math.PI / 2, Math.PI / 2, false);
        shape.absarc(-hs, 0, sr, Math.PI / 2, Math.PI * 1.5, false);
        shape.closePath();
        waterGeo = new THREE.ShapeGeometry(shape, 20);
        const posAttr = waterGeo.getAttribute('position');
        const uvAttr = waterGeo.getAttribute('uv');
        for (let i = 0; i < posAttr.count; i++) {
          uvAttr.setXY(i, posAttr.getX(i) / (w - 0.06) + 0.5, posAttr.getY(i) / (d - 0.06) + 0.5);
        }
        uvAttr.needsUpdate = true;
      } else {
        waterGeo = new THREE.PlaneGeometry(
          w - 0.06,
          d - 0.06,
          rect.id === 'impluvium' ? 32 : 18,
          rect.id === 'impluvium' ? 20 : 18
        );
      }

      const waterMesh = new THREE.Mesh(waterGeo, waterMat);
      waterMesh.rotation.x = -Math.PI / 2;
      waterMesh.position.set(rect.circle ? rect.circle.cx : cx, rect.waterY, rect.circle ? rect.circle.cz : cz);
      this.upperGroup.add(waterMesh);

      // Paired secondary basins sharing live pool shader uniforms!
      let extraWaterMesh: THREE.Mesh | undefined;
      if (rect.id === 'east_womens_north') {
        // Lucas Bath South Semicircular Domed Plunge (CX=22.35, CZ=+10.5, R=2.95, bulging South +Z!)
        const southApseGeo = new THREE.CircleGeometry(2.92, 28, Math.PI, Math.PI);
        extraWaterMesh = new THREE.Mesh(southApseGeo, waterMat);
        extraWaterMesh.rotation.x = -Math.PI / 2;
        extraWaterMesh.position.set(22.35, rect.waterY, 10.5);
        this.upperGroup.add(extraWaterMesh);
      } else if (rect.id === 'east_womens_south') {
        // Twin NE Hot Plunge East (CX=38.4, CZ=-9.8, R=1.92 at Y=+0.50!)
        const eastTwinGeo = new THREE.CircleGeometry(1.92, 28);
        extraWaterMesh = new THREE.Mesh(eastTwinGeo, waterMat);
        extraWaterMesh.rotation.x = -Math.PI / 2;
        extraWaterMesh.position.set(38.4, rect.waterY, -9.8);
        this.upperGroup.add(extraWaterMesh);
      } else if (rect.id === 'caldarium_west') {
        // Twin West Caldarium O & P apsidal hot-plunge water basins (X=-44.9, Z=8.4 & 13.0, R=1.40, Y=+0.49)
        for (const bz of [8.4, 13.0]) {
          const apseSemi = new THREE.Mesh(new THREE.CircleGeometry(1.40, 22, Math.PI * 0.5, Math.PI), waterMat);
          apseSemi.rotation.x = -Math.PI / 2;
          apseSemi.position.set(-44.9, rect.waterY, bz);
          const apseFront = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 2.78, 4, 8), waterMat);
          apseFront.rotation.x = -Math.PI / 2;
          apseFront.position.set(-44.76, rect.waterY, bz);
          this.upperGroup.add(apseSemi, apseFront);
          if (!extraWaterMesh) extraWaterMesh = apseSemi;
        }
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

      // Animated Thermal Inflow Jets & Lion Spouts (exact v3 pool rims!)
      if (rect.id === 'impluvium') {
        const spout = this.assets.cloneModel('lion_spout');
        spout.position.set(-10.8, 0.78, -4.6);
        spout.rotation.y = Math.PI * 0.25; // angled diagonally SE into the Great Bath!
        const jet = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.095, 1.35, 10), jetMat);
        jet.position.set(-10.44, 0.24, -4.24);
        jet.rotation.order = 'YXZ';
        jet.rotation.y = Math.PI * 0.25;
        jet.rotation.x = 0.42;
        this.upperGroup.add(spout, jet);
        runtime.waterJet = jet;
      } else if (rect.id === 'frigidarium') {
        // Circular Bath West rim spout clear of R=4.25 pool (-22.45 - 4.25 = -26.70)
        const spout = this.assets.cloneModel('lion_spout');
        spout.position.set(-26.85, 0.62, 0.0);
        spout.rotation.y = Math.PI / 2;
        const jet = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.068, 0.95, 10), jetMat);
        jet.position.set(-26.48, 0.22, 0.0);
        jet.rotation.z = -0.38;
        this.upperGroup.add(spout, jet);
        runtime.waterJet = jet;
      } else if (rect.id === 'tepidarium') {
        // Lucas Bath East rim spout clear of pool (maxX = 25.1)
        const spout = this.assets.cloneModel('lion_spout');
        spout.position.set(25.25, 0.62, 0.0);
        spout.rotation.y = -Math.PI / 2;
        const jet = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.072, 0.95, 10), jetMat);
        jet.position.set(24.88, 0.22, 0.0);
        jet.rotation.z = 0.38;
        this.upperGroup.add(spout, jet);
        runtime.waterJet = jet;
      }

      // Interactive Bronze Aqueduct Sluice Valves (clear of all v3 pool rims!)
      if (
        rect.id === 'impluvium' ||
        rect.id === 'frigidarium' ||
        rect.id === 'tepidarium' ||
        rect.id === 'east_womens_south'
      ) {
        const valve = this.assets.cloneModel('aqueduct_valve');
        if (rect.id === 'impluvium') {
          valve.position.set(-12.6, UPPER_Y, -6.2);
          valve.rotation.y = Math.PI * 0.25;
        } else if (rect.id === 'frigidarium') {
          valve.position.set(-17.8, UPPER_Y, -4.8);
          valve.rotation.y = 0;
        } else if (rect.id === 'tepidarium') {
          valve.position.set(18.1, UPPER_Y, 5.2);
          valve.rotation.y = Math.PI / 2;
        } else {
          valve.position.set(32.3, Y_HYP_FLOOR, -7.0);
          valve.rotation.y = 0;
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

    // THE SACRED SPRING (King's Spring 46°C Irregular Octagonal Reservoir at Y_SPRING_WATER = +0.55 m!)
    // Exact SS_TANK_POLY from blueprint/spec.py: reversed into CCW XY (wx, -wz) so rotation.x = -PI/2 maps exact (wx, +0.55, wz)!
    this.sacredSpringWaterMat = createRomanWaterMaterial(this.assets.causticsTex, 'sacred_spring_teal', false);
    this.sacredSpringWaterMat.uniforms.uTempNorm.value = 1.0;
    this.sacredSpringWaterMat.uniforms.uClarity.value = 0.88;
    const ssPoly: ReadonlyArray<[number, number]> = [
      [-30.5, -22.8],
      [-21.0, -23.4],
      [-14.8, -20.5],
      [-14.2, -14.2],
      [-17.8, -11.5],
      [-26.5, -11.4],
      [-31.4, -15.2],
      [-31.5, -20.2],
    ];
    const springShape = new THREE.Shape();
    for (let i = ssPoly.length - 1; i >= 0; i--) {
      const [wx, wz] = ssPoly[i];
      if (i === ssPoly.length - 1) springShape.moveTo(wx, -wz);
      else springShape.lineTo(wx, -wz);
    }
    springShape.closePath();
    const springGeo = new THREE.ShapeGeometry(springShape, 4);
    const spPos = springGeo.getAttribute('position');
    const spUv = springGeo.getAttribute('uv');
    for (let i = 0; i < spPos.count; i++) {
      spUv.setXY(i, (spPos.getX(i) - -31.5) / 17.3, (spPos.getY(i) - 11.4) / 12.0);
    }
    spUv.needsUpdate = true;
    const springMesh = new THREE.Mesh(springGeo, this.sacredSpringWaterMat);
    springMesh.rotation.x = -Math.PI / 2;
    springMesh.position.set(0.0, Y_SPRING_WATER, 0.0);
    this.upperGroup.add(springMesh);

    // Animated geothermal thermal rush pouring East through SLUICE -> ARCH into the North Great Drain (-13.2, 0.15, -16.9)!
    const overflowJet = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 1.05, 10), jetMat);
    overflowJet.position.set(-13.2, 0.15, -16.9);
    overflowJet.rotation.z = Math.PI * 0.42;
    this.upperGroup.add(overflowJet);
    this.springOverflowJet = overflowJet;

    // SUNKEN FLUSHED ROMAN LATRINES RUNNING WATER (X = -19.1..-14.1, Z = 17.5..23.0, Y_LATRINE = -0.76m!)
    // Running U-shaped flush trough at Y_LATRINE - 0.24 = -1.00m + shallow carved *tersorium* gutter at Y_LATRINE + 0.025!
    this.latrineWaterMat = createRomanWaterMaterial(this.assets.causticsTex, 'circular_aqua', false);
    this.latrineWaterMat.uniforms.uTempNorm.value = 0.08;
    this.latrineWaterMat.uniforms.uClarity.value = 0.78;
    const troughY = Y_LATRINE - 0.24; // -1.00 m
    const gutterY = Y_LATRINE + 0.025; // -0.735 m
    const latrineStrips: Array<[number, number, number, number, number]> = [
      // Deep U-shaped running flush trough beneath West, South & East stone keyhole benches
      [-18.92, troughY, 20.55, 0.42, 4.65],
      [-16.60, troughY, 22.84, 4.70, 0.42],
      [-14.28, troughY, 20.55, 0.42, 4.65],
      // Shallow open carved limestone *tersorium* sponge-stick hand-washing gutter in front of seats
      [-18.18, gutterY, 20.48, 0.18, 3.55],
      [-16.60, gutterY, 22.14, 3.36, 0.18],
      [-15.02, gutterY, 20.48, 0.18, 3.55],
    ];
    for (const [lx, ly, lz, lw, ld] of latrineStrips) {
      const strip = new THREE.Mesh(new THREE.PlaneGeometry(lw, ld, 8, 2), this.latrineWaterMat);
      strip.rotation.x = -Math.PI / 2;
      strip.position.set(lx, ly, lz);
      this.upperGroup.add(strip);
    }

    // REAL WALKABLE NORTH GREAT DRAIN WATER CHANNEL (Z = -17.0, X = -12.3..35.6, Y = SUB_Y + 0.08 = -1.92m!)
    this.greatDrainWaterMat = createRomanWaterMaterial(this.assets.causticsTex, 'lucas_warm', false);
    this.greatDrainWaterMat.uniforms.uTempNorm.value = 0.52;
    this.greatDrainWaterMat.uniforms.uClarity.value = 0.72;
    const drainWater = new THREE.Mesh(new THREE.PlaneGeometry(47.9, 0.92, 40, 2), this.greatDrainWaterMat);
    drainWater.rotation.x = -Math.PI / 2;
    drainWater.position.set(11.65, SUB_Y + 0.08, -17.0);
    this.subGroup.add(drainWater);
  }

  private buildDoors(): void {
    const bronze = this.assets.materials.antiqueBronze;
    const iron = this.assets.materials.forgedIron;

    for (const spec of DOORS) {
      // Every v3 door in blueprint.ts already carries its exact world orientation (D18 rotY=0 faces +Z into Room E!)
      const visualRotY = spec.rotY;
      const doorGroup = new THREE.Group();
      doorGroup.position.set(spec.x, spec.y, spec.z);
      doorGroup.rotation.y = visualRotY;

      let pivot: THREE.Object3D;
      let pivotRight: THREE.Object3D | undefined;
      let barMesh: THREE.Object3D | undefined;

      if (spec.isEntranceGate) {
        // Monumental Twin-Leaf Roman Bronze Grille Gate fitting Temple Precinct East Sanctuary Gate (T1, width = 3.8m)
        const leafW = spec.width * 0.485;
        const leafH = 2.85;
        const halfSpan = spec.width * 0.5;
        const buildGateLeaf = (dir: number): THREE.Group => {
          const leafPivot = new THREE.Group();
          leafPivot.position.set(dir * -halfSpan, 0, 0);
          const buildBar = (w: number, h: number, d: number, lx: number, ly: number, mat: THREE.Material) => {
            const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
            m.position.set(dir * lx, ly, 0);
            m.castShadow = true;
            m.receiveShadow = true;
            leafPivot.add(m);
          };
          buildBar(0.10, leafH, 0.10, 0.05, leafH * 0.5, bronze);
          buildBar(0.10, leafH, 0.10, leafW - 0.05, leafH * 0.5, bronze);
          buildBar(leafW, 0.12, 0.12, leafW * 0.5, 0.10, bronze);
          buildBar(leafW, 0.12, 0.12, leafW * 0.5, 1.45, bronze);
          buildBar(leafW, 0.12, 0.12, leafW * 0.5, leafH - 0.06, bronze);
          for (let i = 1; i <= 5; i++) {
            buildBar(0.045, leafH - 0.16, 0.045, (leafW / 6) * i, leafH * 0.5, iron);
          }
          return leafPivot;
        };
        pivot = buildGateLeaf(1);
        pivotRight = buildGateLeaf(-1);
        doorGroup.add(pivot, pivotRight);
      } else {
        const scaleX = spec.width / 1.62;

        const frame = this.assets.cloneModel('roman_door_frame');
        frame.scale.set(scaleX, 1, 1);
        doorGroup.add(frame);

        // Keep scale on the leaf (not doorGroup) so swinging open causes zero shear distortion!
        pivot = new THREE.Group();
        pivot.position.set(-0.80 * scaleX, 0, 0);
        const leaf = this.assets.cloneModel('roman_door_leaf');
        leaf.scale.set(scaleX, 1, 1);
        pivot.add(leaf);
        doorGroup.add(pivot);

        if (spec.barrable) {
          barMesh = this.assets.cloneModel('door_bar');
          barMesh.scale.set(scaleX, 1, 1);
          barMesh.position.set(1.22 * scaleX, 0.92, 0.34);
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
        const barScaleX = spec.width / 1.62;
        const cosR = Math.cos(visualRotY);
        const sinR = Math.sin(visualRotY);
        const lx = 0.85 * barScaleX;
        const lz = 0.42;
        const barWorldX = spec.x + lx * cosR + lz * sinR;
        const barWorldZ = spec.z - lx * sinR + lz * cosR;
        this.interactables.push({
          id: `${spec.id}_bar`,
          kind: 'door_bar',
          label: `${spec.label} Timber Bar`,
          position: new THREE.Vector3(barWorldX, spec.y + 1.25, barWorldZ),
          radius: 2.35,
          refId: spec.id,
        });
      }
    }
  }

  private buildPropsAndFixtures(): void {
    // 1. Register exact colliders for Great Bath piers, Drinking Pedestal, Temple Altar, Tholos, Temple front columns & South Gym portico!
    for (const [cx, cz] of COLUMN_POSITIONS) {
      if (cx === -22.0 && cz === -38.0) {
        // Temple Precinct Great Sacrificial Altar (Y = Y_TEMPLE_COURT = +1.15m)
        this.colliders.push({ x: cx, z: cz, r: 1.55, yMin: Y_TEMPLE_COURT - 0.5, yMax: Y_TEMPLE_COURT + 2.5 });
      } else if (cx === 9.5 && cz === -32.0) {
        // Freestanding Corinthian Tholos center in NE Civic Plaza (9.5, -32.0)
        this.colliders.push({ x: cx, z: cz, r: 3.1, yMin: Y_TEMPLE_COURT - 0.5, yMax: Y_TEMPLE_COURT + 6.5 });
      } else {
        // Great Bath 12 stepped masonry piers (6 North, 6 South at Z = +/-5.85)
        this.colliders.push({ x: cx, z: cz, r: 0.62, yMin: -0.5, yMax: 4.5 });
        this.addContactShadow(cx, UPPER_Y, cz, 0.86, 0.86);
      }
    }

    // Great Bath North Central Drinking Pedestal (0.0, -5.85)
    this.colliders.push({ x: 0.0, z: -5.85, r: 0.68, yMin: -0.5, yMax: 2.5 });

    // Temple of Sulis Minerva raised front portico columns & side return columns (Y = Y_TEMPLE_PODIUM = +3.35m!)
    for (const fz of [-42.2, -39.4, -36.6, -33.8]) {
      this.colliders.push({ x: -32.6, z: fz, r: 0.44, yMin: Y_TEMPLE_PODIUM - 0.4, yMax: Y_TEMPLE_PODIUM + 4.5 });
    }
    this.colliders.push({ x: -34.5, z: -42.2, r: 0.44, yMin: Y_TEMPLE_PODIUM - 0.4, yMax: Y_TEMPLE_PODIUM + 4.5 });
    this.colliders.push({ x: -34.5, z: -33.8, r: 0.44, yMin: Y_TEMPLE_PODIUM - 0.4, yMax: Y_TEMPLE_PODIUM + 4.5 });

    // South Outdoor Roman Gym (Palaestra) Dwarf-Wall Colonnade (Z = 18.3, X = -11.5..+29.5)
    for (let cx = -11.5; cx <= 29.6; cx += 3.4) {
      this.colliders.push({ x: Number(cx.toFixed(2)), z: 18.3, r: 0.30, yMin: -0.5, yMax: 3.5 });
    }

    // 2. Sculpted Classical Marble Statues & Imperial Busts (strictly clear of all 29 v3 openings & pool rims!)
    const statues: Array<{ x: number; y: number; z: number; rotY: number; bust?: boolean; scale?: number }> = [
      // Circular Bath NW corner classical statue (clear of R=4.25 pool & D5/D6/D7)
      { x: -26.8, y: UPPER_Y, z: -5.2, rotY: Math.PI * 0.25, scale: 0.85 },
      // Lucas Bath NW schola classical statue (clear of pool 19.6..25.1 & D3 at Z=-9.6..-6.8)
      { x: 18.0, y: UPPER_Y, z: -5.2, rotY: Math.PI * 0.25, scale: 0.82 },
      // Great Bath solid West & East center walls Imperial busts (clear of corner portals D1-D4!)
      { x: -15.7, y: UPPER_Y, z: 0.0, rotY: Math.PI / 2, bust: true, scale: 0.92 },
      { x: 15.7, y: UPPER_Y, z: 0.0, rotY: -Math.PI / 2, bust: true, scale: 0.92 },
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

    // 3. Gaius's Bathmaster Desk, Ledger Scroll & Bust inside Great Bath North-Central Alcove (GAIUS_DAIS!)
    // Leaves Cubby Rack #0 at (-2.0, -12.5) and Gaius at (0.2, topY, -11.8) completely unobstructed!
    const daisBust = this.assets.cloneModel('bust_imperial');
    daisBust.position.set(2.55, GAIUS_DAIS.topY, -12.45);
    daisBust.rotation.y = -Math.PI * 0.22;
    this.upperGroup.add(daisBust);

    const desk = this.assets.cloneModel('linen_stand');
    desk.position.set(1.45, GAIUS_DAIS.topY, -11.95);
    desk.rotation.y = 0; // faces South (+Z) overlooking the Great Bath!
    for (let i = 0; i < 3; i++) {
      const t = desk.getObjectByName(`TowelStack_${i}`);
      if (t) t.visible = false;
    }
    this.upperGroup.add(desk);
    const ledgerScroll = this.assets.cloneModel('contract_scroll');
    ledgerScroll.position.set(1.45, GAIUS_DAIS.topY + 0.98, -11.95);
    this.upperGroup.add(ledgerScroll);
    this.colliders.push({ x: 1.45, z: -11.95, r: 0.55, yMin: 0, yMax: 2.0 });

    // 4. Apodyterium Wooden Cubby Racks (Great Bath North Alcove + Women's East Apodyterium Room D)
    let slotCounter = 0;
    for (const rackSpec of CUBBY_RACKS) {
      const onDais =
        rackSpec.x >= GAIUS_DAIS.minX &&
        rackSpec.x <= GAIUS_DAIS.maxX &&
        rackSpec.z >= GAIUS_DAIS.minZ &&
        rackSpec.z <= GAIUS_DAIS.maxZ;
      const rackY = onDais ? GAIUS_DAIS.topY : UPPER_Y;
      const cosR = Math.cos(rackSpec.rotY);
      const sinR = Math.sin(rackSpec.rotY);

      const rack = this.assets.cloneModel('cubby_rack');
      rack.position.set(rackSpec.x, rackY, rackSpec.z);
      rack.rotation.y = rackSpec.rotY;
      this.upperGroup.add(rack);
      this.addContactShadow(
        rackSpec.x + sinR * 0.14,
        rackY,
        rackSpec.z + cosR * 0.14,
        Math.abs(cosR) > 0.5 ? 0.78 : 0.48,
        Math.abs(cosR) > 0.5 ? 0.48 : 0.78
      );
      this.colliders.push({ x: rackSpec.x, z: rackSpec.z, r: 0.52, yMin: rackY - 0.5, yMax: rackY + 2.5 });

      for (let s = 0; s < 2; s++) {
        const purseNode = rack.getObjectByName(`LootPurse_${s}`) ?? undefined;
        if (purseNode) purseNode.visible = false;
        const cId = `cubby_${rackSpec.index}_${s}`;
        const lx = s === 0 ? -0.36 : 0.36;
        const lz = 0.45;
        const worldPos = new THREE.Vector3(
          rackSpec.x + lx * cosR + lz * sinR,
          rackY + 1.05,
          rackSpec.z - lx * sinR + lz * cosR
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

    // 5. Campanian Oil & Strigil Grooming Alcoves on Raised Hypocaust Floors (alc.y = Y_HYP_FLOOR = +0.65m!)
    for (const alc of OIL_ALCOVES) {
      const ay = alc.y;
      const bench = this.assets.cloneModel('bench_marble');
      bench.position.set(alc.benchX, ay, alc.benchZ);
      bench.rotation.y = alc.rotY;
      this.upperGroup.add(bench);
      this.addContactShadow(alc.benchX, ay, alc.benchZ, 0.55, 1.15);

      const fwdX = Math.sin(alc.rotY); // -1 (West) in Room E, +1 (East) in Room L -> strictly INWARD!
      const fwdZ = Math.cos(alc.rotY);
      const sideSign = alc.id === 'alcove_oil_1' ? 1.0 : -1.0;
      const amphX = alc.benchX + fwdX * 0.68;
      const amphZ = alc.benchZ + fwdZ * 0.68 + sideSign * 0.68;

      const amphora = this.assets.cloneModel('amphora_oil');
      amphora.position.set(amphX, ay, amphZ);
      this.upperGroup.add(amphora);
      this.addContactShadow(amphX, ay, amphZ, 0.42, 0.42);
      this.colliders.push({ x: amphX, z: amphZ, r: 0.40, yMin: ay - 0.5, yMax: ay + 1.3 });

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
      glow.position.set(amphX, ay + 0.86, amphZ);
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
        position: new THREE.Vector3(amphX, ay + 0.75, amphZ),
        radius: 2.2,
        refId: alc.id,
      });
    }

    // 6. Linen Service Stands (Great Bath East Ambulatory + Women's Apodyterium Room D) & Carved Marble Labrum
    const atriumStand = this.assets.cloneModel('linen_stand');
    atriumStand.position.set(15.4, UPPER_Y, 3.6);
    atriumStand.rotation.y = -Math.PI / 2;
    this.upperGroup.add(atriumStand);
    for (let i = 0; i < 3; i++) {
      const t = atriumStand.getObjectByName(`TowelStack_${i}`);
      if (t) this.atriumLinenStacks.push(t);
    }
    this.addContactShadow(15.4, UPPER_Y, 3.6, 0.92, 0.62);
    this.colliders.push({ x: 15.4, z: 3.6, r: 0.62, yMin: -0.5, yMax: 1.5 });

    const tepStand = this.assets.cloneModel('linen_stand');
    tepStand.position.set(32.8, UPPER_Y, 10.4);
    tepStand.rotation.y = Math.PI;
    this.upperGroup.add(tepStand);
    for (let i = 0; i < 3; i++) {
      const t = tepStand.getObjectByName(`TowelStack_${i}`);
      if (t) this.tepidariumLinenStacks.push(t);
    }
    this.addContactShadow(32.8, UPPER_Y, 10.4, 0.92, 0.62);
    this.colliders.push({ x: 32.8, z: 10.4, r: 0.62, yMin: -0.5, yMax: 1.5 });

    // Classical Lathe Marble Labrum Rinse Basin on Great Bath East Ambulatory (13.8, 0, 1.8)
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
    labrumMesh.position.set(13.8, UPPER_Y, 1.8);
    labrumMesh.castShadow = true;
    labrumMesh.receiveShadow = true;
    const labrumRim = new THREE.Mesh(
      new THREE.TorusGeometry(0.47, 0.025, 10, 24),
      this.assets.materials.antiqueBronze
    );
    labrumRim.rotation.x = Math.PI / 2;
    labrumRim.position.set(13.8, 0.90, 1.8);
    const basinWater = new THREE.Mesh(
      new THREE.CircleGeometry(0.42, 20),
      new THREE.MeshStandardMaterial({ color: 0x26826d, roughness: 0.14, metalness: 0.12 })
    );
    basinWater.rotation.x = -Math.PI / 2;
    basinWater.position.set(13.8, 0.85, 1.8);
    this.upperGroup.add(labrumMesh, labrumRim, basinWater);
    this.addContactShadow(13.8, UPPER_Y, 1.8, 0.62, 0.62);
    this.colliders.push({ x: 13.8, z: 1.8, r: 0.52, yMin: -0.5, yMax: 1.3 });

    // 7. Bronze Pool Skimmer resting along the Great Bath SW Ambulatory (-14.6, 0.72, 4.8)
    const skimmer = this.assets.cloneModel('tool_skimmer');
    skimmer.position.set(-14.6, 0.72, 4.8);
    skimmer.rotation.x = Math.PI * 0.44;
    skimmer.rotation.z = 0.18;
    this.upperGroup.add(skimmer);
    this.skimmerWorldMesh = skimmer;

    // 8. West Caldarium Bronze Steam Damper Vent (-44.1, Y_HYP_FLOOR + 1.5, 9.5, facing East +X)
    const damper = this.assets.cloneModel('steam_damper');
    damper.position.set(-44.1, Y_HYP_FLOOR + 1.5, 9.5);
    damper.rotation.y = Math.PI / 2;
    this.upperGroup.add(damper);
    this.damperLever = damper.getObjectByName('DamperLever') ?? undefined;

    // 9. Grounded Standing Roman Iron Braziers + Flickering HDR Flames (aligned 1:1 to v3 lightingShader.ts!)
    const braziers: Array<[number, number, number]> = [
      // Great Bath Hall 4 corners + Gaius North Alcove flanker
      [-13.4, UPPER_Y, -6.8],
      [ 13.4, UPPER_Y, -6.8],
      [-13.4, UPPER_Y,  6.8],
      [ 13.4, UPPER_Y,  6.8],
      [  2.4, GAIUS_DAIS.topY, -10.9],
      // Sacred Spring South Viewing Passage (clear of D1 & W3 viewing windows)
      [-26.4, UPPER_Y, -8.4],
      // Temple of Sulis Minerva Pronaos flanking Cella threshold P0 (Y = Y_TEMPLE_PODIUM = +3.35m)
      [-34.2, Y_TEMPLE_PODIUM, -39.8],
      [-34.2, Y_TEMPLE_PODIUM, -36.2],
      // Men's West Suite (Room L, Circular Laconicum M & West Caldarium O/P at Y_HYP_FLOOR = +0.65m)
      [-30.5, Y_HYP_FLOOR,  3.2],
      [-35.2, Y_HYP_FLOOR, 13.7],
      [-41.5, Y_HYP_FLOOR, 10.8],
      // Women's East Suite (Room F Caldarium & Room E Tepidarium at Y_HYP_FLOOR = +0.65m)
      [ 38.6, Y_HYP_FLOOR, -4.2],
      [ 30.2, Y_HYP_FLOOR,  2.8],
    ];
    for (const [bx, by, bz] of braziers) {
      const br = this.assets.cloneModel('brazier_iron');
      br.position.set(bx, by, bz);
      this.upperGroup.add(br);
      this.addContactShadow(bx, by, bz, 0.52, 0.52);
      this.addFlameBillboard(bx, by + 1.18, bz, 0.36, false);
      this.colliders.push({ x: bx, z: bz, r: 0.34, yMin: by - 0.5, yMax: by + 1.5 });
    }

    // Sacred Flame burning atop the bronze fire-bowl of the Temple Sacrificial Altar (-22.0, Y_TEMPLE_COURT + 2.15, -38.0)!
    this.addFlameBillboard(-22.0, Y_TEMPLE_COURT + 2.15, -38.0, 0.58, false);
    this.addFlameBillboard(-21.95, Y_TEMPLE_COURT + 2.08, -37.95, 0.42, false);

    // Stage 1 Cutaway Mode (no roofs yet): skip floating roof-level hanging oil lamps so ZERO lamps float above cutaway walls!
    this.syncLinenVisuals();
  }

  private buildAtmosphericEffects(): void {
    this.skyDome = new MediterraneanSkyDome();
    this.upperGroup.add(this.skyDome.mesh);

    const softParticleTex = createSoftParticleTexture();
    this.dustMotes = new SunlitDustMotes(180, softParticleTex);
    this.upperGroup.add(this.dustMotes.points);

    // Exterior Sunken Staff Furnace roaring fire tongues (SW Furnace S2 & NE Furnace S1!)
    this.addFlameBillboard(-46.85, Y_FURNACE_W + 0.92, 11.2, 0.72, true);
    this.addFlameBillboard(34.3, Y_FURNACE_E + 0.95, -10.0, 0.72, true);

    // Stage 1 Cutaway Mode (no roofs yet): skip ceiling god-ray shafts so ZERO light cylinders float above cutaway walls!

    // 1. Iconic gentle geothermal steam drifting across the 23.6m emerald Great Bath water!
    this.greatBathSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: -11.0, maxX: 11.0, minZ: -4.8, maxZ: 4.8, baseY: 0.02 },
      20,
      2.6,
      [2.4, 4.2]
    );
    this.upperGroup.add(this.greatBathSteam.group);

    // 2. Dense billowing 46°C geothermal steam over the Irregular Octagonal Sacred Spring (Y = +0.65m)!
    this.sacredSpringSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: -30.0, maxX: -15.2, minZ: -22.2, maxZ: -12.4, baseY: Y_SPRING_WATER + 0.10 },
      26,
      4.4,
      [2.8, 4.6]
    );
    this.upperGroup.add(this.sacredSpringSteam.group);

    // 3. Thick Men's West Heated Suite & SW Laconicum steam clouds (stealth shroud at Y_HYP_FLOOR!)
    this.caldariumSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: -44.2, maxX: -28.8, minZ: -5.4, maxZ: 14.8, baseY: Y_HYP_FLOOR + 0.15 },
      38,
      3.8,
      [2.6, 4.6]
    );
    this.upperGroup.add(this.caldariumSteam.group);

    // 4. Warm thermal wisps rising over the Lucas Bath & Women's East Heated Suite
    this.tepidariumSteam = new SteamField(
      this.assets.steamPuffTex,
      { minX: 20.0, maxX: 39.8, minZ: -11.0, maxZ: 5.8, baseY: Y_HYP_FLOOR + 0.08 },
      24,
      2.8,
      [2.0, 3.4]
    );
    this.upperGroup.add(this.tepidariumSteam.group);

    // Exterior SW West Furnace (S2) Rising Ember Sparks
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
        position: new THREE.Vector3(-44.1, Y_HYP_FLOOR + 1.5, 9.5),
        radius: 2.5,
        refId: 'caldarium',
      },
      {
        id: 'furnace_firebox',
        kind: 'furnace',
        label: 'SW West Furnace Firebox (S2)',
        position: new THREE.Vector3(-47.05, Y_FURNACE_W + 0.95, 11.2),
        radius: 2.9,
        refId: 'furnace',
      },
      {
        id: 'furnace_bellows',
        kind: 'bellows',
        label: 'Hypocaust Draft Bellows',
        position: new THREE.Vector3(-46.35, Y_FURNACE_W + 0.9, 12.38),
        radius: 2.5,
        refId: 'bellows',
      },
      {
        id: 'praefurnium_woodpile',
        kind: 'woodpile',
        label: 'Oak Firewood Stack',
        position: new THREE.Vector3(-48.4, Y_FURNACE_W + 0.5, 8.8),
        radius: 2.4,
        refId: 'woodpile',
      },
      {
        id: 'linen_stand_atrium',
        kind: 'linen_stand',
        label: 'Great Bath Linen Service Stand',
        position: new THREE.Vector3(15.4, 0.9, 3.6),
        radius: 2.35,
        refId: 'atrium',
      },
      {
        id: 'linen_stand_tepidarium',
        kind: 'linen_stand',
        label: "Women's Apodyterium Linen Stand (Room D)",
        position: new THREE.Vector3(32.8, 0.9, 10.4),
        radius: 2.35,
        refId: 'tepidarium',
      },
      {
        id: 'atrium_wash_basin',
        kind: 'wash_basin',
        label: 'Marble Labrum Rinse Basin',
        position: new THREE.Vector3(13.8, 0.85, 1.8),
        radius: 2.25,
        refId: 'wash_basin',
      },
      {
        id: 'atrium_skimmer_rack',
        kind: 'skimmer_rack',
        label: 'Bronze Pool Skimmer',
        position: new THREE.Vector3(-14.6, 0.9, 4.8),
        radius: 2.25,
        refId: 'skimmer',
      },
      {
        id: 'praefurnium_contracts',
        kind: 'contract_table',
        label: 'Wax-Sealed Roman Contract',
        position: new THREE.Vector3(-48.2, Y_FURNACE_W + 1.0, 13.98),
        radius: 2.35,
        refId: 'contract',
      },
      {
        id: 'praefurnium_hemlock',
        kind: 'hemlock_stash',
        label: 'Hidden Hemlock Apothecary Phial',
        position: new THREE.Vector3(-48.68, Y_FURNACE_W + 1.0, 14.02),
        radius: 2.2,
        refId: 'hemlock',
      }
    );

    for (const p of POOLS) {
      this.interactables.push({
        id: `pool_${p.id}`,
        kind: 'pool',
        label: p.name,
        position: new THREE.Vector3((p.minX + p.maxX) * 0.5, p.waterY + 0.2, (p.minZ + p.maxZ) * 0.5),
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
      const scaleX = d.spec.width / 1.62;
      if (barred) {
        d.barMesh.position.set(0, 1.28, 0.31);
        d.barMesh.rotation.set(0, 0, 0);
      } else {
        d.barMesh.position.set(1.22 * scaleX, 0.92, 0.34);
        d.barMesh.rotation.set(0, 0, Math.PI / 2 - 0.14);
      }
    }
    return true;
  }

  public isDoorBlocking(x: number, z: number, nextX: number, nextZ: number, y: number): boolean {
    for (const d of this.doors.values()) {
      if (d.open && d.angle > 0.65) continue;
      if (d.spec.isEntranceGate) continue;
      if (Math.abs(y - d.spec.y) > 1.65) continue;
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
    // 0. Stage 1 Cutaway visibility + dynamic shadow focus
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

    // 3. Dramatic Diurnal Sunlight
    const sunArc = phase === 'dawn' ? 0.16 : phase === 'dusk' ? 0.90 : 0.22 + dayProgress * 0.66;
    const sunDirX = Math.cos(sunArc * Math.PI) * 0.34 + 0.32;
    const sunDirY = 0.78 + Math.sin(sunArc * Math.PI) * 0.14;
    const sunDirZ = 0.36;
    this.sunDir.set(sunDirX, sunDirY, sunDirZ).normalize();

    this.tmpVecA.set(camX, 0, camZ);
    this.updateSunShadowFocus(this.tmpVecA, isAerial);

    let sunStrength = 1.0;
    let duskFactor = 0.0;
    if (sunArc < 0.25) {
      this.sunLight.color.setRGB(1.0, 0.84, 0.56);
      this.sunLight.intensity = 3.55;
      this.hemiLight.color.setRGB(0.52, 0.70, 0.94);
      this.hemiLight.intensity = 0.32;
      sunStrength = 0.96;
    } else if (sunArc < 0.72) {
      this.sunLight.color.setRGB(1.0, 0.92, 0.76);
      this.sunLight.intensity = 3.9;
      this.hemiLight.color.setRGB(0.58, 0.76, 0.96);
      this.hemiLight.intensity = 0.36;
      sunStrength = 1.08;
    } else {
      const duskT = Math.min(1, (sunArc - 0.72) / 0.28);
      duskFactor = duskT;
      this.sunLight.color.setRGB(1.0, 0.56 - duskT * 0.22, 0.30 - duskT * 0.14);
      this.sunLight.intensity = 2.6 - duskT * 1.9;
      this.hemiLight.color.setRGB(0.32, 0.42, 0.68);
      this.hemiLight.intensity = 0.24 - duskT * 0.09;
      sunStrength = 0.75 - duskT * 0.55;
    }

    // 4. Push live linear-HDR Bath limestone GI, emerald caustics & flickering firelight shader uniforms!
    const lu = this.assets.lightingUniforms;
    lu.uTime.value = time;
    lu.uFurnaceHeat.value = furnaceHeat;
    lu.uSunStrength.value = sunStrength;
    lu.uDuskFactor.value = duskFactor;

    this.flameMat.uniforms.uTime.value = time;

    // 5. Atmospheric shaders, River Avon, all 7 thermal pools, Sacred Spring, Latrines & North Great Drain water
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

    // Sacred Spring live animated irregular-octagonal thermal surface & East SLUICE -> ARCH overflow jet
    this.sacredSpringWaterMat.uniforms.uTime.value = time;
    this.sacredSpringWaterMat.uniforms.uSunDir.value.copy(this.sunDir);
    this.sacredSpringWaterMat.uniforms.uSunColor.value.copy(sunColor);
    this.sacredSpringWaterMat.uniforms.uSkyColor.value.copy(skyZenith);
    if (this.springOverflowJet) {
      this.springOverflowJet.scale.x = 0.90 + Math.sin(time * 20) * 0.10;
      this.springOverflowJet.scale.z = 0.90 + Math.cos(time * 18) * 0.10;
    }

    // Sunken Flushed Roman Latrines running water channel animation
    if (this.latrineWaterMat) {
      this.latrineWaterMat.uniforms.uTime.value = time * 1.45;
      this.latrineWaterMat.uniforms.uSunDir.value.copy(this.sunDir);
      this.latrineWaterMat.uniforms.uSunColor.value.copy(sunColor);
      this.latrineWaterMat.uniforms.uSkyColor.value.copy(skyZenith);
    }

    // Real Walkable North Great Drain running overflow channel animation
    if (this.greatDrainWaterMat) {
      this.greatDrainWaterMat.uniforms.uTime.value = time * 1.35;
      this.greatDrainWaterMat.uniforms.uSunDir.value.copy(this.sunDir);
      this.greatDrainWaterMat.uniforms.uSunColor.value.copy(sunColor);
      this.greatDrainWaterMat.uniforms.uSkyColor.value.copy(skyZenith);
    }

    // Stage 1 Cutaway Mode: keep all 4 steam fields visible cleanly across open-top walls!
    const qScale = quality === 'high' ? 1.0 : quality === 'medium' ? 0.65 : 0.35;
    this.greatBathSteam.group.visible = true;
    this.sacredSpringSteam.group.visible = true;
    this.caldariumSteam.group.visible = true;
    this.tepidariumSteam.group.visible = true;

    this.greatBathSteam.update(dt, this.climates.atrium.steamDensity, time, qScale);
    this.sacredSpringSteam.update(dt, this.climates.sacred_spring.steamDensity, time, qScale);
    this.caldariumSteam.update(dt, this.climates.caldarium.steamDensity, time, qScale);
    const eastSteam = Math.max(this.climates.tepidarium.steamDensity, this.climates.east_womens.steamDensity);
    this.tepidariumSteam.update(dt, eastSteam, time, qScale);

    for (const alc of this.oilAlcoves) {
      alc.poisonGlow.visible = alc.state.poisoned;
      if (alc.state.poisoned) {
        alc.poisonGlow.scale.setScalar(0.92 + Math.sin(time * 4.2) * 0.12);
      }
    }

    // 6. Exterior Sunken Dual Furnaces (S2 SW & S1 NE) firelights & rising ember sparks
    const flicker = 0.84 + Math.sin(time * 14.3) * 0.09 + Math.cos(time * 24.7) * 0.07;
    const eastFlicker = 0.84 + Math.sin(time * 13.1 + 1.8) * 0.09 + Math.cos(time * 22.3 + 0.9) * 0.07;
    this.assets.materials.emberGlow.emissiveIntensity = 0.8 + furnaceHeat * 4.6 * flicker;

    this.furnaceLight.intensity = (6.0 + furnaceHeat * 28.0) * flicker;
    this.furnaceLight.position.set(
      -47.35 + Math.sin(time * 7.8) * 0.06,
      Y_FURNACE_W + 1.15 + Math.cos(time * 11.4) * 0.05,
      11.2 + Math.sin(time * 9.2) * 0.08
    );

    this.eastFurnaceLight.intensity = (5.0 + furnaceHeat * 24.0) * eastFlicker;
    this.eastFurnaceLight.position.set(
      34.3 + Math.sin(time * 8.4 + 1.2) * 0.08,
      Y_FURNACE_E + 0.95 + Math.cos(time * 10.6 + 0.7) * 0.05,
      -10.0 + Math.sin(time * 7.2) * 0.06
    );

    const posAttr = this.furnaceSparks.geometry.getAttribute('position') as THREE.BufferAttribute;
    for (let i = 0; i < this.sparkPhases.length; i++) {
      this.sparkPhases[i] = (this.sparkPhases[i] + dt * (0.35 + furnaceHeat * 0.85)) % 1.0;
      const p = this.sparkPhases[i];
      this.sparkPositions[i * 3] = -46.9 + Math.cos(time * 1.9 + i * 2.3) * 0.32 - p * 0.52;
      this.sparkPositions[i * 3 + 1] = Y_FURNACE_W + 0.55 + p * 1.65;
      this.sparkPositions[i * 3 + 2] = 11.2 + Math.sin(time * 2.1 + i * 3.7) * 0.42;
    }
    posAttr.needsUpdate = true;
    this.furnaceSparks.visible = furnaceHeat > 0.1;
  }
}
