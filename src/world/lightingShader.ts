import * as THREE from 'three';

/**
 * Shared global uniforms driving modern linear-HDR architectural, terrain & foliage lighting
 * across Aquae Sulis (the Roman Baths at Bath) and the surrounding Somerset valley:
 *  - Physically-correct linear HDR injection (before tone mapping, sRGB encoding & fog!)
 *  - Toksvig / Geometric Normal Derivative Specular Anti-Aliasing (eliminates distant fireflies on fluted columns & terracotta tiles!)
 *  - Multi-scale world-space limestone weathering & terrain/canopy tonal variation (zero tiled repetition!)
 *  - Sculpted architectural crevice & contact AO applied to indirect lighting only (preserving razor-sharp direct sunlight!)
 *  - Live animated emerald/aquamarine pool caustics bouncing upward onto Bath-stone piers, arches & vaults
 *  - Localized flickering firelight pools for braziers, hanging lamps, Sacrificial Altar & Hypocaust Furnace
 *  - Optional organic Somerset breeze wind vertex sway & backlit foliage subsurface scattering translucency
 */
export interface RomanLightingUniforms {
  uTime: { value: number };
  uCausticsMap: { value: THREE.Texture | null };
  uFurnaceHeat: { value: number };
  uSunStrength: { value: number };
  uDuskFactor: { value: number };
}

export function createSharedLightingUniforms(causticsTex: THREE.Texture): RomanLightingUniforms {
  return {
    uTime: { value: 0 },
    uCausticsMap: { value: causticsTex },
    uFurnaceHeat: { value: 0.45 },
    uSunStrength: { value: 1.0 },
    uDuskFactor: { value: 0.0 },
  };
}

export interface RomanLightingOpts {
  wetFloor?: boolean;
  receiveCaustics?: boolean;
  isSubterranean?: boolean;
  isCharacter?: boolean;
  isSkin?: boolean;
  /** Enables multi-scale Somerset meadow/Cotswold terrain variation & skips indoor architectural AO */
  isTerrain?: boolean;
  /** Marks 3D tree canopies & reeds (enables canopy AO, tonal variation, wind sway & backlit translucency by default) */
  isFoliage?: boolean;
  /** Enables gentle Somerset breeze vertex sway (defaults to true when isFoliage is true) */
  windSway?: boolean;
  /** Enables warm backlit subsurface scattering leaf translucency (defaults to true when isFoliage is true) */
  foliageTranslucency?: boolean;
}

