import * as THREE from 'three';
import { GLTFLoader, GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
import {
  applyRomanArchitecturalLighting,
  createSharedLightingUniforms,
  RomanLightingUniforms,
} from '../world/lightingShader';

export interface PbrMaterialSet {
  // Authentic Bath Roman Baths (Aquae Sulis) PBR Materials
  bathLimestone: THREE.MeshStandardMaterial;
  bathWeatheredStone: THREE.MeshStandardMaterial;
  bathFlagstone: THREE.MeshStandardMaterial;
  bathLead: THREE.MeshStandardMaterial;
  bathOpusSigninum: THREE.MeshStandardMaterial;
  bathSinterStone: THREE.MeshStandardMaterial;
  bathGorgonPediment: THREE.MeshStandardMaterial;
  bathHippocampMosaic: THREE.MeshStandardMaterial;
  bathTerracottaRoof: THREE.MeshStandardMaterial;
  bathCofferedVault: THREE.MeshStandardMaterial;
  bathVaultPlaster: THREE.MeshStandardMaterial;
  bathGymSand: THREE.MeshStandardMaterial;
  bathCarvedFrieze: THREE.MeshStandardMaterial;
  gildedGold: THREE.MeshStandardMaterial;
  // Shared classical materials for props & subterranean hypocaust
  travertine: THREE.MeshStandardMaterial;
  travertineFine: THREE.MeshStandardMaterial;
  travertineMolding: THREE.MeshStandardMaterial;
  pompeiiFresco: THREE.MeshStandardMaterial;
  mosaicNeptune: THREE.MeshStandardMaterial;
  mosaicGeometric: THREE.MeshStandardMaterial;
  marbleFrieze: THREE.MeshStandardMaterial;
  sootBrick: THREE.MeshStandardMaterial;
  poolMarble: THREE.MeshStandardMaterial;
  wetMarble: THREE.MeshStandardMaterial;
  cofferedCeiling: THREE.MeshStandardMaterial;
  opusSectile: THREE.MeshStandardMaterial;
  cedarWood: THREE.MeshStandardMaterial;
  antiqueBronze: THREE.MeshStandardMaterial;
  forgedIron: THREE.MeshStandardMaterial;
  polishedMarble: THREE.MeshStandardMaterial;
  emberGlow: THREE.MeshStandardMaterial;
  // Sculpted Somerset valley terrain, Roman road & organic 3D foliage PBR materials
  terrainGrass: THREE.MeshStandardMaterial;
  terrainRiverbank: THREE.MeshStandardMaterial;
  terrainCobble: THREE.MeshStandardMaterial;
  barkOak: THREE.MeshStandardMaterial;
  barkCypress: THREE.MeshStandardMaterial;
  leavesOak: THREE.MeshStandardMaterial;
  leavesCypress: THREE.MeshStandardMaterial;
  leavesWillow: THREE.MeshStandardMaterial;
  riverReeds: THREE.MeshStandardMaterial;
}

export interface LoadedCharacterAsset {
  scene: THREE.Object3D;
  animations: THREE.AnimationClip[];
}

const BATH_WING_MODELS = [
  'as_great_bath',
  'as_sacred_spring',
  'as_temple_precinct',
  'as_north_plaza_tholos',
  'as_west_baths_mens',
  'as_east_baths_womens',
  'as_south_gym_palaestra',
  'as_subterranean_hypocausts',
] as const;

const LANDSCAPE_MODELS = [
  'as_somerset_town_valley',
  'tree_oak',
  'tree_cypress',
  'tree_willow',
  'bush_hedgerow',
  'river_reeds',
] as const;

const ARCH_MODELS = [
  ...BATH_WING_MODELS,
  ...LANDSCAPE_MODELS,
  'column_corinthian',
  'arch_colonnade',
  'alcove_niche',
  'roman_door_frame',
  'roman_door_leaf',
  'door_bar',
  'hypocaust_furnace',
  'hypocaust_pilae',
] as const;

const PROP_MODELS = [
  'statue_classical',
  'bust_imperial',
  'lion_spout',
  'brazier_iron',
  'oil_lamp_hanging',
  'amphora_oil',
  'bench_marble',
  'cubby_rack',
  'linen_stand',
  'aqueduct_valve',
  'steam_damper',
  'firewood_bundle',
  'linen_towel',
  'contract_scroll',
  'tool_pugio',
  'tool_strigil',
  'tool_mallet',
  'tool_skimmer',
  'tool_hemlock',
] as const;

const CHAR_MODELS = [
  'char_plebeian',
  'char_merchant',
  'char_senator',
  'char_gaius',
  'char_servus',
  'char_guard',
] as const;

export type ArchModelName = (typeof ARCH_MODELS)[number];
export type PropModelName = (typeof PROP_MODELS)[number];
export type CharModelName = (typeof CHAR_MODELS)[number];
export type AnyModelName = ArchModelName | PropModelName | CharModelName;

export class AssetBank {
  public materials!: PbrMaterialSet;
  public lightingUniforms!: RomanLightingUniforms;
  public causticsTex!: THREE.Texture;
  public steamPuffTex!: THREE.Texture;
  public bloodDecalTex!: THREE.Texture;
  public contactShadowTex!: THREE.Texture;
  public edgeAoTex!: THREE.Texture;

  private gltfCache = new Map<string, GLTF>();
  private textureLoader = new THREE.TextureLoader();
  private gltfLoader = new GLTFLoader();
  private maxAnisotropy = 4;

  public async loadAll(
    renderer: THREE.WebGLRenderer,
    onProgress?: (pct: number, label: string) => void
  ): Promise<void> {
    this.maxAnisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
    const allModels: string[] = [...ARCH_MODELS, ...PROP_MODELS, ...CHAR_MODELS];
    const totalSteps = 34 + allModels.length;
    let done = 0;

    const bump = (label: string) => {
      done++;
      if (onProgress) onProgress(Math.min(100, Math.round((done / totalSteps) * 100)), label);
    };

    const loadTex = async (path: string, srgb = false, repeatX = 1, repeatY = 1): Promise<THREE.Texture> => {
      const tex = await this.textureLoader.loadAsync(`./assets/textures/${path}`);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(repeatX, repeatY);
      tex.anisotropy = this.maxAnisotropy;
      if (srgb) tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    };

    const [causticsTex, steamPuffTex, bloodDecalTex, contactShadowTex, edgeAoTex] = await Promise.all([
      loadTex('caustics_tile.png', false, 1, 1),
      loadTex('steam_puff.png', true, 1, 1),
      loadTex('blood_decal.png', true, 1, 1),
      loadTex('contact_shadow.png', true, 1, 1),
      loadTex('edge_ao.png', true, 1, 1),
    ]);
    for (const t of [steamPuffTex, bloodDecalTex, contactShadowTex, edgeAoTex]) {
      t.wrapS = THREE.ClampToEdgeWrapping;
      t.wrapT = THREE.ClampToEdgeWrapping;
    }
    this.causticsTex = causticsTex;
    this.steamPuffTex = steamPuffTex;
    this.bloodDecalTex = bloodDecalTex;
    this.contactShadowTex = contactShadowTex;
    this.edgeAoTex = edgeAoTex;
    this.lightingUniforms = createSharedLightingUniforms(causticsTex);
    bump('Loaded optical water caustics & geothermal steam shaders…');
    bump('Loaded grounded contact shadows & edge AO…');

    const makeArchPbr = async (
      prefix: string,
      opts: {
        name?: string;
        repeatX?: number;
        repeatY?: number;
        roughness?: number;
        metalness?: number;
        normalScale?: number;
        color?: number;
        clamp?: boolean;
        envMapIntensity?: number;
        wetFloor?: boolean;
        receiveCaustics?: boolean;
        isSubterranean?: boolean;
        isTerrain?: boolean;
      } = {}
    ): Promise<THREE.MeshStandardMaterial> => {
      const rx = opts.repeatX ?? 1;
      const ry = opts.repeatY ?? 1;
      const [map, normalMap, roughnessMap] = await Promise.all([
        loadTex(`${prefix}_albedo.jpg`, true, rx, ry),
        loadTex(`${prefix}_normal.jpg`, false, rx, ry),
        loadTex(`${prefix}_roughness.jpg`, false, rx, ry),
      ]);
      if (opts.clamp) {
        for (const t of [map, normalMap, roughnessMap]) {
          t.wrapS = THREE.ClampToEdgeWrapping;
          t.wrapT = THREE.ClampToEdgeWrapping;
        }
      }
      bump(`Preparing ${prefix.replace(/_/g, ' ')} stonework…`);
      const mat = new THREE.MeshStandardMaterial({
        name: opts.name ?? prefix,
        color: opts.color ?? 0xffffff,
        map,
        normalMap,
        normalScale: new THREE.Vector2(opts.normalScale ?? 1.0, opts.normalScale ?? 1.0),
        roughnessMap,
        roughness: opts.roughness ?? 1.0,
        metalness: opts.metalness ?? 0.0,
        envMapIntensity: opts.envMapIntensity ?? 0.72,
      });
      return applyRomanArchitecturalLighting(mat, this.lightingUniforms, {
        wetFloor: opts.wetFloor,
        receiveCaustics: opts.receiveCaustics,
        isSubterranean: opts.isSubterranean,
        isTerrain: opts.isTerrain,
      });
    };

    const makeFoliagePbr = async (filename: string, name: string, tint = 0xcfd6b8): Promise<THREE.MeshStandardMaterial> => {
      const tex = await this.textureLoader.loadAsync(`./assets/textures/${filename}`);
      // CRITICAL: Match Blender glTF 2.0 UV orientation so weeping willow curtains hang downward & river reeds stand upright!
      tex.flipY = false;
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.wrapS = THREE.ClampToEdgeWrapping;
      tex.wrapT = THREE.ClampToEdgeWrapping;
      tex.anisotropy = this.maxAnisotropy;
      bump(`Preparing ${name.replace(/([A-Z])/g, ' $1').trim().toLowerCase()} foliage…`);
      const mat = new THREE.MeshStandardMaterial({
        name,
        color: tint,
        map: tex,
        alphaTest: 0.40,
        side: THREE.DoubleSide,
        roughness: 0.78,
        metalness: 0.0,
        envMapIntensity: 0.36,
      });
      return applyRomanArchitecturalLighting(mat, this.lightingUniforms, {
        isFoliage: true,
        windSway: true,
        foliageTranslucency: true,
        receiveCaustics: false,
      });
    };

    // Load authentic Aquae Sulis Bath stone, Mendip lead, Gorgon pediment, Hippocamp mosaic, Somerset terrain & foliage textures!
    const [
      bathLimestone,
      bathWeatheredStone,
      bathFlagstone,
      bathLead,
      bathOpusSigninum,
      bathSinterStone,
      bathGorgonPediment,
      bathHippocampMosaic,
      bathTerracottaRoof,
      travertine,
      pompeiiFresco,
      mosaicNeptune,
      mosaicGeometric,
      marbleFrieze,
      sootBrick,
      poolMarble,
      cofferedCeiling,
      opusSectile,
      cedarWood,
      antiqueBronze,
      terrainGrass,
      terrainRiverbank,
      terrainCobble,
      barkOak,
      barkCypress,
      leavesOak,
      leavesCypress,
      leavesWillow,
      riverReeds,
    ] = await Promise.all([
      makeArchPbr('bath_limestone', { repeatX: 1, repeatY: 1, normalScale: 1.35, roughness: 0.92, envMapIntensity: 0.65 }),
      makeArchPbr('bath_weathered_stone', { repeatX: 1, repeatY: 1, normalScale: 1.35, roughness: 0.94, envMapIntensity: 0.68, wetFloor: true }),
      makeArchPbr('bath_flagstone', { repeatX: 1, repeatY: 1, normalScale: 1.35, roughness: 0.85, envMapIntensity: 0.95, wetFloor: true }),
      makeArchPbr('bath_lead', { repeatX: 1, repeatY: 1, normalScale: 1.45, metalness: 0.45, roughness: 0.72, envMapIntensity: 1.1, wetFloor: true }),
      makeArchPbr('bath_opus_signinum', { repeatX: 1, repeatY: 1, normalScale: 1.15, roughness: 0.92, envMapIntensity: 0.52 }),
      makeArchPbr('bath_sinter_stone', { repeatX: 1, repeatY: 1, normalScale: 1.5, roughness: 0.76, envMapIntensity: 0.9, wetFloor: true }),
      makeArchPbr('bath_gorgon_pediment', { clamp: true, normalScale: 1.85, roughness: 0.88, envMapIntensity: 0.65, receiveCaustics: false }),
      makeArchPbr('bath_hippocamp_mosaic', { clamp: true, normalScale: 1.35, roughness: 0.65, envMapIntensity: 0.95, wetFloor: true }),
      makeArchPbr('bath_terracotta_roof', { repeatX: 1, repeatY: 1, normalScale: 1.55, roughness: 0.92, envMapIntensity: 0.55, receiveCaustics: false }),
      makeArchPbr('travertine', { repeatX: 2, repeatY: 2, normalScale: 1.25, envMapIntensity: 0.65 }),
      makeArchPbr('pompeii_fresco', { clamp: true, normalScale: 0.85, envMapIntensity: 0.55 }),
      makeArchPbr('mosaic_neptune', { clamp: true, normalScale: 1.2, roughness: 0.52, envMapIntensity: 0.95, wetFloor: true }),
      makeArchPbr('mosaic_geometric', { repeatX: 3, repeatY: 3, normalScale: 1.15, roughness: 0.58, envMapIntensity: 0.9, wetFloor: true }),
      makeArchPbr('marble_frieze', { repeatX: 1, repeatY: 1, normalScale: 1.55, envMapIntensity: 0.7 }),
      makeArchPbr('soot_brick', { repeatX: 1, repeatY: 1, normalScale: 1.5, envMapIntensity: 0.42, receiveCaustics: false, isSubterranean: true }),
      makeArchPbr('pool_marble', { repeatX: 2, repeatY: 2, normalScale: 0.95, roughness: 0.34, envMapIntensity: 1.15, wetFloor: true }),
      makeArchPbr('coffered_ceiling', { repeatX: 1, repeatY: 1, normalScale: 1.45, envMapIntensity: 0.55 }),
      makeArchPbr('opus_sectile', { repeatX: 4, repeatY: 4, normalScale: 0.95, roughness: 0.46, envMapIntensity: 1.05, wetFloor: true }),
      makeArchPbr('cedar_wood', { repeatX: 1, repeatY: 1, normalScale: 1.1, envMapIntensity: 0.65, receiveCaustics: false }),
      makeArchPbr('roman_bronze', { repeatX: 1, repeatY: 1, metalness: 0.88, roughness: 0.42, normalScale: 0.95, envMapIntensity: 1.45 }),
      makeArchPbr('terrain_grass', { name: 'SomersetGrass', repeatX: 1, repeatY: 1, isTerrain: true, receiveCaustics: false, roughness: 0.94, normalScale: 1.25, envMapIntensity: 0.48 }),
      makeArchPbr('terrain_riverbank', { name: 'SomersetRiverbank', repeatX: 1, repeatY: 1, isTerrain: true, wetFloor: true, receiveCaustics: false, roughness: 0.85, normalScale: 1.35, envMapIntensity: 0.65 }),
      makeArchPbr('terrain_cobble', { name: 'RomanCobbleRoad', repeatX: 1, repeatY: 1, isTerrain: true, receiveCaustics: false, roughness: 0.88, normalScale: 1.4, envMapIntensity: 0.62 }),
      makeArchPbr('foliage_bark_oak', { name: 'TreeBarkOak', repeatX: 1, repeatY: 1, receiveCaustics: false, roughness: 0.92, normalScale: 1.4, envMapIntensity: 0.48 }),
      makeArchPbr('foliage_bark_cypress', { name: 'TreeBarkCypress', repeatX: 1, repeatY: 1, receiveCaustics: false, roughness: 0.90, normalScale: 1.35, envMapIntensity: 0.48 }),
      makeFoliagePbr('foliage_oak_leaves.png', 'LeavesOak', 0xcbd4b0),
      makeFoliagePbr('foliage_cypress_leaves.png', 'LeavesCypress', 0xc4d0b2),
      makeFoliagePbr('foliage_willow_leaves.png', 'LeavesWillow', 0xb6c49a),
      makeFoliagePbr('foliage_river_reeds.png', 'RiverReeds', 0xc4cea8),
    ]);

    bump('Calibrating Bath honey-limestone, hollow-voussoir vaults & gilded bronze…');

    // Warm Bath-stone tinted coffered barrel vault (hollow terracotta box-flue voussoirs)
    const bathCofferedVault = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xe6c8a8,
        map: cofferedCeiling.map,
        normalMap: cofferedCeiling.normalMap,
        normalScale: new THREE.Vector2(1.55, 1.55),
        roughnessMap: cofferedCeiling.roughnessMap,
        roughness: 0.92,
        envMapIntensity: 0.55,
      }),
      this.lightingUniforms
    );

    // Smooth pale cream Roman lime-concrete vault stucco (Bath Roman Baths Museum 4th-century scale model)
    const bathVaultPlaster = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        name: 'BathVaultPlaster',
        color: 0xebe3d5,
        normalMap: bathLimestone.normalMap,
        normalScale: new THREE.Vector2(0.42, 0.42),
        roughnessMap: bathLimestone.roughnessMap,
        roughness: 0.86,
        envMapIntensity: 0.62,
      }),
      this.lightingUniforms
    );

    // Warm golden Roman Palaestra athletic wrestling sand for the South Outdoor Roman Gym
    const bathGymSand = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        name: 'BathGymSand',
        color: 0xd4b67c,
        normalMap: bathFlagstone.normalMap,
        normalScale: new THREE.Vector2(0.55, 0.55),
        roughnessMap: bathFlagstone.roughnessMap,
        roughness: 0.96,
        envMapIntensity: 0.36,
      }),
      this.lightingUniforms,
      { receiveCaustics: false }
    );

    // Warm honey-gold carved Bath limestone frieze & capitals
    const bathCarvedFrieze = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xecd9b8,
        map: marbleFrieze.map,
        normalMap: marbleFrieze.normalMap,
        normalScale: new THREE.Vector2(1.5, 1.5),
        roughnessMap: marbleFrieze.roughnessMap,
        roughness: 0.86,
        envMapIntensity: 0.72,
      }),
      this.lightingUniforms
    );

    // Gilded bronze cult statue of Sulis Minerva inside the Temple cella
    const gildedGold = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xf0c252,
        metalness: 0.94,
        roughness: 0.24,
        normalMap: antiqueBronze.normalMap,
        normalScale: new THREE.Vector2(0.55, 0.55),
        envMapIntensity: 1.85,
      }),
      this.lightingUniforms,
      { receiveCaustics: false }
    );

    const travertineFine = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xefe0c4,
        map: bathLimestone.map,
        normalMap: bathLimestone.normalMap,
        normalScale: new THREE.Vector2(1.15, 1.15),
        roughnessMap: bathLimestone.roughnessMap,
        roughness: 0.88,
        envMapIntensity: 0.7,
      }),
      this.lightingUniforms
    );

    const travertineMolding = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xe4d1b0,
        map: bathLimestone.map,
        normalMap: bathLimestone.normalMap,
        normalScale: new THREE.Vector2(1.0, 1.0),
        roughness: 0.62,
        envMapIntensity: 0.68,
      }),
      this.lightingUniforms
    );

    const forgedIron = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0x3b3632,
        roughness: 0.48,
        metalness: 0.86,
        normalMap: antiqueBronze.normalMap,
        normalScale: new THREE.Vector2(0.8, 0.8),
        envMapIntensity: 1.35,
      }),
      this.lightingUniforms,
      { receiveCaustics: false }
    );

    const polishedMarble = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xf4ead6,
        map: bathLimestone.map,
        normalMap: bathLimestone.normalMap,
        normalScale: new THREE.Vector2(0.45, 0.45),
        roughness: 0.28,
        metalness: 0.04,
        envMapIntensity: 1.05,
      }),
      this.lightingUniforms
    );

    const wetMarble = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xbcb09a,
        map: bathWeatheredStone.map,
        normalMap: bathWeatheredStone.normalMap,
        normalScale: new THREE.Vector2(0.5, 0.5),
        roughness: 0.14,
        metalness: 0.08,
        envMapIntensity: 1.35,
      }),
      this.lightingUniforms
    );

    const emberGlow = new THREE.MeshStandardMaterial({
      color: 0x2c1108,
      emissive: new THREE.Color(0xff520a),
      emissiveIntensity: 4.5,
      roughness: 0.92,
    });

    this.materials = {
      bathLimestone,
      bathWeatheredStone,
      bathFlagstone,
      bathLead,
      bathOpusSigninum,
      bathSinterStone,
      bathGorgonPediment,
      bathHippocampMosaic,
      bathTerracottaRoof,
      bathCofferedVault,
      bathVaultPlaster,
      bathGymSand,
      bathCarvedFrieze,
      gildedGold,
      travertine,
      travertineFine,
      travertineMolding,
      pompeiiFresco,
      mosaicNeptune,
      mosaicGeometric,
      marbleFrieze,
      sootBrick,
      poolMarble,
      wetMarble,
      cofferedCeiling,
      opusSectile,
      cedarWood,
      antiqueBronze,
      forgedIron,
      polishedMarble,
      emberGlow,
      terrainGrass,
      terrainRiverbank,
      terrainCobble,
      barkOak,
      barkCypress,
      leavesOak,
      leavesCypress,
      leavesWillow,
      riverReeds,
    };

    const batchSize = 6;
    for (let i = 0; i < allModels.length; i += batchSize) {
      const slice = allModels.slice(i, i + batchSize);
      await Promise.all(
        slice.map(async (name) => {
          try {
            const gltf = await this.gltfLoader.loadAsync(`./assets/models/${name}.glb`);
            const isBathWing = name.startsWith('as_');
            const isLandscape = name === 'as_somerset_town_valley';
            const isTree = name.startsWith('tree_');
            const shouldCast =
              isBathWing ||
              isTree ||
              name === 'column_corinthian' ||
              name === 'arch_colonnade' ||
              name === 'statue_classical' ||
              name === 'brazier_iron' ||
              name === 'hypocaust_pilae';
            this.enhanceGltfMaterials(gltf.scene, name.startsWith('char_'), shouldCast, isLandscape);
            this.gltfCache.set(name, gltf);
          } catch (err) {
            console.warn(`[AssetBank] Failed to load ${name}.glb`, err);
          }
          bump(`Loading 3D model: ${name.replace(/_/g, ' ')}…`);
        })
      );
    }
  }

  private enhanceGltfMaterials(
    root: THREE.Object3D,
    isCharacter: boolean,
    castShadow = false,
    isLandscape = false
  ): void {
    root.traverse((obj) => {
      if (!(obj instanceof THREE.Mesh)) return;
      obj.castShadow = isCharacter || castShadow;
      obj.receiveShadow = true;

      const mat = obj.material;
      if (!(mat instanceof THREE.MeshStandardMaterial)) return;
      const rawName = mat.name || '';
      const mName = rawName.toLowerCase();
      obj.userData.sourceMaterial = rawName;

      if (isCharacter) {
        const isSkin = mName.includes('skin') || mName.includes('face');
        if (
          mName.includes('lorica') ||
          mName.includes('bronze') ||
          mName.includes('gold') ||
          mName.includes('steel') ||
          mName.includes('helmet') ||
          mName.includes('greave')
        ) {
          mat.envMapIntensity = 1.55;
        } else if (isSkin) {
          mat.roughness = Math.min(0.62, Math.max(0.42, mat.roughness));
          mat.envMapIntensity = 0.68;
        } else {
          mat.envMapIntensity = 0.58;
        }
        applyRomanArchitecturalLighting(mat, this.lightingUniforms, {
          isCharacter: true,
          isSkin,
          receiveCaustics: true,
        });
        return;
      }

      // Bind sculpted Somerset terrain, Roman road & organic 3D foliage Blender materials!
      if (mName.includes('somersetgrass')) {
        obj.material = this.materials.terrainGrass;
        if (isLandscape) obj.castShadow = false;
      } else if (mName.includes('somersetriverbank')) {
        obj.material = this.materials.terrainRiverbank;
        if (isLandscape) obj.castShadow = false;
      } else if (mName.includes('romancobbleroad')) {
        obj.material = this.materials.terrainCobble;
        if (isLandscape) obj.castShadow = false;
      } else if (mName.includes('treebarkoak')) {
        obj.material = this.materials.barkOak;
      } else if (mName.includes('treebarkcypress')) {
        obj.material = this.materials.barkCypress;
      } else if (mName.includes('leavesoak')) {
        obj.material = this.materials.leavesOak;
      } else if (mName.includes('leavescypress')) {
        obj.material = this.materials.leavesCypress;
      } else if (mName.includes('leaveswillow')) {
        obj.material = this.materials.leavesWillow;
      } else if (mName.includes('riverreeds')) {
        obj.material = this.materials.riverReeds;
      } else if (mName.includes('bathlimestone')) {
        // Bind authentic Aquae Sulis Blender materials to our custom Bath PBR shader sets!
        obj.material = this.materials.bathLimestone;
      } else if (mName.includes('bathweatheredstone')) {
        obj.material = this.materials.bathWeatheredStone;
      } else if (mName.includes('bathflagstone')) {
        obj.material = this.materials.bathFlagstone;
      } else if (mName.includes('bathmendiplead')) {
        obj.material = this.materials.bathLead;
      } else if (mName.includes('bathopussigninum')) {
        obj.material = this.materials.bathOpusSigninum;
      } else if (mName.includes('bathsinterstone')) {
        obj.material = this.materials.bathSinterStone;
      } else if (mName.includes('bathcofferedvault')) {
        obj.material = this.materials.bathCofferedVault;
      } else if (mName.includes('bathvaultplaster')) {
        obj.material = this.materials.bathVaultPlaster;
      } else if (mName.includes('bathgymsand')) {
        obj.material = this.materials.bathGymSand;
      } else if (mName.includes('bathterracottaroof')) {
        obj.material = this.materials.bathTerracottaRoof;
      } else if (mName.includes('bathgorgonpediment')) {
        obj.material = this.materials.bathGorgonPediment;
      } else if (mName.includes('bathhippocampmosaic')) {
        obj.material = this.materials.bathHippocampMosaic;
      } else if (mName.includes('bathcarvedfrieze')) {
        obj.material = this.materials.bathCarvedFrieze;
      } else if (mName.includes('bathsootbrick') || mName.includes('sootbrick')) {
        obj.material = this.materials.sootBrick;
      } else if (mName.includes('gildedgold')) {
        obj.material = this.materials.gildedGold;
      } else if (mName.includes('bathcedarwood') || mName.includes('cedar')) {
        obj.material = this.materials.cedarWood;
      } else if (mName.includes('travertine') || mName.includes('carvedmarble')) {
        obj.material = this.materials.travertineFine;
      } else if (mName.includes('polishedmarble')) {
        obj.material = this.materials.polishedMarble;
      } else if (mName.includes('antiquebronze')) {
        obj.material = this.materials.antiqueBronze;
      } else if (mName.includes('forgediron')) {
        obj.material = this.materials.forgedIron;
      } else if (mName.includes('ember')) {
        obj.material = this.materials.emberGlow;
      } else if (mName.includes('steel') || mName.includes('gold')) {
        mat.envMapIntensity = 1.55;
      }
    });
  }

  public cloneModel(name: ArchModelName | PropModelName): THREE.Group {
    const gltf = this.gltfCache.get(name);
    if (!gltf) {
      const fallback = new THREE.Group();
      const box = new THREE.Mesh(
        new THREE.BoxGeometry(0.5, 0.5, 0.5),
        new THREE.MeshStandardMaterial({ color: 0xcc8844 })
      );
      fallback.add(box);
      return fallback;
    }
    return gltf.scene.clone(true) as THREE.Group;
  }

  public cloneCharacter(name: CharModelName): LoadedCharacterAsset {
    const gltf = this.gltfCache.get(name);
    if (!gltf) {
      const g = new THREE.Group();
      const body = new THREE.Mesh(
        new THREE.CapsuleGeometry(0.24, 1.15, 6, 12),
        new THREE.MeshStandardMaterial({ color: 0xdccbb0 })
      );
      body.position.y = 0.85;
      g.add(body);
      return { scene: g, animations: [] };
    }
    const scene = SkeletonUtils.clone(gltf.scene);
    scene.traverse((obj) => {
      if (obj instanceof THREE.Mesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
        obj.frustumCulled = false;
      }
    });
    return {
      scene,
      animations: gltf.animations.map((clip) => clip.clone()),
    };
  }

  public makeTiledMaterial(
    base: THREE.MeshStandardMaterial,
    repeatX: number,
    repeatY: number
  ): THREE.MeshStandardMaterial {
    const mat = base.clone();
    mat.onBeforeCompile = base.onBeforeCompile;
    mat.customProgramCacheKey = base.customProgramCacheKey;
    if (base.map) {
      mat.map = base.map.clone();
      mat.map.repeat.set(repeatX, repeatY);
      mat.map.needsUpdate = true;
    }
    if (base.normalMap) {
      mat.normalMap = base.normalMap.clone();
      mat.normalMap.repeat.set(repeatX, repeatY);
      mat.normalMap.needsUpdate = true;
    }
    if (base.roughnessMap) {
      mat.roughnessMap = base.roughnessMap.clone();
      mat.roughnessMap.repeat.set(repeatX, repeatY);
      mat.roughnessMap.needsUpdate = true;
    }
    return mat;
  }
}
