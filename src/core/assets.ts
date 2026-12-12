import * as THREE from 'three';
import { GLTFLoader, GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
import {
  applyRomanArchitecturalLighting,
  createSharedLightingUniforms,
  RomanLightingUniforms,
} from '../world/lightingShader';

export interface PbrMaterialSet {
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

    // Load utility textures first so causticsTex is ready for lightingUniforms!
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
    bump('Loaded optical water caustics & steam shaders…');
    bump('Loaded grounded contact shadows & edge AO…');

    const makeArchPbr = async (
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
        wetFloor?: boolean;
        receiveCaustics?: boolean;
        isSubterranean?: boolean;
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
      const mat = new THREE.MeshStandardMaterial({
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
      makeArchPbr('travertine', { repeatX: 2, repeatY: 2, normalScale: 1.25, envMapIntensity: 0.65 }),
      makeArchPbr('pompeii_fresco', { clamp: true, normalScale: 0.85, envMapIntensity: 0.55 }),
      makeArchPbr('mosaic_neptune', { clamp: true, normalScale: 1.2, roughness: 0.52, envMapIntensity: 0.95, wetFloor: true }),
      makeArchPbr('mosaic_geometric', { repeatX: 3, repeatY: 3, normalScale: 1.15, roughness: 0.58, envMapIntensity: 0.9, wetFloor: true }),
      makeArchPbr('marble_frieze', { repeatX: 3, repeatY: 1, normalScale: 1.55, envMapIntensity: 0.7 }),
      makeArchPbr('soot_brick', { repeatX: 2, repeatY: 2, normalScale: 1.5, envMapIntensity: 0.4, receiveCaustics: false, isSubterranean: true }),
      makeArchPbr('pool_marble', { repeatX: 2, repeatY: 2, normalScale: 0.95, roughness: 0.34, envMapIntensity: 1.15, wetFloor: true }),
      makeArchPbr('coffered_ceiling', { repeatX: 3, repeatY: 2, normalScale: 1.45, envMapIntensity: 0.55 }),
      makeArchPbr('opus_sectile', { repeatX: 4, repeatY: 4, normalScale: 0.95, roughness: 0.46, envMapIntensity: 1.05, wetFloor: true }),
      makeArchPbr('cedar_wood', { repeatX: 1, repeatY: 1, normalScale: 1.1, envMapIntensity: 0.65, receiveCaustics: false }),
      makeArchPbr('roman_bronze', { repeatX: 1, repeatY: 1, metalness: 0.88, roughness: 0.42, normalScale: 0.95, envMapIntensity: 1.45 }),
    ]);

    bump('Calibrating Imperial HDR metals & wet marble…');

    const travertineFine = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xffffff,
        map: travertine.map?.clone(),
        normalMap: travertine.normalMap?.clone(),
        normalScale: new THREE.Vector2(1.15, 1.15),
        roughnessMap: travertine.roughnessMap?.clone(),
        roughness: 0.88,
        envMapIntensity: 0.7,
      }),
      this.lightingUniforms
    );
    for (const t of [travertineFine.map, travertineFine.normalMap, travertineFine.roughnessMap]) {
      if (t) {
        t.repeat.set(1, 1);
        t.needsUpdate = true;
      }
    }

    const travertineMolding = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xdccbb0,
        map: travertineFine.map,
        normalMap: travertineFine.normalMap,
        normalScale: new THREE.Vector2(1.0, 1.0),
        roughness: 0.58,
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
        color: 0xf4ede0,
        map: travertineFine.map,
        normalMap: travertineFine.normalMap,
        normalScale: new THREE.Vector2(0.4, 0.4),
        roughness: 0.24,
        metalness: 0.04,
        envMapIntensity: 1.1,
      }),
      this.lightingUniforms
    );

    // Darkened glistening wet marble along waterlines & pool coping rims (fast MeshStandardMaterial!)
    const wetMarble = applyRomanArchitecturalLighting(
      new THREE.MeshStandardMaterial({
        color: 0xbcb3a0,
        map: travertineFine.map,
        normalMap: travertineFine.normalMap,
        normalScale: new THREE.Vector2(0.45, 0.45),
        roughness: 0.11,
        metalness: 0.08,
        envMapIntensity: 1.45,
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
            // Cast shadows cleanly on columns, arches, statues, benches, and characters!
            const shouldCast =
              name === 'column_corinthian' ||
              name === 'arch_colonnade' ||
              name === 'statue_classical' ||
              name === 'brazier_iron' ||
              name === 'hypocaust_pilae';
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
        // Fast MeshStandardMaterial with localized firelight, pool caustics & warm skin wrap!
        const isSkin = mName.includes('skin') || mName.includes('face');
        if (mName.includes('lorica') || mName.includes('bronze') || mName.includes('gold') || mName.includes('steel') || mName.includes('helmet') || mName.includes('greave')) {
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
    // Preserve custom GLSL architectural GI shader injection on cloned tiled materials!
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