export function applyRomanArchitecturalLighting(
  mat: THREE.MeshStandardMaterial,
  shared: RomanLightingUniforms,
  opts: RomanLightingOpts = {}
): THREE.MeshStandardMaterial {
  const wetFlag = opts.wetFloor ? 1 : 0;
  const receiveCaustics =
    opts.receiveCaustics !== undefined ? opts.receiveCaustics : !opts.isTerrain && !opts.isFoliage;
  const causticsFlag = receiveCaustics ? 1 : 0;
  const subFlag = opts.isSubterranean ? 1 : 0;
  const charFlag = opts.isCharacter ? 1 : 0;
  const skinFlag = opts.isSkin ? 1 : 0;
  const terrainFlag = opts.isTerrain ? 1 : 0;
  const foliageFlag = opts.isFoliage ? 1 : 0;
  const enableWind = Boolean(opts.windSway ?? opts.isFoliage);
  const enableFoliageSSS = Boolean(opts.foliageTranslucency ?? opts.isFoliage);
  const windFlag = enableWind ? 1 : 0;
  const sssFlag = enableFoliageSSS ? 1 : 0;

  mat.customProgramCacheKey = () =>
    `aquae_sulis_hdr_gi_v3_${wetFlag}_${causticsFlag}_${subFlag}_${charFlag}_${skinFlag}_${terrainFlag}_${foliageFlag}_${windFlag}_${sssFlag}`;

  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = shared.uTime;
    shader.uniforms.uCausticsMap = shared.uCausticsMap;
    shader.uniforms.uFurnaceHeat = shared.uFurnaceHeat;
    shader.uniforms.uSunStrength = shared.uSunStrength;
    shader.uniforms.uDuskFactor = shared.uDuskFactor;

    shader.vertexShader = shader.vertexShader
      .replace(
        '#include <common>',
        /* glsl */ `
        #include <common>
        ${enableWind ? 'uniform float uTime;' : ''}
        varying vec3 vRomanWorldPos;
        varying vec3 vRomanWorldNormal;
        `
      )
      .replace(
        '#include <begin_vertex>',
        /* glsl */ `
        #include <begin_vertex>
        ${
          enableWind
            ? /* glsl */ `
          {
            // Gentle Somerset breeze sway for 3D oaks, cypresses, willows & riverside reeds!
            // Supports regular meshes, InstancedMesh, and BatchedMesh while anchoring roots at y = 0.
            vec4 rWindOrig = vec4(0.0, 0.0, 0.0, 1.0);
            #ifdef USE_BATCHING
              rWindOrig = batchingMatrix * rWindOrig;
            #endif
            #ifdef USE_INSTANCING
              rWindOrig = instanceMatrix * rWindOrig;
            #endif
            vec3 rAnchor = (modelMatrix * rWindOrig).xyz;
            vec3 rWindRef = rAnchor + position;

            // Grounded stems/reeds stay pinned at position.y == 0; centered canopy clusters sway gently outward
            float rSwayMask = position.y >= 0.0
              ? smoothstep(0.04, 1.45, position.y)
              : smoothstep(-0.04, -1.25, position.y) * 0.62;

            float rPhase = rAnchor.x * 0.17 + rAnchor.z * 0.13 + position.x * 0.45 + position.z * 0.38;
            float rGust = 0.68 + 0.32 * sin(uTime * 0.46 + rWindRef.x * 0.052 - rWindRef.z * 0.041);
            float rPrimary = sin(uTime * 1.38 + rPhase) * 0.072 * rGust;
            float rCross   = cos(uTime * 1.08 + rPhase * 1.27 + 1.15) * 0.042 * rGust;
            float rFlutter = sin(uTime * 3.6 + position.x * 3.1 + position.y * 2.5 + rAnchor.z) * 0.017;

            transformed.x += (rPrimary + rFlutter) * rSwayMask;
            transformed.z += (rCross + rFlutter * 0.72) * rSwayMask;
            transformed.y += sin(uTime * 2.05 + rPhase) * 0.011 * rSwayMask;
          }
        `
            : ''
        }
        `
      )
      .replace(
        '#include <worldpos_vertex>',
        /* glsl */ `
        #include <worldpos_vertex>
        {
          vec4 rWp = vec4(transformed, 1.0);
          vec3 rWn = objectNormal;
          #ifdef USE_BATCHING
            rWp = batchingMatrix * rWp;
            rWn = mat3(batchingMatrix) * rWn;
          #endif
          #ifdef USE_INSTANCING
            rWp = instanceMatrix * rWp;
            rWn = mat3(instanceMatrix) * rWn;
          #endif
          rWp = modelMatrix * rWp;
          vRomanWorldPos = rWp.xyz;
          vRomanWorldNormal = normalize(mat3(modelMatrix) * rWn);
        }
        `
      );

    shader.fragmentShader = shader.fragmentShader
      .replace(
        '#include <common>',
        /* glsl */ `
        #include <common>
        uniform float uTime;
        uniform sampler2D uCausticsMap;
        uniform float uFurnaceHeat;
        uniform float uSunStrength;
        uniform float uDuskFactor;
        varying vec3 vRomanWorldPos;
        varying vec3 vRomanWorldNormal;

        float romanHash2(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }

        float romanNoise2(vec2 p) {
          vec2 i = floor(p);
          vec2 f = fract(p);
          vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(
            mix(romanHash2(i + vec2(0.0, 0.0)), romanHash2(i + vec2(1.0, 0.0)), u.x),
            mix(romanHash2(i + vec2(0.0, 1.0)), romanHash2(i + vec2(1.0, 1.0)), u.x),
            u.y
          );
        }

        float romanBoxDist(vec2 p, vec2 bMin, vec2 bMax) {
          vec2 c = (bMin + bMax) * 0.5;
          vec2 e = (bMax - bMin) * 0.5;
          vec2 q = abs(p - c) - e;
          return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
        }

        // Exact signed distance to all Aquae Sulis v3 1:1 thermal water basins + Sacred Spring reservoir!
        float romanNearestPoolDist(vec2 xz) {
          // 1. The Great Bath (23.6m x 10.8m Mendip lead pool)
          float d = romanBoxDist(xz, vec2(-11.8, -5.4), vec2(11.8, 5.4));
          // 2. The Circular Bath (Frigidarium cold plunge, R = 4.25m centered at -22.45, 0.0)
          d = min(d, length(xz - vec2(-22.45, 0.0)) - 4.25);
          // 3. The Lucas Bath (Women's East Wing warm rectangular pool)
          d = min(d, romanBoxDist(xz, vec2(19.6, -5.5), vec2(25.1, 5.5)));
          // 4. Men's Oblong Hot Immersion Bath (West Suite)
          d = min(d, romanBoxDist(xz, vec2(-36.5, -5.0), vec2(-29.6, -1.2)));
          // 5. Men's Far-West Rectangular Bath (West Suite)
          d = min(d, romanBoxDist(xz, vec2(-50.8, -3.1), vec2(-46.1, 5.6)));
          // 6. Women's Lucas North & South Domed Plunges (R = 2.95m centered at 22.35, +/-10.5)
          d = min(d, length(xz - vec2(22.35, -10.5)) - 2.95);
          d = min(d, length(xz - vec2(22.35,  10.5)) - 2.95);
          // 7. Women's East Caldarium Twin NE Hot Plunges (R = 1.95m centered at 30.2 & 38.4, -9.8)
          d = min(d, length(xz - vec2(30.2, -9.8)) - 1.95);
          d = min(d, length(xz - vec2(38.4, -9.8)) - 1.95);
          // 8. The Sacred Spring (King's Spring irregular octagonal geothermal reservoir)
          d = min(d, romanBoxDist(xz, vec2(-31.0, -23.2), vec2(-14.2, -11.4)));
          return d;
        }

        void addRomanFireLight(
          vec3 wp, vec3 wn, vec3 viewDir,
          vec3 lp, vec3 color, float radius, float flick, float rough,
          inout vec3 diffOut, inout vec3 specOut
        ) {
          vec3 L = lp - wp;
          float d2 = dot(L, L);
          float r2 = radius * radius;
          if (d2 >= r2) return;
          float dist = sqrt(d2 + 0.0001);
          vec3 lDir = L / dist;
          float win = 1.0 - d2 / r2;
          float atten = (win * win) / (0.38 + d2 * 0.22) * flick;
          float ndl = dot(wn, lDir);
          float wrapNdl = max(0.0, (ndl + 0.24) / 1.24);
          diffOut += color * wrapNdl * atten;
          if (ndl > 0.0) {
            vec3 H = normalize(lDir + viewDir);
            float gloss = 1.0 - clamp(rough, 0.06, 0.96);
            float specPow = mix(10.0, 96.0, gloss * gloss);
            float spec = pow(max(dot(wn, H), 0.0), specPow) * mix(0.05, 0.95, gloss * gloss);
            specOut += color * spec * atten * 0.85;
          }
        }
        `
      )
      // World-space macro stone/terrain/canopy variation, wet puddles & Geometric Specular AA!
      .replace(
        '#include <roughnessmap_fragment>',
        /* glsl */ `
        #include <roughnessmap_fragment>
        ${
          !opts.isCharacter && !opts.isTerrain && !opts.isFoliage
            ? /* glsl */ `
          // Micro-detail world-space Bath limestone weathering variation (6-12m scale, zero tiling!)
          {
            float rDielectric = 1.0 - clamp(metalness, 0.0, 1.0);
            if (rDielectric > 0.05) {
              vec2 rStoneCoord = vRomanWorldPos.xz + vec2(vRomanWorldPos.y * 0.62, -vRomanWorldPos.y * 0.48);
              float rBlotchMacro = romanNoise2(rStoneCoord * 0.105);       // ~9.5m warm-cool quarry block drift
              float rBlotchMed   = romanNoise2(rStoneCoord * 0.23 + 17.3); // ~4.3m subtle lichen/weathering blotch
              float rBlotch = rBlotchMacro * 0.66 + rBlotchMed * 0.34;
              vec3 rCoolStone = vec3(0.945, 0.960, 0.988);
              vec3 rWarmStone = vec3(1.045, 1.014, 0.962);
              vec3 rStoneTint = mix(rCoolStone, rWarmStone, smoothstep(0.18, 0.82, rBlotch));
              float rValDrift = 0.945 + 0.11 * rBlotch;
              diffuseColor.rgb *= mix(vec3(1.0), rStoneTint * rValDrift, rDielectric * 0.85);
              roughnessFactor = clamp(roughnessFactor + (0.5 - rBlotchMed) * 0.075 * rDielectric, 0.08, 0.98);
            }
          }
        `
            : ''
        }
        ${
          opts.isTerrain
            ? /* glsl */ `
          // Multi-scale Somerset valley & Cotswold hills organic meadow/limestone variation (zero tiling!)
          {
            vec2 rTerrP = vRomanWorldPos.xz;
            float rMacro = romanNoise2(rTerrP * 0.065);
            float rMed   = romanNoise2(rTerrP * 0.18 + 31.7);
            float rFine  = romanNoise2(rTerrP * 0.55 - 11.4);
            float rMix   = rMacro * 0.55 + rMed * 0.32 + rFine * 0.13;
            vec3 rMeadowLush = vec3(0.86, 0.98, 0.85);
            vec3 rMeadowGold = vec3(1.09, 1.03, 0.86);
            vec3 rTerrTint   = mix(rMeadowLush, rMeadowGold, smoothstep(0.22, 0.78, rMix));
            // Subtle warm Cotswold limestone outcrop tint on steeper valley slopes
            float rSlope = smoothstep(0.16, 0.48, 1.0 - abs(normalize(vRomanWorldNormal).y));
            rTerrTint = mix(rTerrTint, vec3(1.05, 0.99, 0.90), rSlope * 0.45);
            // Richer damp river-valley soil & lush bank moss near River Avon elevation
            float rLowDamp = 1.0 - smoothstep(-2.4, 0.4, vRomanWorldPos.y);
            diffuseColor.rgb *= rTerrTint * (0.91 + 0.18 * rMix) * mix(1.0, 0.84, rLowDamp * 0.55);
            roughnessFactor = clamp(roughnessFactor + (0.5 - rMed) * 0.09 - rLowDamp * 0.10, 0.28, 0.98);
          }
        `
            : ''
        }
        ${
          opts.isFoliage
            ? /* glsl */ `
          // Natural per-crown & canopy height tonal variation for 3D oaks, cypresses, willows & reeds
          {
            vec2 rFolP = vRomanWorldPos.xz * 0.14 + vec2(vRomanWorldPos.y * 0.19);
            float rCanopyVar = romanNoise2(rFolP) * 0.65 + romanNoise2(rFolP * 2.6 + 9.2) * 0.35;
            vec3 rDeepLeaf = vec3(0.84, 0.94, 0.84);
            vec3 rSunLeaf  = vec3(1.12, 1.06, 0.82);
            float rCrownUp = smoothstep(-0.35, 0.75, normalize(vRomanWorldNormal).y);
            diffuseColor.rgb *= mix(rDeepLeaf, rSunLeaf, clamp(rCanopyVar * 0.72 + rCrownUp * 0.35, 0.0, 1.0));
          }
        `
            : ''
        }
        ${
          opts.wetFloor
            ? /* glsl */ `
          if (vRomanWorldPos.y > -1.75 && vRomanWorldPos.y < 0.90) {
            float pd = romanNearestPoolDist(vRomanWorldPos.xz);
            float wetZone = 1.0 - smoothstep(-0.25, 2.65, pd);
            float puddleNoise = romanNoise2(vRomanWorldPos.xz * 0.95) * 0.65
                              + (sin(vRomanWorldPos.x * 1.7 + cos(vRomanWorldPos.z * 2.1)) * 0.5 + 0.5) * 0.35;
            float wetness = clamp(wetZone * (0.64 + 0.48 * puddleNoise), 0.0, 1.0);
            roughnessFactor = mix(roughnessFactor, 0.085, wetness * 0.88);
            diffuseColor.rgb *= mix(1.0, 0.70, wetness * 0.60);
          }
        `
            : ''
        }
        // Geometric Specular Anti-Aliasing (Toksvig / Vlachos screen-space normal variance clamping)
        // Eliminates shiny pixel fireflies on finely fluted Corinthian columns, dentil cornices & terracotta tiles!
        {
          vec3 rGeoN = normalize(vRomanWorldNormal);
          vec3 rDndu = dFdx(rGeoN);
          vec3 rDndv = dFdy(rGeoN);
          float rGeoVariance = max(dot(rDndu, rDndu), dot(rDndv, rDndv));
          float rKernelRough2 = min(2.0 * rGeoVariance * 0.25, 0.18);
          float rBaseRough2 = roughnessFactor * roughnessFactor;
          roughnessFactor = sqrt(clamp(rBaseRough2 + rKernelRough2, 0.0025, 1.0));
        }
        `
      )
      // Enhanced physically-based architectural crevice & contact AO on indirect light only!
      // Stage 1 Cutaway Mode: open-top architectural preview — keep interiors bright & crisp without closed-ceiling crush!
      .replace(
        '#include <aomap_fragment>',
        /* glsl */ `
        #include <aomap_fragment>
        ${
          !opts.isCharacter && !opts.isTerrain && !opts.isFoliage
            ? /* glsl */ `
          {
            vec3 rWpAo = vRomanWorldPos;
            vec3 rWnAo = normalize(vRomanWorldNormal);
            float rCamDistAo = length(cameraPosition - rWpAo);
            float rAo = 1.0;

            bool rInSanctuary = (rWpAo.x > -57.0 && rWpAo.x < 46.0 && rWpAo.z > -57.0 && rWpAo.z < 30.0);
            float downShade = mix(0.82, 1.0, smoothstep(-0.85, 0.40, rWnAo.y));
            if (rInSanctuary) {
              if (rWpAo.y < -1.60) {
                // Gentle open-top North Great Drain culvert trench grounding without crushing to black
                float drainDepth = smoothstep(-2.15, -0.75, rWpAo.y);
                rAo = mix(0.74, 1.0, drainDepth) * downShade;
              } else {
                // Crisp open-top Stage 1 cutaway ambient grounding
                rAo = mix(0.88, 1.0, downShade);
              }
            } else {
              rAo = mix(0.86, 1.0, downShade);
            }

            // Sculpted relief crevice AO (enhances flutes, coffers, steps, mosaics & mortar joints!)
            float rReliefTilt = clamp(1.0 - max(dot(normal, nonPerturbedNormal), 0.0), 0.0, 1.0);
            float rReliefFade = smoothstep(54.0, 4.0, rCamDistAo);
            float rReliefAo = 1.0 - rReliefTilt * 0.34 * rReliefFade;

            // Fine geometric curvature crevice darkening (fluted columns & carved moldings)
            vec3 rAoDx = dFdx(rWnAo);
            vec3 rAoDy = dFdy(rWnAo);
            float rCurv = clamp((dot(rAoDx, rAoDx) + dot(rAoDy, rAoDy)) * 0.26, 0.0, 0.14) * rReliefFade;
            float rTotalAo = clamp(rAo * rReliefAo * (1.0 - rCurv), 0.58, 1.0);

            reflectedLight.indirectDiffuse *= rTotalAo;
            reflectedLight.indirectSpecular *= mix(1.0, rTotalAo, 0.65);
          }
        `
            : ''
        }
        ${
          opts.isFoliage
            ? /* glsl */ `
          // Volumetric canopy self-occlusion for 3D oaks, cypresses, willows & reeds
          {
            vec3 rFolN = normalize(vRomanWorldNormal);
            float rCanopyAo = mix(0.56, 1.0, smoothstep(-0.75, 0.58, rFolN.y));
            reflectedLight.indirectDiffuse *= rCanopyAo;
            reflectedLight.indirectSpecular *= mix(1.0, rCanopyAo, 0.65);
          }
        `
            : ''
        }
        ${
          opts.isTerrain
            ? /* glsl */ `
          // Subtle valley hollow & slope indirect grounding on Somerset terrain
          {
            vec3 rTerrN = normalize(vRomanWorldNormal);
            float rTerrAo = mix(0.84, 1.0, smoothstep(-0.15, 0.85, rTerrN.y));
            reflectedLight.indirectDiffuse *= rTerrAo;
          }
        `
            : ''
        }
        `
      )
      // Inject Linear-HDR Bath Honey-Stone GI, Emerald/Aqua Pool Caustics, Firelight & Foliage SSS!
      .replace(
        '#include <opaque_fragment>',
        /* glsl */ `
        {
          vec3 wp = vRomanWorldPos;
          vec3 wn = normalize(vRomanWorldNormal);
          vec3 rViewDir = normalize(cameraPosition - wp);
          vec3 fireDiff = vec3(0.0);
          vec3 fireSpec = vec3(0.0);

          bool rNearBathhouse = (wp.x > -57.0 && wp.x < 46.0 && wp.z > -57.0 && wp.z < 30.0);

          if (rNearBathhouse) {
            // 1. Refined Room-Specific Bath Honey-Limestone & Geothermal Emerald Radiosity GI!
            float upBounceMask = clamp(0.64 - wn.y * 0.46, 0.14, 1.0);
            float greatBathGlow  = 1.0 - smoothstep(5.2, 16.5, length((wp.xz - vec2(  0.0,   0.0)) * vec2(0.56, 0.98)));
            float springGlow     = 1.0 - smoothstep(3.5, 11.0, length( wp.xz - vec2(-22.8, -17.4)));
            float circularGlow   = 1.0 - smoothstep(3.2,  8.6, length( wp.xz - vec2(-22.45,  0.0)));
            float lucasGlow      = 1.0 - smoothstep(3.2,  9.6, length((wp.xz - vec2( 22.35,  0.0)) * vec2(1.05, 0.68)));
            float womensEastGlow = 1.0 - smoothstep(3.2, 10.2, length((wp.xz - vec2( 34.3,   1.0)) * vec2(0.95, 0.68)));
            float mensCaldGlow   = 1.0 - smoothstep(3.4, 11.2, length( wp.xz - vec2(-36.5,   5.5)));

            vec3 giBounce = vec3(0.0);
            giBounce += vec3(0.42, 0.76, 0.56) * greatBathGlow * 0.22;  // Emerald-jade bounce on Great Bath piers!
            giBounce += vec3(0.28, 0.72, 0.62) * springGlow * 0.24;     // Steaming 46C Sacred Spring turquoise bounce
            giBounce += vec3(0.34, 0.82, 0.86) * circularGlow * 0.23;   // Cool pale aquamarine Circular Bath bounce!
            giBounce += vec3(0.68, 0.80, 0.56) * lucasGlow * 0.19;      // Warm sunlit mineral-jade Lucas Bath bounce
            giBounce += vec3(0.94, 0.70, 0.42) * womensEastGlow * 0.19; // Warm Bath stone & Hippocamp suite bounce
            giBounce += vec3(0.90, 0.56, 0.34) * mensCaldGlow * 0.20;   // Warm red opus signinum Men's Caldarium glow
            float rReliefGiMask = mix(0.78, 1.0, max(dot(normal, nonPerturbedNormal), 0.0));
            outgoingLight += diffuseColor.rgb * giBounce * upBounceMask * rReliefGiMask * max(0.32, uSunStrength);

            // 2. REFINED LIVE ANIMATED WATER CAUSTICS BOUNCING UP ONTO BATH PIERS, STEPS & CUTAWAY WALLS!
            ${
              receiveCaustics
                ? /* glsl */ `
            bool rIsExteriorCausticZone =
              (wp.z < -24.4) ||
              (wp.x > -12.3 && wp.z < -13.4) ||
              (wp.z > 13.6 && wp.x > -14.0);
            if (wp.y > -1.75 && wp.y < 6.5 && !rIsExteriorCausticZone) {
              float pDist = romanNearestPoolDist(wp.xz);
              float nearPool = 1.0 - smoothstep(-0.5, 5.4, pDist);
              float heightFade = smoothstep(-1.55, 0.18, wp.y) * smoothstep(6.2, 0.9, wp.y);
              float upReceive = clamp(0.46 - wn.y * 0.64 + (abs(wn.x) + abs(wn.z)) * 0.28, 0.0, 1.0);
              float underwaterBoost = wp.y < -0.08 ? 1.42 : 1.0;
              float mask = nearPool * (wp.y < -0.08 ? 1.0 : heightFade * upReceive);
              if (mask > 0.015) {
                vec2 cUv1 = (wp.xz + wp.y * 0.38) * 0.27 + vec2(uTime * 0.032, uTime * 0.019);
                vec2 cUv2 = (wp.xz - wp.y * 0.32) * 0.36 - vec2(uTime * 0.025, -uTime * 0.021);
                float ca1 = texture2D(uCausticsMap, cUv1).r;
                float ca2 = texture2D(uCausticsMap, cUv2).r;
                float caust = pow(clamp((ca1 + ca2) * 0.66, 0.0, 1.0), 2.20);
                // Circular Bath = aquamarine; Lucas Bath = warm jade-teal; Heated Suites = mineral-teal; Great Bath & Spring = emerald-jade!
                vec3 caustTint = (wp.x < -16.8 && wp.x > -28.1 && wp.z > -6.3 && wp.z < 6.3)
                  ? vec3(0.40, 0.94, 1.00)
                  : (wp.x > 16.8 && wp.x < 27.9)
                    ? vec3(0.50, 0.90, 0.72)
                    : (wp.x < -28.1 || wp.x > 27.9)
                      ? vec3(0.76, 0.78, 0.56)
                      : vec3(0.42, 0.92, 0.68);
                outgoingLight += diffuseColor.rgb * caustTint * caust * mask * underwaterBoost * rReliefGiMask * 0.44 * max(0.35, uSunStrength);
              }
            }
            `
                : ''
            }

            // 3. LOCALIZED FLICKERING ROMAN BRAZIERS, TEMPLE ALTAR & EXTERIOR SUNKEN FURNACES (S1 NE & S2 SW)!
            float f1 = 0.88 + 0.12 * sin(uTime * 11.3 + 0.4) * cos(uTime * 7.1);
            float f2 = 0.88 + 0.12 * sin(uTime * 9.7 + 2.1) * cos(uTime * 6.3);
            float f3 = 0.88 + 0.12 * sin(uTime * 12.8 + 4.3);
            float fireScale = 1.0 + uDuskFactor * 1.05;
            vec3 fireCol = vec3(2.45, 0.95, 0.26) * fireScale;

            // Great Bath Hall 4 corner braziers + Gaius North Alcove brazier
            addRomanFireLight(wp, wn, rViewDir, vec3(-13.4, 1.35, -6.8), fireCol, 9.5, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3( 13.4, 1.35, -6.8), fireCol, 9.5, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-13.4, 1.35,  6.8), fireCol, 9.5, f3, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3( 13.4, 1.35,  6.8), fireCol, 9.5, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(  2.4, 1.55, -10.9), fireCol, 8.5, f2, roughnessFactor, fireDiff, fireSpec);

            // Sacred Spring Viewing Passage, Temple Sacrificial Altar (-22.0, 3.2, -38.0) & Temple Pronaos golden glow
            addRomanFireLight(wp, wn, rViewDir, vec3(-22.1, 1.35,  -9.5), fireCol, 8.5, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-22.0, 3.20, -38.0), fireCol, 11.5, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-34.2, 4.60, -38.0), vec3(2.6, 1.6, 0.5), 8.0, f1, roughnessFactor, fireDiff, fireSpec);

            // Men's West Suite braziers (Room L, Circular Laconicum M, West Caldarium O/P at Y_HYP_FLOOR = +0.65)
            addRomanFireLight(wp, wn, rViewDir, vec3(-30.5, 2.00,  3.2), fireCol, 9.0, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-35.2, 2.00, 13.7), fireCol, 8.2, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-41.5, 2.00, 10.8), fireCol, 9.0, f3, roughnessFactor, fireDiff, fireSpec);

            // Women's East Suite braziers (Room F Caldarium & Room E Tepidarium at Y_HYP_FLOOR = +0.65)
            addRomanFireLight(wp, wn, rViewDir, vec3( 38.6, 2.00, -4.2), fireCol, 9.0, f3, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3( 30.2, 2.00,  2.8), fireCol, 9.0, f1, roughnessFactor, fireDiff, fireSpec);

            // Exterior Sunken Staff Furnaces (SW Furnace S2 at -47.0, -0.5, 11.2 & NE Furnace S1 at 34.3, -0.6, -10.0)
            float ffWest = 0.85 + 0.15 * sin(uTime * 15.2) * cos(uTime * 9.4);
            float ffEast = 0.85 + 0.15 * sin(uTime * 13.7 + 1.9) * cos(uTime * 8.6 + 0.8);
            vec3 furnaceFire = vec3(3.6, 0.96, 0.18) * (0.48 + uFurnaceHeat * 1.45);
            addRomanFireLight(wp, wn, rViewDir, vec3(-47.0, -0.5,  11.2), furnaceFire, 11.5, ffWest, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3( 34.3, -0.6, -10.0), furnaceFire, 11.5, ffEast, roughnessFactor, fireDiff, fireSpec);
          }

          ${
            enableFoliageSSS
              ? /* glsl */ `
            // Lush backlit subsurface scattering translucency for Somerset oaks, cypresses, willows & reeds!
            {
              vec3 rSunDir = normalize(vec3(0.42, 0.80, 0.36));
              vec3 rTransLight = normalize(rSunDir + wn * 0.36);
              float rBackScatter = pow(clamp(dot(rViewDir, -rTransLight), 0.0, 1.0), 3.0);
              float rWrapLeaf = clamp((dot(wn, rSunDir) + 0.45) / 1.45, 0.0, 1.0);
              float rCrownLift = smoothstep(-0.35, 0.75, wn.y);
              vec3 rLeafGlowCol = mix(vec3(0.82, 0.96, 0.25), vec3(1.18, 0.60, 0.16), uDuskFactor);
              outgoingLight += diffuseColor.rgb * rLeafGlowCol * (rBackScatter * 0.62 + rWrapLeaf * 0.15 * rCrownLift) * max(0.16, uSunStrength);
            }
          `
              : ''
          }

          ${
            opts.isSkin
              ? /* glsl */ `
            float rim = pow(1.0 - max(dot(wn, rViewDir), 0.0), 2.6);
            outgoingLight += diffuseColor.rgb * vec3(0.32, 0.14, 0.08) * (0.14 + rim * 0.28);
          `
              : ''
          }

          vec3 specTint = mix(vec3(1.0), diffuseColor.rgb, metalnessFactor);
          outgoingLight += diffuseColor.rgb * fireDiff * 0.56 + specTint * fireSpec * 0.48;
        }
        #include <opaque_fragment>
        `
      );
  };
  mat.needsUpdate = true;
  return mat;
}
