import * as THREE from 'three';
import { GLTFLoader, GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';

export interface PbrMaterialSet {
  travertine: THREE.MeshStandardMaterial;
  travertineFine: THREE.MeshStandardMaterial;
  pompeiiFresco: THREE.MeshStandardMaterial;
  mosaicNeptune: THREE.MeshStandardMaterial;
  mosaicGeometric: THREE.MeshStandardMaterial;
  marbleFrieze: THREE.MeshStandardMaterial;
  sootBrick: THREE.MeshStandardMaterial;
  poolMarble: THREE.MeshStandardMaterial;
  cofferedCeiling: THREE.MeshStandardMaterial;
  opusSectile: THREE.MeshStandardMaterial;
  cedarWood: THREE.MeshStandardMaterial;
  antiqueBronze: THREE.MeshStandardMaterial;
  forgedIron: THREE.MeshStandardMaterial;
  polishedMarble: THREE.MeshStandardMaterial;
  emberGlow: THREE.MeshStandardMaterial;
}

export interface LoadedCharacterAsset {
  scene: THREE.Object3D;
  animations: THREE.AnimationClip[];
}

const ARCH_MODELS = [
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
  public causticsTex!: THREE.Texture;
  public steamPuffTex!: THREE.Texture;
  public bloodDecalTex!: THREE.Texture;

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
    const totalSteps = 14 + allModels.length;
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

    const makePbr = async (
      prefix: string,
      opts: {
        repeatX?: number;
        repeatY?: number;
        roughness?: number;
        metalness?: number;
        normalScale?: number;
        color?: number;
        clamp?: boolean;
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
      bump(`Preparing ${prefix.replace('_', ' ')} stonework…`);
      return new THREE.MeshStandardMaterial({
        color: opts.color ?? 0xffffff,
        map,
        normalMap,
        normalScale: new THREE.Vector2(opts.normalScale ?? 1.0, opts.normalScale ?? 1.0),
        roughnessMap,
        roughness: opts.roughness ?? 1.0,
        metalness: opts.metalness ?? 0.0,
      });
    };

    const [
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
    ] = await Promise.all([
      makePbr('travertine', { repeatX: 2, repeatY: 2, normalScale: 1.15 }),
      makePbr('pompeii_fresco', { clamp: true, normalScale: 0.7 }),
      makePbr('mosaic_neptune', { clamp: true, normalScale: 1.25 }),
      makePbr('mosaic_geometric', { repeatX: 3, repeatY: 3, normalScale: 1.2 }),
      makePbr('marble_frieze', { repeatX: 3, repeatY: 1, normalScale: 1.45 }),
      makePbr('soot_brick', { repeatX: 2, repeatY: 2, normalScale: 1.4 }),
      makePbr('pool_marble', { repeatX: 2, repeatY: 2, normalScale: 0.9, roughness: 0.65 }),
      makePbr('coffered_ceiling', { repeatX: 3, repeatY: 2, normalScale: 1.35 }),
      makePbr('opus_sectile', { repeatX: 4, repeatY: 4, normalScale: 0.95, roughness: 0.75 }),
      makePbr('cedar_wood', { repeatX: 1, repeatY: 1, normalScale: 1.05 }),
      makePbr('roman_bronze', { repeatX: 1, repeatY: 1, metalness: 0.84, roughness: 0.65, normalScale: 0.9 }),
    ]);

    const [causticsTex, steamPuffTex, bloodDecalTex] = await Promise.all([
      loadTex('caustics_tile.png', false, 1, 1),
      loadTex('steam_puff.png', true, 1, 1),
      loadTex('blood_decal.png', true, 1, 1),
    ]);
    steamPuffTex.wrapS = THREE.ClampToEdgeWrapping;
    steamPuffTex.wrapT = THREE.ClampToEdgeWrapping;
    bloodDecalTex.wrapS = THREE.ClampToEdgeWrapping;
    bloodDecalTex.wrapT = THREE.ClampToEdgeWrapping;
    this.causticsTex = causticsTex;
    this.steamPuffTex = steamPuffTex;
    this.bloodDecalTex = bloodDecalTex;
    bump('Loaded optical water & steam shaders…');
    bump('Loaded crime scene decals…');
    bump('Calibrating Imperial PBR metals…');

    const travertineFine = travertine.clone();
    if (travertine.map) {
      travertineFine.map = travertine.map.clone();
      travertineFine.map.repeat.set(1, 1);
      travertineFine.map.needsUpdate = true;
    }

    const forgedIron = new THREE.MeshStandardMaterial({
      color: 0x35312e,
      roughness: 0.62,
      metalness: 0.78,
      normalMap: antiqueBronze.normalMap,
      normalScale: new THREE.Vector2(0.8, 0.8),
    });

    const polishedMarble = new THREE.MeshStandardMaterial({
      color: 0xf6f0e4,
      map: travertine.map,
      normalMap: travertine.normalMap,
      normalScale: new THREE.Vector2(0.35, 0.35),
      roughness: 0.24,
      metalness: 0.03,
    });

    const emberGlow = new THREE.MeshStandardMaterial({
      color: 0x2c1108,
      emissive: new THREE.Color(0xff4c0a),
      emissiveIntensity: 3.4,
      roughness: 0.92,
    });

    this.materials = {
      travertine,
      travertineFine,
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
      forgedIron,
      polishedMarble,
      emberGlow,
    };

    // Load all Blender .glb models concurrently in tidy batches
    const batchSize = 6;
    for (let i = 0; i < allModels.length; i += batchSize) {
      const slice = allModels.slice(i, i + batchSize);
      await Promise.all(
        slice.map(async (name) => {
          try {
            const gltf = await this.gltfLoader.loadAsync(`./assets/models/${name}.glb`);
            const shouldCast = name === 'column_corinthian' || name === 'arch_colonnade';
            this.enhanceGltfMaterials(gltf.scene, name.startsWith('char_'), shouldCast);
            this.gltfCache.set(name, gltf);
          } catch (err) {
            console.warn(`[AssetBank] Failed to load ${name}.glb`, err);
          }
          bump(`Loading 3D model: ${name.replace(/_/g, ' ')}…`);
        })
      );
    }
  }

  /** Upgrade Blender exported materials with our high-res PBR texture maps while keeping bespoke character colors */
  private enhanceGltfMaterials(root: THREE.Object3D, isCharacter: boolean, castShadow = false): void {
    root.traverse((obj) => {
      if (!(obj instanceof THREE.Mesh)) return;
      obj.castShadow = isCharacter || castShadow;
      obj.receiveShadow = true;
      if (isCharacter) return;

      const mat = obj.material;
      if (!(mat instanceof THREE.MeshStandardMaterial)) return;
      const mName = (mat.name || '').toLowerCase();

      if (mName.includes('travertine') || mName.includes('carvedmarble')) {
        obj.material = this.materials.travertineFine;
      } else if (mName.includes('polishedmarble')) {
        obj.material = this.materials.polishedMarble;
      } else if (mName.includes('sootbrick')) {
        obj.material = this.materials.sootBrick;
      } else if (mName.includes('cedar')) {
        obj.material = this.materials.cedarWood;
      } else if (mName.includes('antiquebronze')) {
        obj.material = this.materials.antiqueBronze;
      } else if (mName.includes('forgediron')) {
        obj.material = this.materials.forgedIron;
      } else if (mName.includes('ember')) {
        obj.material = this.materials.emberGlow;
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
    const clone = gltf.scene.clone(true) as THREE.Group;
    return clone;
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
    // Use SkeletonUtils.clone so skinned meshes bind cleanly to independent cloned skeletons!
    const scene = SkeletonUtils.clone(gltf.scene);
    scene.traverse((obj) => {
      if (obj instanceof THREE.Mesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
        obj.frustumCulled = false; // Prevent skinned animation culling glitches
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
