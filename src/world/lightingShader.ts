import * as THREE from 'three';

/**
 * Shared global uniforms driving modern linear-HDR architectural lighting effects across all Roman
 * stonework, bronze, marble, and characters at a fraction of the GPU cost of dozens of PointLights:
 *  - Physically-correct linear HDR injection (before tone mapping, sRGB encoding & fog!)
 *  - Live animated pool caustics bouncing upward onto fluted columns, walls, statues & barrel vaults
 *  - Physically-based crevice AO applied to indirect lighting only (preserving crisp direct sunlight!)
 *  - 17 localized flickering firelight pools with BOTH diffuse wrap AND glossy wet-marble/bronze speculars
 *  - Room-specific Global Illumination bounce color bleed (warm terracotta vs cool turquoise plunge)
 *  - Wet-zone glossy specular puddles around all 5 Roman bath pools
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
}

/**
 * Enhances any fast MeshStandardMaterial with modern linear-HDR architectural GI, bouncing pool caustics,
 * localized flickering firelight pools (diffuse + specular), crevice AO, and wet-zone specular floor sheen.
 */
export function applyRomanArchitecturalLighting(
  mat: THREE.MeshStandardMaterial,
  shared: RomanLightingUniforms,
  opts: RomanLightingOpts = {}
): THREE.MeshStandardMaterial {
  const wetFlag = opts.wetFloor ? 1 : 0;
  const causticsFlag = opts.receiveCaustics !== false ? 1 : 0;
  const subFlag = opts.isSubterranean ? 1 : 0;
  const charFlag = opts.isCharacter ? 1 : 0;
  const skinFlag = opts.isSkin ? 1 : 0;

  mat.customProgramCacheKey = () =>
    `roman_hdr_gi_${wetFlag}_${causticsFlag}_${subFlag}_${charFlag}_${skinFlag}`;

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
        varying vec3 vRomanWorldPos;
        varying vec3 vRomanWorldNormal;
        `
      )
      .replace(
        '#include <worldpos_vertex>',
        /* glsl */ `
        #include <worldpos_vertex>
        vec4 rWp = modelMatrix * vec4(transformed, 1.0);
        vRomanWorldPos = rWp.xyz;
        vRomanWorldNormal = normalize(mat3(modelMatrix) * objectNormal);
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

        float romanBoxDist(vec2 p, vec2 bMin, vec2 bMax) {
          vec2 c = (bMin + bMax) * 0.5;
          vec2 e = (bMax - bMin) * 0.5;
          vec2 q = abs(p - c) - e;
          return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
        }

        float romanNearestPoolDist(vec2 xz) {
          float d = romanBoxDist(xz, vec2(-2.8, 0.6), vec2(2.8, 6.2));
          d = min(d, romanBoxDist(xz, vec2(-18.6, -2.7), vec2(-12.4, 2.7)));
          d = min(d, romanBoxDist(xz, vec2(12.6, -2.0), vec2(17.6, 2.0)));
          d = min(d, romanBoxDist(xz, vec2(-6.0, -14.2), vec2(-1.5, -9.4)));
          d = min(d, romanBoxDist(xz, vec2(1.5, -14.2), vec2(6.0, -9.4)));
          return d;
        }

        // Fast localized windowed inverse-square firelight with BOTH diffuse bounce AND glossy specular glints!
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
          float atten = (win * win) / (0.38 + d2 * 0.24) * flick;
          float ndl = dot(wn, lDir);
          float wrapNdl = max(0.0, (ndl + 0.22) / 1.22);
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
      // Wet-zone marble gloss puddles around all 5 Roman bath pools
      .replace(
        '#include <roughnessmap_fragment>',
        /* glsl */ `
        #include <roughnessmap_fragment>
        ${
          opts.wetFloor
            ? /* glsl */ `
          if (vRomanWorldPos.y > -1.35 && vRomanWorldPos.y < 0.24) {
            float pd = romanNearestPoolDist(vRomanWorldPos.xz);
            float wetZone = 1.0 - smoothstep(-0.25, 2.35, pd);
            float puddleNoise = sin(vRomanWorldPos.x * 1.8 + cos(vRomanWorldPos.z * 2.2)) * 0.5 + 0.5;
            float wetness = clamp(wetZone * (0.68 + 0.44 * puddleNoise), 0.0, 1.0);
            roughnessFactor = mix(roughnessFactor, 0.09, wetness * 0.86);
            diffuseColor.rgb *= mix(1.0, 0.72, wetness * 0.58);
          }
        `
            : ''
        }
        `
      )
      // Physically-based analytical crevice AO on INDIRECT light only (preserves razor-sharp sunlit beams!)
      .replace(
        '#include <aomap_fragment>',
        /* glsl */ `
        #include <aomap_fragment>
        ${
          !opts.isCharacter
            ? /* glsl */ `
          {
            vec3 rWpAo = vRomanWorldPos;
            vec3 rWnAo = normalize(vRomanWorldNormal);
            float rAo = 1.0;
            if (rWpAo.y > -1.45) {
              float floorEdge = smoothstep(0.0, 0.65, abs(rWpAo.y));
              float ceilEdge = smoothstep(5.48, 4.45, rWpAo.y);
              float wxA = min(abs(rWpAo.x + 8.9), abs(rWpAo.x - 8.9));
              float wzA = min(abs(rWpAo.z + 4.9), abs(rWpAo.z - 10.9));
              float cornerAtrium = smoothstep(0.0, 1.05, min(wxA, wzA));
              float cornerOuter = smoothstep(0.0, 1.05, min(min(abs(rWpAo.x + 21.0), abs(rWpAo.x - 21.0)), abs(rWpAo.z + 17.5)));
              float wallProx = mix(0.58, 1.0, min(cornerAtrium, cornerOuter));
              rAo = mix(0.62, 1.0, floorEdge) * mix(0.66, 1.0, ceilEdge) * wallProx;
              rAo *= mix(0.64, 1.0, smoothstep(-0.85, 0.35, rWnAo.y));
            } else {
              float subFloorAo = smoothstep(-3.82, -3.25, rWpAo.y);
              float subCeilAo = smoothstep(-1.22, -1.85, rWpAo.y);
              rAo = mix(0.42, 1.0, subFloorAo) * mix(0.48, 1.0, subCeilAo);
            }
            reflectedLight.indirectDiffuse *= rAo;
            reflectedLight.indirectSpecular *= mix(1.0, rAo, 0.65);
          }
        `
            : ''
        }
        `
      )
      // Inject Linear-HDR Bouncing GI, Live Pool Caustics, and Localized Flickering Firelight BEFORE tone mapping & fog!
      .replace(
        '#include <opaque_fragment>',
        /* glsl */ `
        {
          vec3 wp = vRomanWorldPos;
          vec3 wn = normalize(vRomanWorldNormal);
          vec3 rViewDir = normalize(cameraPosition - wp);
          vec3 fireDiff = vec3(0.0);
          vec3 fireSpec = vec3(0.0);

          if (wp.y > -1.45) {
            // 1. Room-Specific Radiosity / Skylight Bounce GI (upward & horizontal surfaces catch warm floor/water bounce!)
            float upBounceMask = clamp(0.65 - wn.y * 0.45, 0.15, 1.0);
            float atriumPool = 1.0 - smoothstep(2.6, 8.2, length((wp.xz - vec2(-0.6, 3.2)) * vec2(0.95, 0.9)));
            float frigPool = 1.0 - smoothstep(2.4, 7.6, length(wp.xz - vec2(-15.2, 0.0)));
            float tepPool = 1.0 - smoothstep(2.4, 7.6, length(wp.xz - vec2(15.2, 0.0)));
            float caldPool = 1.0 - smoothstep(2.6, 8.2, length(wp.xz - vec2(0.0, -11.5)));

            vec3 giBounce = vec3(0.0);
            giBounce += vec3(0.95, 0.78, 0.54) * atriumPool * 0.24;
            giBounce += vec3(0.32, 0.72, 0.88) * frigPool * 0.26;
            giBounce += vec3(0.98, 0.64, 0.36) * tepPool * 0.22;
            giBounce += vec3(0.92, 0.62, 0.40) * caldPool * 0.20;
            outgoingLight += diffuseColor.rgb * giBounce * upBounceMask * max(0.25, uSunStrength);

            // 2. LIVE ANIMATED WATER CAUSTICS BOUNCING UP ONTO MARBLE COLUMNS, WALLS, STATUES & VAULTS!
            ${
              opts.receiveCaustics !== false
                ? /* glsl */ `
            if (wp.y > -1.25 && wp.y < 5.8) {
              float pDist = romanNearestPoolDist(wp.xz);
              float nearPool = 1.0 - smoothstep(-0.6, 5.1, pDist);
              float heightFade = smoothstep(-1.15, 0.20, wp.y) * smoothstep(5.5, 0.85, wp.y);
              float upReceive = clamp(0.50 - wn.y * 0.62 + (abs(wn.x) + abs(wn.z)) * 0.30, 0.0, 1.0);
              // Underwater basin floor & walls catch crisp refracted caustics
              float underwaterBoost = wp.y < -0.05 ? 1.45 : 1.0;
              float mask = nearPool * (wp.y < -0.05 ? 1.0 : heightFade * upReceive);
              if (mask > 0.015) {
                vec2 cUv1 = (wp.xz + wp.y * 0.42) * 0.30 + vec2(uTime * 0.036, uTime * 0.022);
                vec2 cUv2 = (wp.xz - wp.y * 0.36) * 0.39 - vec2(uTime * 0.028, -uTime * 0.024);
                float ca1 = texture2D(uCausticsMap, cUv1).r;
                float ca2 = texture2D(uCausticsMap, cUv2).r;
                float caust = pow(clamp((ca1 + ca2) * 0.68, 0.0, 1.0), 2.15);
                vec3 caustTint = wp.x < -8.5 ? vec3(0.38, 0.94, 1.05) : vec3(0.58, 0.96, 0.90);
                outgoingLight += diffuseColor.rgb * caustTint * caust * mask * underwaterBoost * 0.50 * max(0.38, uSunStrength);
              }
            }
            `
                : ''
            }

            // 3. LOCALIZED FLICKERING WARM BRAZIER & HANGING OIL-LAMP FIRELIGHT POOLS (Linear HDR!)
            float f1 = 0.88 + 0.12 * sin(uTime * 11.3 + 0.4) * cos(uTime * 7.1);
            float f2 = 0.88 + 0.12 * sin(uTime * 9.7 + 2.1) * cos(uTime * 6.3);
            float f3 = 0.88 + 0.12 * sin(uTime * 12.8 + 4.3);
            float fireScale = 1.0 + uDuskFactor * 0.95;
            vec3 fireCol = vec3(2.35, 0.92, 0.24) * fireScale;
            vec3 lampCol = vec3(1.85, 1.12, 0.46) * fireScale;

            // 6 standing iron braziers (rich amber pools carving warm islands out of cool shadows)
            addRomanFireLight(wp, wn, rViewDir, vec3(-6.8, 1.35, -3.2), fireCol, 8.6, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(7.4, 1.35, 8.8), fireCol, 8.6, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(18.8, 1.35, 3.6), fireCol, 9.2, f3, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-5.6, 1.35, -6.2), fireCol, 8.8, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(5.6, 1.35, -6.2), fireCol, 8.8, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(0.0, 1.35, -16.2), fireCol, 9.5, f3, roughnessFactor, fireDiff, fireSpec);

            // 5 hanging Roman bronze oil lamps
            addRomanFireLight(wp, wn, rViewDir, vec3(-6.5, 4.3, 3.5), lampCol, 9.2, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(6.5, 4.3, 3.5), lampCol, 9.2, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-15.0, 4.3, 0.0), lampCol, 8.5, f3, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(15.0, 4.3, 0.0), lampCol, 9.5, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(0.0, 4.3, -11.5), lampCol, 9.4, f1, roughnessFactor, fireDiff, fireSpec);

            ${
              opts.isSkin
                ? /* glsl */ `
              // Subtle warm subsurface skin wrap on Roman faces/bodies so shaded skin feels alive, never grey!
              float rim = pow(1.0 - max(dot(wn, rViewDir), 0.0), 2.6);
              outgoingLight += diffuseColor.rgb * vec3(0.32, 0.14, 0.08) * (0.14 + rim * 0.28);
            `
                : ''
            }
          } else {
            // SUBTERRANEAN PRAEFURNIUM & HYPOCAUST TUNNELS: Blazing furnace firelight + flickering oil sconces!
            float ff = 0.85 + 0.15 * sin(uTime * 15.2) * cos(uTime * 9.4);
            vec3 furnaceFire = vec3(3.4, 0.92, 0.18) * (0.45 + uFurnaceHeat * 1.45);
            vec3 torchCol = vec3(2.1, 1.05, 0.36);

            addRomanFireLight(wp, wn, rViewDir, vec3(0.0, -2.6, -13.6), furnaceFire, 12.0, ff, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(4.2, -1.9, -11.4), torchCol, 8.0, 0.92 + 0.08 * sin(uTime * 8.1), roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-4.2, -1.9, -13.2), torchCol, 7.8, 0.92 + 0.08 * cos(uTime * 7.3), roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-8.35, -1.6, -8.5), torchCol, 7.4, 1.0, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(8.65, -1.6, -12.2), torchCol, 7.4, 1.0, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(12.5, -1.9, -9.8), torchCol, 8.4, 1.0, roughnessFactor, fireDiff, fireSpec);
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
