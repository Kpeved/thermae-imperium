import * as THREE from 'three';
import { GLTFLoader, GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';

export interface PbrMaterialSet {
  travertine: THREE.MeshStandardMaterial;
  travertineFine: THREE.MeshStandardMaterial;
  travertineMolding: THREE.MeshStandardMaterial;
  pompeiiFresco: THREE.MeshStandardMaterial;
  mosaicNeptune: THREE.MeshPhysicalMaterial;
  mosaicGeometric: THREE.MeshPhysicalMaterial;
  marbleFrieze: THREE.MeshStandardMaterial;
  sootBrick: THREE.MeshStandardMaterial;
  poolMarble: THREE.MeshPhysicalMaterial;
  wetMarble: THREE.MeshPhysicalMaterial;
  cofferedCeiling: THREE.MeshStandardMaterial;
  opusSectile: THREE.MeshPhysicalMaterial;
  cedarWood: THREE.MeshStandardMaterial;
  antiqueBronze: THREE.MeshStandardMaterial;
  forgedIron: THREE.MeshStandardMaterial;
  polishedMarble: THREE.MeshPhysicalMaterial;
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
    const totalSteps = 16 + allModels.length;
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

    const makeStdPbr = async (
      prefix: string,
      opts: {
        repeatX?: number;
        repeatY?: number;
        roughness?: number;
        metalness?: number;
        normalScale?: number;
        color?: number;
        clamp?: boolean;
        envMapIntensity?: number;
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
        envMapIntensity: opts.envMapIntensity ?? 0.95,
      });
    };

    const makePhysPbr = async (
      prefix: string,
      opts: {
        repeatX?: number;
        repeatY?: number;
        roughness?: number;
        normalScale?: number;
        color?: number;
        clamp?: boolean;
        clearcoat?: number;
        clearcoatRoughness?: number;
        envMapIntensity?: number;
      } = {}
    ): Promise<THREE.MeshPhysicalMaterial> => {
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
      bump(`Polishing ${prefix.replace('_', ' ')} marble…`);
      return new THREE.MeshPhysicalMaterial({
        color: opts.color ?? 0xffffff,
        map,
        normalMap,
        normalScale: new THREE.Vector2(opts.normalScale ?? 1.0, opts.normalScale ?? 1.0),
        roughnessMap,
        roughness: opts.roughness ?? 0.78,
        metalness: 0.02,
        clearcoat: opts.clearcoat ?? 0.35,
        clearcoatRoughness: opts.clearcoatRoughness ?? 0.25,
        envMapIntensity: opts.envMapIntensity ?? 1.15,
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
      makeStdPbr('travertine', { repeatX: 2, repeatY: 2, normalScale: 1.2, envMapIntensity: 0.85 }),
      makeStdPbr('pompeii_fresco', { clamp: true, normalScale: 0.75, envMapIntensity: 0.7 }),
      makePhysPbr('mosaic_neptune', { clamp: true, normalScale: 1.25, clearcoat: 0.38, clearcoatRoughness: 0.28 }),
      makePhysPbr('mosaic_geometric', { repeatX: 3, repeatY: 3, normalScale: 1.2, clearcoat: 0.34, clearcoatRoughness: 0.3 }),
      makeStdPbr('marble_frieze', { repeatX: 3, repeatY: 1, normalScale: 1.5, envMapIntensity: 0.9 }),
      makeStdPbr('soot_brick', { repeatX: 2, repeatY: 2, normalScale: 1.45, envMapIntensity: 0.55 }),
      makePhysPbr('pool_marble', { repeatX: 2, repeatY: 2, normalScale: 0.9, roughness: 0.45, clearcoat: 0.78, clearcoatRoughness: 0.14, envMapIntensity: 1.35 }),
      makeStdPbr('coffered_ceiling', { repeatX: 3, repeatY: 2, normalScale: 1.4, envMapIntensity: 0.72 }),
      makePhysPbr('opus_sectile', { repeatX: 4, repeatY: 4, normalScale: 0.95, roughness: 0.58, clearcoat: 0.48, clearcoatRoughness: 0.22, envMapIntensity: 1.25 }),
      makeStdPbr('cedar_wood', { repeatX: 1, repeatY: 1, normalScale: 1.1, envMapIntensity: 0.85 }),
      makeStdPbr('roman_bronze', { repeatX: 1, repeatY: 1, metalness: 0.88, roughness: 0.52, normalScale: 0.95, envMapIntensity: 1.55 }),
    ]);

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
    bump('Loaded optical water & steam shaders…');
    bump('Loaded contact shadows & edge AO…');
    bump('Calibrating Imperial HDR metals…');

    const travertineFine = travertine.clone();
    if (travertine.map) {
      travertineFine.map = travertine.map.clone();
      travertineFine.map.repeat.set(1, 1);
      travertineFine.map.needsUpdate = true;
    }

    const travertineMolding = travertineFine.clone();
    travertineMolding.color = new THREE.Color(0xdccbb0);
    travertineMolding.roughness = 0.55;

    const forgedIron = new THREE.MeshStandardMaterial({
      color: 0x3b3632,
      roughness: 0.52,
      metalness: 0.84,
      normalMap: antiqueBronze.normalMap,
      normalScale: new THREE.Vector2(0.8, 0.8),
      envMapIntensity: 1.4,
    });

    const polishedMarble = new THREE.MeshPhysicalMaterial({
      color: 0xf6efe2,
      map: travertine.map,
      normalMap: travertine.normalMap,
      normalScale: new THREE.Vector2(0.35, 0.35),
      roughness: 0.28,
      metalness: 0.02,
      clearcoat: 0.42,
      clearcoatRoughness: 0.2,
      envMapIntensity: 1.25,
    });

    // Darkened wet-sheen marble along waterlines & pool coping edges!
    const wetMarble = new THREE.MeshPhysicalMaterial({
      color: 0xc2baa9,
      map: travertine.map,
      normalMap: travertine.normalMap,
      normalScale: new THREE.Vector2(0.42, 0.42),
      roughness: 0.16,
      metalness: 0.04,
      clearcoat: 0.9,
      clearcoatRoughness: 0.08,
      envMapIntensity: 1.5,
    });

    const emberGlow = new THREE.MeshStandardMaterial({
      color: 0x2c1108,
      emissive: new THREE.Color(0xff520a),
      emissiveIntensity: 4.2,
      roughness: 0.92,
    });

    this.materials = {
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
    };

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

  private enhanceGltfMaterials(root: THREE.Object3D, isCharacter: boolean, castShadow = false): void {
    root.traverse((obj) => {
      if (!(obj instanceof THREE.Mesh)) return;
      obj.castShadow = isCharacter || castShadow;
      obj.receiveShadow = true;

      const mat = obj.material;
      if (!(mat instanceof THREE.MeshStandardMaterial)) return;
      const mName = (mat.name || '').toLowerCase();

      if (isCharacter) {
        // Elevate character materials with modern PBR skin clearcoat (warm bathhouse sheen) & cloth wool sheen!
        mat.envMapIntensity = 1.05;
        if (mName.includes('skin') || mName.includes('face')) {
          const phys = new THREE.MeshPhysicalMaterial({
            color: mat.color,
            map: mat.map,
            normalMap: mat.normalMap,
            normalScale: mat.normalScale,
            roughnessMap: mat.roughnessMap,
            roughness: Math.min(0.62, mat.roughness),
            metalness: 0.0,
            clearcoat: 0.14,
            clearcoatRoughness: 0.42,
            sheen: 0.18,
            sheenColor: new THREE.Color(0xdc8868),
            sheenRoughness: 0.75,
            envMapIntensity: 0.9,
          });
          obj.material = phys;
        } else if (mName.includes('cloth') || mName.includes('toga') || mName.includes('tunic') || mName.includes('wrap') || mName.includes('apron') || mName.includes('mantle') || mName.includes('stripe')) {
          const phys = new THREE.MeshPhysicalMaterial({
            color: mat.color,
            map: mat.map,
            normalMap: mat.normalMap,
            normalScale: mat.normalScale,
            roughnessMap: mat.roughnessMap,
            roughness: Math.max(0.72, mat.roughness),
            metalness: 0.0,
            sheen: 0.62,
            sheenColor: new THREE.Color(0xf6efe2),
            sheenRoughness: 0.85,
            envMapIntensity: 0.78,
          });
          obj.material = phys;
        } else if (mName.includes('lorica') || mName.includes('bronze') || mName.includes('gold') || mName.includes('steel') || mName.includes('helmet') || mName.includes('greave')) {
          mat.envMapIntensity = 1.6;
        }
        return;
      }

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
      } else if (mName.includes('steel') || mName.includes('gold')) {
        mat.envMapIntensity = 1.6;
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

  public makeTiledMaterial<T extends THREE.MeshStandardMaterial>(
    base: T,
    repeatX: number,
    repeatY: number
  ): T {
    const mat = base.clone() as T;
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
