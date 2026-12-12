import * as THREE from 'three';

/**
 * Museum-grade Roman thermal bath water shader for Aquae Sulis:
 * - Multi-octave directional wave displacement & finite-difference ripple normals
 * - Beer-Lambert mineral depth absorption & subsurface emerald/aquamarine scatter glow
 * - Schlick Fresnel reflection blending Somerset sky azure, sunlit clouds & warm Bath-stone colonnades
 * - Smoother dual-layer Voronoi caustics with subtle optical dispersion
 * - Crisp animated shoreline meniscus & micro-bubble foam against Bath-stone coping
 * - Seamless transition from crystal thermal clarity to murky grime & swirling arterial crimson
 */
export type AquaeWaterStyle =
  | 'great_bath_emerald'
  | 'sacred_spring_teal'
  | 'circular_aqua'
  | 'lucas_warm'
  | 'caldarium_steam';

export function createRomanWaterMaterial(
  causticsTex: THREE.Texture,
  style: AquaeWaterStyle = 'great_bath_emerald',
  isCircle = false
): THREE.ShaderMaterial {
  const palette: Record<AquaeWaterStyle, [number, number, number, number, number, number, number]> = {
    // True linear-HDR [shallowR, shallowG, shallowB, deepR, deepG, deepB, opacityBoost]
    great_bath_emerald: [0.042, 0.175, 0.118, 0.008, 0.052, 0.040, 0.14], // Iconic Bath mineral emerald-jade!
    sacred_spring_teal: [0.030, 0.145, 0.120, 0.006, 0.038, 0.036, 0.18], // Deep steaming King's Spring jade-teal!
    circular_aqua:      [0.075, 0.270, 0.265, 0.018, 0.105, 0.118, -0.04], // Crystal pale aquamarine plunge!
    lucas_warm:         [0.048, 0.190, 0.148, 0.010, 0.062, 0.052, 0.06], // Warm mineral turquoise-jade
    caldarium_steam:    [0.055, 0.175, 0.135, 0.012, 0.055, 0.046, 0.10], // Steaming geothermal teal
  };
  const [sr, sg, sb, dr, dg, db, opBoost] = palette[style];

  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    fog: true,
    uniforms: {
      ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),
      uTime: { value: 0 },
      uClarity: { value: 0.95 },
      uBlood: { value: 0.0 },
      uTempNorm: { value: 0.3 },
      uSunDir: { value: new THREE.Vector3(0.42, 0.80, 0.36).normalize() },
      uSunColor: { value: new THREE.Color(0xfff1d0) },
      uSkyColor: { value: new THREE.Color(0x5fa4e6) },
      uCaustics: { value: causticsTex },
      uShallowCol: { value: new THREE.Color(sr, sg, sb) },
      uDeepCol: { value: new THREE.Color(dr, dg, db) },
      uOpacityBoost: { value: opBoost },
      uIsCircle: { value: isCircle ? 1.0 : 0.0 },
    },
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      uniform float uTime;
      uniform float uTempNorm;
      uniform float uIsCircle;
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      void main() {
        vUv = uv;
        vec3 pos = position;

        // Softly damp vertical displacement near basin walls so water meets stone steps cleanly
        float rectEdge = min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y));
        float circEdge = max(0.0, 0.5 - length(uv - vec2(0.5)));
        float rimDamp = smoothstep(0.0, 0.08, mix(rectEdge, circEdge, uIsCircle));
        float thermSpeed = 0.88 + uTempNorm * 0.32;

        float w1 = sin(pos.x * 2.25 + uTime * 1.65 * thermSpeed) * cos(pos.y * 1.95 + uTime * 1.32 * thermSpeed) * 0.015;
        float w2 = sin(pos.x * 4.9 - uTime * 2.35 * thermSpeed + pos.y * 3.8) * 0.0065;
        float w3 = cos(pos.x * 7.8 + pos.y * 7.1 + uTime * 3.15 * thermSpeed) * 0.0028;
        float w4 = sin((pos.x - pos.y) * 3.3 - uTime * 1.9) * 0.0042;
        pos.z += (w1 + w2 + w3 + w4) * (0.28 + 0.72 * rimDamp);

        float dx = cos(pos.x * 2.25 + uTime * 1.65 * thermSpeed) * 2.25 * cos(pos.y * 1.95 + uTime * 1.32 * thermSpeed) * 0.015
                 + cos(pos.x * 4.9 - uTime * 2.35 * thermSpeed + pos.y * 3.8) * 4.9 * 0.0065
                 - sin(pos.x * 7.8 + pos.y * 7.1 + uTime * 3.15 * thermSpeed) * 7.8 * 0.0028
                 + cos((pos.x - pos.y) * 3.3 - uTime * 1.9) * 3.3 * 0.0042;
        float dy = -sin(pos.x * 2.25 + uTime * 1.65 * thermSpeed) * sin(pos.y * 1.95 + uTime * 1.32 * thermSpeed) * 1.95 * 0.015
                 + cos(pos.x * 4.9 - uTime * 2.35 * thermSpeed + pos.y * 3.8) * 3.8 * 0.0065
                 - sin(pos.x * 7.8 + pos.y * 7.1 + uTime * 3.15 * thermSpeed) * 7.1 * 0.0028
                 - cos((pos.x - pos.y) * 3.3 - uTime * 1.9) * 3.3 * 0.0042;
        vec3 localN = normalize(vec3(-dx * 3.6, -dy * 3.6, 1.0));
        vNormal = normalize(mat3(modelMatrix) * localN);

        vec4 wp = modelMatrix * vec4(pos, 1.0);
        vWorldPos = wp.xyz;
        vec4 mvPosition = viewMatrix * wp;
        #include <fog_vertex>
        gl_Position = projectionMatrix * mvPosition;
      }
    `,
    fragmentShader: /* glsl */ `
      #include <fog_pars_fragment>
      uniform float uTime;
      uniform float uClarity;
      uniform float uBlood;
      uniform float uTempNorm;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform vec3 uSkyColor;
      uniform sampler2D uCaustics;
      uniform vec3 uShallowCol;
      uniform vec3 uDeepCol;
      uniform float uOpacityBoost;
      uniform float uIsCircle;

      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      // Dual-layer counter-drifting ripple heightfield for physically crisp water gradients
      float sampleBathHeight(vec2 xz, float t) {
        vec2 uvA = xz * 0.22 + vec2(t * 0.026, t * 0.017);
        vec2 uvB = xz * 0.35 - vec2(t * 0.021, -t * 0.015);
        float hA = texture2D(uCaustics, uvA).r;
        float hB = texture2D(uCaustics, uvB).r;
        // Subtle geothermal micro-capillary ripple octave
        float cap = sin(xz.x * 6.4 + t * 2.1 + cos(xz.y * 5.8 - t * 1.7)) * 0.08;
        return hA * 0.56 + hB * 0.44 + cap;
      }

      void main() {
        vec3 viewVec = cameraPosition - vWorldPos;
        float camDist = length(viewVec);
        vec3 viewDir = viewVec / max(camDist, 0.0001);
        vec3 sunDir = normalize(uSunDir);

        float thermRate = 0.85 + uTempNorm * 0.35;
        float t = uTime * thermRate;

        // Finite-difference micro-ripple normal perturbation (far crisper than scalar offset!)
        float eps = 0.055;
        float hC = sampleBathHeight(vWorldPos.xz, t);
        float hX = sampleBathHeight(vWorldPos.xz + vec2(eps, 0.0), t);
        float hZ = sampleBathHeight(vWorldPos.xz + vec2(0.0, eps), t);
        float distFade = smoothstep(75.0, 8.0, camDist);
        float rippleStr = (0.24 + uTempNorm * 0.06) * (0.45 + 0.55 * distFade);
        vec3 n = normalize(vNormal + vec3((hC - hX) * rippleStr / eps * 0.055, 0.0, (hC - hZ) * rippleStr / eps * 0.055));

        // Physically accurate water Schlick Fresnel (IOR 1.333 -> F0 = 0.02)
        float ndv = max(dot(viewDir, n), 0.0);
        float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 4.6);

        // Edge distance for Beer-Lambert depth absorption & stone meniscus foam (rect or circle!)
        float rectEdge = min(min(vUv.x, 1.0 - vUv.x), min(vUv.y, 1.0 - vUv.y));
        float circEdge = max(0.0, 0.5 - length(vUv - vec2(0.5)));
        float edgeDist = mix(rectEdge, circEdge, uIsCircle);
        float deepMask = smoothstep(0.0, 0.28, edgeDist);
        float midDepth = smoothstep(0.0, 0.14, edgeDist);

        // Dual-layer Voronoi caustics with subtle refractive chromatic dispersion
        vec2 refractOff = n.xz * 0.085;
        vec2 cUv1 = vWorldPos.xz * 0.24 + refractOff + vec2(t * 0.030, t * 0.019);
        vec2 cUv2 = vWorldPos.xz * 0.33 - refractOff * 0.75 - vec2(t * 0.024, -t * 0.017);
        float c1R = texture2D(uCaustics, cUv1 + vec2(0.0035, 0.0)).r;
        float c1G = texture2D(uCaustics, cUv1).r;
        float c1B = texture2D(uCaustics, cUv1 - vec2(0.0035, 0.002)).r;
        float c2 = texture2D(uCaustics, cUv2).r;
        vec3 causticRGB = vec3(
          pow(clamp((c1R + c2) * 0.62, 0.0, 1.0), 2.15),
          pow(clamp((c1G + c2) * 0.63, 0.0, 1.0), 2.05),
          pow(clamp((c1B + c2) * 0.62, 0.0, 1.0), 2.15)
        );
        // Caustics glow brightest over shallow submerged steps & softly shimmer across the deep lead basin
        float causticDepthAtten = mix(1.15, 0.62, deepMask);

        // Beer-Lambert shallow-to-deep Aquae Sulis geothermal mineral color ramp
        vec3 clearCol = mix(uShallowCol, uDeepCol, pow(deepMask, 0.78));

        // Subsurface emerald/aquamarine mineral scatter when sunlit from ahead or overhead!
        float sssForward = pow(clamp(dot(viewDir, normalize(-sunDir + n * 0.52)), 0.0, 1.0), 3.2);
        float sssUp = clamp(0.45 + 0.55 * n.y, 0.0, 1.0) * (1.0 - deepMask * 0.45);
        vec3 mineralScatterCol = mix(uShallowCol * vec3(1.10, 1.35, 1.22), uDeepCol * vec3(1.3, 1.8, 1.55), deepMask);
        clearCol += mineralScatterCol * (sssForward * 0.38 + sssUp * 0.12) * clamp(uClarity, 0.0, 1.0);

        // Dirty murky olive-silt grime transition
        vec3 murkyCol = vec3(0.06, 0.075, 0.025);
        vec3 baseCol = mix(murkyCol, clearCol, clamp(uClarity, 0.0, 1.0));

        // Organic swirling arterial crimson blood propagation
        vec3 bloodCol = vec3(0.18, 0.006, 0.010);
        float vortex = sin(vWorldPos.x * 1.9 + cos(vWorldPos.z * 2.3 - uTime * 0.55) + uTime * 0.72)
                     * 0.5 + 0.5 * cos(vWorldPos.z * 3.1 - vWorldPos.x * 1.6 + uTime * 0.48);
        float bloodSwirl = clamp(uBlood * (0.78 + 0.36 * vortex), 0.0, 1.0);
        baseCol = mix(baseCol, bloodCol, bloodSwirl);

        // Physically calibrated linear-HDR reflection: sky zenith + drifting clouds + warm Bath honey-stone colonnades!
        vec3 reflDir = reflect(-viewDir, n);
        vec3 warmLimestoneRefl = vec3(0.38, 0.28, 0.16);
        vec3 skyZenithRefl = uSkyColor * 0.62;
        vec3 skyHorizonRefl = mix(warmLimestoneRefl, uSunColor * 0.52, 0.42);
        float skyElev = smoothstep(0.06, 0.62, max(reflDir.y, 0.0));
        vec3 reflCol = mix(skyHorizonRefl, skyZenithRefl, skyElev);
        // Soft reflected cloud luminance shimmer overhead
        float cloudRefl = smoothstep(0.42, 0.78, sin(reflDir.x * 4.5 + uTime * 0.04) * cos(reflDir.z * 3.8 - uTime * 0.03) * 0.5 + 0.5);
        reflCol = mix(reflCol, uSunColor * 0.68, cloudRefl * skyElev * 0.22);
        // Subtle warm colonnade bounce near pool edges
        reflCol = mix(warmLimestoneRefl * 0.80, reflCol, smoothstep(0.0, 0.18, edgeDist) * 0.65 + 0.35);

        // Crisp HDR sun specular sparkle (values > 1.12 feed selective UnrealBloomPass!)
        vec3 halfV = normalize(sunDir + viewDir);
        float ndh = max(dot(n, halfV), 0.0);
        float specSharp = pow(ndh, 240.0) * 1.85;
        float specMed = pow(ndh, 42.0) * 0.16;
        float specMask = (0.45 + 0.55 * uClarity) * (1.0 - bloodSwirl * 0.55);

        float causticVis = clamp(uClarity * (1.0 - uBlood * 0.85), 0.03, 1.0);
        vec3 col = baseCol + causticRGB * uSunColor * 0.22 * causticVis * causticDepthAtten;
        col = mix(col, reflCol, clamp(fresnel * 0.62, 0.04, 0.72));
        col += uSunColor * (specSharp * specMask + specMed * 0.65);

        // Delicate sparkling shoreline meniscus foam hugging the Bath-stone coping & steps
        float lapWave = 0.018 + 0.006 * sin(vWorldPos.x * 4.6 + vWorldPos.z * 4.2 + t * 2.4)
                              + 0.003 * cos(vWorldPos.x * 9.2 - vWorldPos.z * 7.8 - t * 3.1);
        float rimBand = 1.0 - smoothstep(0.0, lapWave, edgeDist);
        float lacyFoam = smoothstep(0.32, 0.78, hC * 0.65 + c2 * 0.55) * rimBand;
        float meniscusLine = (1.0 - smoothstep(0.0, 0.006, edgeDist)) * 0.62;
        float totalFoam = clamp(lacyFoam * 0.58 + meniscusLine, 0.0, 1.0);
        vec3 foamTint = mix(vec3(0.50, 0.56, 0.54), uSunColor * 0.65, 0.38);
        col = mix(col, foamTint, totalFoam * (0.52 - bloodSwirl * 0.28));

        float alpha = mix(0.95, mix(0.56, 0.84, midDepth) + uOpacityBoost, uClarity);
        alpha = max(alpha, 0.70 + bloodSwirl * 0.25);
        alpha = max(alpha, fresnel * 0.82);
        alpha = max(alpha, totalFoam * 0.82);

        gl_FragColor = vec4(col, clamp(alpha, 0.48, 0.97));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }
    `,
  });
}

/**
 * Custom GLSL flowing Somerset River Avon shader winding past Aquae Sulis:
 * - Directional flowing current along the river's UV v axis via dual-phase Vlachos advection
 *   (zero UV-scale stretching and zero phase shear around sweeping Somerset valley bends!)
 * - Subtle vertex wave displacement feathered cleanly along both banks
 * - Realistic shallow-to-deep Somerset river color ramp (warm mossy river-pebble amber/teal
 *   near banks -> deep reflective slate-emerald center)
 * - Schlick Fresnel sky, drifting clouds & golden sun reflections + sparkling HDR glints
 * - Delicate animated shoreline foam & downstream eddy streaks hugging both riverbanks (vUv.x near 0 & 1)
 * - Smooth atmospheric distance fog blending into the Cotswold/Somerset valley horizon
 */
export function createRiverAvonMaterial(causticsTex: THREE.Texture): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    fog: true,
    uniforms: {
      ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),
      uTime: { value: 0 },
      uCaustics: { value: causticsTex },
      uSunDir: { value: new THREE.Vector3(0.42, 0.80, 0.36).normalize() },
      uSunColor: { value: new THREE.Color(0xfff0cc) },
      uSkyColor: { value: new THREE.Color(0x4b82c4) },
      uHorizonColor: { value: new THREE.Color(0xdcd8c8) },
      uFlowSpeed: { value: 1.0 },
      uEdge: { value: 1.0 },
    },
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      uniform float uTime;
      uniform float uFlowSpeed;
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      void main() {
        vUv = uv;
        vec4 wpBase = modelMatrix * vec4(position, 1.0);

        // Feather vertical wave swell to zero at both banks (uv.x near 0 & 1) to eliminate terrain gaps
        float bankMask = smoothstep(0.0, 0.16, min(uv.x, 1.0 - uv.x));
        float flowT = uTime * uFlowSpeed;
        float swell1 = sin(wpBase.x * 0.42 + wpBase.z * 0.34 - flowT * 1.45) * 0.028;
        float swell2 = cos(wpBase.x * 0.95 - wpBase.z * 0.78 - flowT * 2.15) * 0.014;
        float swell3 = sin((wpBase.x + wpBase.z) * 1.85 - flowT * 2.9) * 0.006;

        // Displace along local normal so both XZ ribbon meshes (+Y) and rotated PlaneGeometry (+Z) lift vertically!
        vec3 pos = position + normal * ((swell1 + swell2 + swell3) * bankMask);

        vec4 wp = modelMatrix * vec4(pos, 1.0);
        vWorldPos = wp.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);

        vec4 mvPosition = viewMatrix * wp;
        #include <fog_vertex>
        gl_Position = projectionMatrix * mvPosition;
      }
    `,
    fragmentShader: /* glsl */ `
      #include <fog_pars_fragment>
      uniform float uTime;
      uniform sampler2D uCaustics;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform vec3 uSkyColor;
      uniform vec3 uHorizonColor;
      uniform float uFlowSpeed;
      uniform float uEdge;

      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      float avonHash(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
      }

      float avonNoise(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(
          mix(avonHash(i + vec2(0.0, 0.0)), avonHash(i + vec2(1.0, 0.0)), u.x),
          mix(avonHash(i + vec2(0.0, 1.0)), avonHash(i + vec2(1.0, 1.0)), u.x),
          u.y
        );
      }

      // Dual-phase flow-advected river ripple height (two octaves: broad current swells + fine ripples)
      float sampleRiverRipple(vec2 xz, vec2 flowDir, float phase0, float phase1, float blendW, float flowDist) {
        vec2 p0 = xz - flowDir * (phase0 * flowDist);
        vec2 p1 = xz - flowDir * (phase1 * flowDist);

        // Octave 1: sweeping mid-scale Somerset river swells
        float a0 = texture2D(uCaustics, p0 * 0.115).r;
        float a1 = texture2D(uCaustics, p1 * 0.115 + vec2(0.37, 0.61)).r;
        float oct1 = mix(a0, a1, blendW);

        // Octave 2: crisp faster capillary surface ripples skewed slightly across the current
        vec2 crossDir = vec2(-flowDir.y, flowDir.x);
        vec2 q0 = (xz - (flowDir * 1.15 + crossDir * 0.22) * (phase0 * flowDist * 0.85)) * 0.29;
        vec2 q1 = (xz - (flowDir * 1.15 + crossDir * 0.22) * (phase1 * flowDist * 0.85)) * 0.29 + vec2(0.53, 0.29);
        float b0 = texture2D(uCaustics, q0).r;
        float b1 = texture2D(uCaustics, q1).r;
        float oct2 = mix(b0, b1, blendW);

        return oct1 * 0.62 + oct2 * 0.38;
      }

      void main() {
        vec3 viewVec = cameraPosition - vWorldPos;
        float camDist = length(viewVec);
        vec3 viewDir = viewVec / max(camDist, 0.0001);
        vec3 sunDir = normalize(uSunDir);

        // Bank distance: 0.0 right at left/right riverbanks (vUv.x near 0 & 1), 1.0 at river center
        float bankDist = clamp(min(vUv.x, 1.0 - vUv.x) * 2.0 * uEdge, 0.0, 1.0);
        float shallowToMid = smoothstep(0.0, 0.26, bankDist);
        float midToDeep = smoothstep(0.14, 0.72, bankDist);

        // Derive exact world-space downstream flow direction along increasing UV v axis (works for ANY river curve or UV scale!)
        vec2 dPdx = dFdx(vWorldPos.xz);
        vec2 dPdy = dFdy(vWorldPos.xz);
        vec2 dUdx = dFdx(vUv);
        vec2 dUdy = dFdy(vUv);
        float uvDet = dUdx.x * dUdy.y - dUdx.y * dUdy.x;
        float detSign = uvDet >= 0.0 ? 1.0 : -1.0;
        vec2 rawFlow = (dUdx.x * dPdy - dUdy.x * dPdx) * detSign;
        float rawLen = length(rawFlow);
        vec2 flowDir = rawLen > 1e-5 ? rawFlow / rawLen : vec2(0.0, 1.0);
        vec2 acrossDir = vec2(-flowDir.y, flowDir.x);

        // Parabolic channel flow velocity: brisk in river center, gentle curling eddies near mossy banks
        float channelVel = mix(0.42, 1.05, smoothstep(0.0, 0.55, bankDist)) * uFlowSpeed;
        float jitter = avonNoise(vWorldPos.xz * 0.08) * 0.45;
        float cycleTime = uTime * 0.22 * channelVel + jitter;
        float phase0 = fract(cycleTime);
        float phase1 = fract(cycleTime + 0.5);
        float blendW = abs(2.0 * phase0 - 1.0);
        float flowDist = 4.2;

        // Finite-difference dual-octave flowing water normals with distance anti-aliasing!
        float eps = 0.095;
        float hC = sampleRiverRipple(vWorldPos.xz, flowDir, phase0, phase1, blendW, flowDist);
        float hX = sampleRiverRipple(vWorldPos.xz + vec2(eps, 0.0), flowDir, phase0, phase1, blendW, flowDist);
        float hZ = sampleRiverRipple(vWorldPos.xz + vec2(0.0, eps), flowDir, phase0, phase1, blendW, flowDist);
        float normalLod = smoothstep(175.0, 18.0, camDist);
        float normalAmp = (0.36 + 0.14 * (1.0 - bankDist)) * (0.28 + 0.72 * normalLod);
        vec3 n = normalize(vNormal + vec3((hC - hX) * normalAmp / eps * 0.09, 0.0, (hC - hZ) * normalAmp / eps * 0.09));

        // Authentic Somerset River Avon shallow-to-deep linear-HDR color ramp:
        // Warm mossy pebble amber at very bank lip -> mossy teal shallows -> deep reflective slate-emerald center!
        float pebbleTex = avonNoise(vWorldPos.xz * 2.2) * 0.6 + avonNoise(vWorldPos.xz * 5.8) * 0.4;
        vec3 pebbleAmber = mix(vec3(0.11, 0.09, 0.04), vec3(0.18, 0.14, 0.065), pebbleTex);
        vec3 mossyTeal   = vec3(0.048, 0.140, 0.105);
        vec3 deepEmerald = vec3(0.015, 0.068, 0.074);
        vec3 riverBase = mix(pebbleAmber, mossyTeal, shallowToMid);
        riverBase = mix(riverBase, deepEmerald, midToDeep);

        // Sunlit riverbed caustics shimmering gently through shallow bank water
        float shallowCaustic = pow(clamp(hC * 1.15, 0.0, 1.0), 2.1) * (1.0 - midToDeep) * smoothstep(0.01, 0.09, bankDist);
        riverBase += uSunColor * vec3(0.75, 0.92, 0.65) * shallowCaustic * 0.18;

        // Subtle emerald-teal subsurface wave scatter when backlit by low Somerset sun
        float waveSss = pow(clamp(dot(viewDir, normalize(-sunDir + n * 0.48)), 0.0, 1.0), 3.5);
        riverBase += vec3(0.04, 0.17, 0.13) * waveSss * (0.35 + 0.65 * midToDeep);

        // Physically accurate Schlick Fresnel reflection (sky + drifting sunlit clouds + golden Cotswold hills!)
        float ndv = max(dot(viewDir, n), 0.0);
        float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 4.8);
        vec3 reflDir = reflect(-viewDir, n);
        float reflElev = clamp(reflDir.y, 0.0, 1.0);
        vec3 bankShadeRefl = vec3(0.09, 0.13, 0.08); // lush Somerset oak/willow riverbank reflection near grazing horizon
        vec3 skyRefl = mix(uHorizonColor * 0.68, uSkyColor * 0.84, pow(reflElev, 0.55));
        // Soft sunlit cumulus wisps reflected in the calm Avon channel
        float reflCloud = smoothstep(0.44, 0.80, avonNoise(reflDir.xz / (reflElev + 0.35) * 1.6 + vec2(uTime * 0.008, 0.0)));
        skyRefl = mix(skyRefl, uSunColor * 0.82, reflCloud * smoothstep(0.08, 0.42, reflElev) * 0.28);
        // Subtle reflected tree-line darkening hugging the near edges of the river
        vec3 envRefl = mix(mix(bankShadeRefl, skyRefl, 0.55), skyRefl, smoothstep(0.0, 0.38, bankDist));

        // Sparkling HDR sun specular glints racing along the flowing current!
        vec3 halfV = normalize(sunDir + viewDir);
        float ndh = max(dot(n, halfV), 0.0);
        float glintSpark = pow(ndh, 300.0) * 3.4 * (0.35 + 0.65 * normalLod);
        float sunTrail   = pow(ndh, 46.0) * 0.38;
        float sunCorona  = pow(max(dot(reflDir, sunDir), 0.0), 14.0) * 0.22;

        vec3 col = mix(riverBase, envRefl, clamp(fresnel * 0.88, 0.05, 0.90));
        col += uSunColor * (glintSpark + sunTrail + sunCorona);

        // Delicate animated shoreline foam & elongated downstream eddy streaks hugging both banks!
        float alongCoord = dot(vWorldPos.xz, flowDir);
        float crossCoord = dot(vWorldPos.xz, acrossDir);
        float edgeWobble = (avonNoise(vec2(alongCoord * 0.28 - uTime * 0.35 * uFlowSpeed, crossCoord * 0.6)) - 0.5) * 0.065;
        float foamEdgeDist = max(0.0, bankDist + edgeWobble);

        // 1. Frothy lapping riverbank shoreline foam lip
        float bankLip = 1.0 - smoothstep(0.0, 0.13, foamEdgeDist);
        float foamLace = smoothstep(0.32, 0.74, hC * 0.68 + avonNoise(vec2(alongCoord * 0.85 - uTime * 0.55 * uFlowSpeed, crossCoord * 1.4)) * 0.52);
        float shoreFoam = bankLip * foamLace;

        // 2. Trailing downstream eddy streaks slightly off the banks (vUv.x near 0.04..0.20 & 0.80..0.96)
        float eddyBand = smoothstep(0.03, 0.12, bankDist) * (1.0 - smoothstep(0.14, 0.34, bankDist));
        float streakNoise = avonNoise(vec2(alongCoord * 0.14 - uTime * 0.32 * uFlowSpeed, crossCoord * 2.4 + sin(alongCoord * 0.12) * 0.8));
        float eddyStreaks = eddyBand * smoothstep(0.62, 0.86, streakNoise) * (0.45 + 0.55 * hC) * 0.42;

        float totalFoam = clamp(shoreFoam * 0.82 + eddyStreaks, 0.0, 1.0) * smoothstep(155.0, 22.0, camDist);
        vec3 foamColor = mix(uHorizonColor * 0.95, uSunColor * 1.02, 0.48) * vec3(0.96, 0.98, 0.95);
        col = mix(col, foamColor, totalFoam * 0.72);

        // Gentle atmospheric Somerset valley horizon haze kiss on far river bends (complements scene FogExp2!)
        float horizonMist = smoothstep(70.0, 195.0, camDist) * 0.48;
        col = mix(col, uHorizonColor * 0.92, horizonMist);

        // Soft translucent bank edge feathering -> rich opaque deep center
        float edgeFeather = smoothstep(0.0, 0.045, bankDist);
        float alpha = mix(0.62, 0.94, shallowToMid) * (0.35 + 0.65 * edgeFeather);
        alpha = max(alpha, fresnel * 0.90 * edgeFeather);
        alpha = max(alpha, totalFoam * 0.78 * edgeFeather);

        gl_FragColor = vec4(col, clamp(alpha, 0.0, 0.97));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }
    `,
  });
}

/**
 * Volumetric Mediterranean clerestory sunlight beam shaft shader.
 */
export function createGodRayMaterial(): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0 },
      uColor: { value: new THREE.Color(0xffe4ad) },
      uOpacity: { value: 0.15 },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vNormalView;
      varying vec3 vViewPos;
      void main() {
        vUv = uv;
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vViewPos = -mv.xyz;
        vNormalView = normalize(normalMatrix * normal);
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      uniform vec3 uColor;
      uniform float uOpacity;
      varying vec2 vUv;
      varying vec3 vNormalView;
      varying vec3 vViewPos;

      void main() {
        vec3 vDir = normalize(vViewPos);
        float edge = pow(abs(dot(normalize(vNormalView), vDir)), 2.5);
        float vFade = smoothstep(0.0, 0.28, vUv.y) * smoothstep(1.0, 0.16, vUv.y);
        float dust = 0.82 + 0.18 * sin(vUv.y * 16.0 - uTime * 0.6 + vUv.x * 6.283);
        float a = edge * vFade * dust * uOpacity;
        gl_FragColor = vec4(uColor * 1.05, a);
      }
    `,
  });
}

/**
 * Animated HDR-bright flame sprite shader for Roman iron braziers and hanging oil lamps
 * (intensity > 1.0 drives soft golden UnrealBloom!).
 */
export function createFlameMaterial(): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0 },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      varying vec2 vUv;
      void main() {
        vec2 p = vUv * 2.0 - 1.0;
        p.x += sin(p.y * 5.0 - uTime * 9.5) * 0.14 * (vUv.y);
        float teardrop = length(vec2(p.x * (1.25 + vUv.y * 0.9), (p.y + 0.15) * 0.95));
        float core = smoothstep(0.68, 0.08, teardrop);
        float inner = smoothstep(0.36, 0.02, teardrop);
        vec3 col = mix(vec3(1.8, 0.45, 0.05), vec3(2.8, 1.9, 0.75), inner);
        float alpha = core * smoothstep(0.0, 0.18, vUv.y);
        gl_FragColor = vec4(col, alpha * 0.92);
      }
    `,
  });
}

/**
 * Modern Filmic Color-Grading + Subtle Micro-Clarity Unsharp Contrast + ACES-Complementary
 * Split-Tone Grade + Cinematic Vignette + Anti-Banding Film Grain post-processing pass.
 */
export const RomanFilmicShader = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
    uTime: { value: 0 },
    uWarmth: { value: 0.06 },
    uVignette: { value: 0.28 },
    uSubterranean: { value: 0.0 },
    uClarity: { value: 0.12 },
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform float uTime;
    uniform float uWarmth;
    uniform float uVignette;
    uniform float uSubterranean;
    uniform float uClarity;
    varying vec2 vUv;

    float rand(vec2 co) {
      return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
    }

    float calcLuma(vec3 c) {
      return dot(c, vec3(0.2126, 0.7152, 0.0722));
    }

    void main() {
      vec4 tex = texture2D(tDiffuse, vUv);
      vec3 col = tex.rgb;
      float luma = calcLuma(col);

      // 1. Subtle resolution-independent unsharp / micro-clarity contrast (crisp carved Bath stone & foliage!)
      if (uClarity > 0.001) {
        vec2 texel = clamp(abs(vec2(dFdx(vUv.x), dFdy(vUv.y))), vec2(0.00025), vec2(0.0035)) * 1.35;
        float lNW = calcLuma(texture2D(tDiffuse, vUv + vec2(-texel.x,  texel.y)).rgb);
        float lNE = calcLuma(texture2D(tDiffuse, vUv + vec2( texel.x,  texel.y)).rgb);
        float lSW = calcLuma(texture2D(tDiffuse, vUv + vec2(-texel.x, -texel.y)).rgb);
        float lSE = calcLuma(texture2D(tDiffuse, vUv + vec2( texel.x, -texel.y)).rgb);
        float localAvg = (lNW + lNE + lSW + lSE) * 0.25;
        float detail = clamp(luma - localAvg, -0.14, 0.14);
        // Protect deep shadows & bright sky silhouettes from unsharp halos
        float midMask = smoothstep(0.04, 0.22, luma) * smoothstep(0.96, 0.70, luma);
        float clarityLift = detail * uClarity * 2.15 * midMask;
        col = max(vec3(0.0), col + col * (clarityLift / max(luma, 0.10)));
        luma = calcLuma(col);
      }

      // 2. ACES-complementary contrast & highlight roll-off (rich sculpted stone, zero washed-out whites!)
      vec3 sCurve = col * col * (3.0 - 2.0 * col);
      col = mix(col, sCurve, 0.11);
      // Gentle shoulder compression protects sunlit Bath limestone & cumulus peaks from clipping to flat white
      vec3 over = max(col - vec3(0.86), vec3(0.0));
      col = col - over * (over / (over + vec3(0.28))) * 0.42;

      // 3. Refined Somerset / Aquae Sulis split-tone cinematic grade:
      //    deep cool Somerset sky-slate shadows -> rich golden limestone highlights
      luma = calcLuma(col);
      vec3 coolShadow = vec3(0.935, 0.968, 1.042);
      vec3 midNeutral = vec3(1.0 + uWarmth * 0.35, 1.0 + uWarmth * 0.12, 1.0 - uWarmth * 0.22);
      vec3 warmHigh   = vec3(1.0 + uWarmth * 0.92, 1.0 + uWarmth * 0.30, 1.0 - uWarmth * 0.58);
      vec3 dayGrade   = mix(coolShadow, midNeutral, smoothstep(0.06, 0.44, luma));
      dayGrade        = mix(dayGrade, warmHigh, smoothstep(0.48, 0.88, luma));

      vec3 subShadow  = vec3(0.96, 0.90, 0.88);
      vec3 subHigh    = vec3(1.10, 0.95, 0.84);
      vec3 subGrade   = mix(subShadow, subHigh, smoothstep(0.15, 0.82, luma));
      col *= mix(dayGrade, subGrade, uSubterranean);

      // 4. Intelligent vibrance lift (enriches subtle stone/foliage/emerald pools without oversaturating reds/golds)
      float newLuma = calcLuma(col);
      float cMax = max(col.r, max(col.g, col.b));
      float cMin = min(col.r, min(col.g, col.b));
      float sat = cMax - cMin;
      float vibAmt = 1.0 + 0.11 * (1.0 - clamp(sat * 1.25, 0.0, 1.0));
      col = mix(vec3(newLuma), col, vibAmt);

      // 5. Soft cinematic lens vignette
      vec2 dist = (vUv - 0.5) * 1.414;
      float vig = 1.0 - dot(dist, dist) * uVignette;
      col *= clamp(vig, 0.62, 1.0);

      // 6. Subtle triangular-distribution film dither grain (eliminates 8-bit sky/fog gradient banding)
      float n1 = rand(vUv + fract(uTime * 0.17));
      float n2 = rand(vUv * 1.37 - fract(uTime * 0.23));
      float grain = (n1 - n2) * 0.011;
      col += grain;

      gl_FragColor = vec4(clamp(col, 0.0, 1.0), tex.a);
    }
  `,
};

interface SteamParticle {
  sprite: THREE.Sprite;
  baseX: number;
  baseZ: number;
  baseY: number;
  speed: number;
  phase: number;
  scaleBase: number;
  maxRise: number;
}

/**
 * Dense layered steam plume system for the Caldarium (and light wisps over Tepidarium).
 */
export class SteamField {
  public group = new THREE.Group();
  private particles: SteamParticle[] = [];

  constructor(
    steamTex: THREE.Texture,
    bounds: { minX: number; maxX: number; minZ: number; maxZ: number; baseY: number },
    count: number,
    maxRise = 3.2,
    scaleRange: [number, number] = [2.2, 4.0]
  ) {
    for (let i = 0; i < count; i++) {
      const mat = new THREE.SpriteMaterial({
        map: steamTex,
        color: 0xf4eee4,
        transparent: true,
        opacity: 0.18,
        depthWrite: false,
      });
      const sprite = new THREE.Sprite(mat);
      const bx = bounds.minX + Math.random() * (bounds.maxX - bounds.minX);
      const bz = bounds.minZ + Math.random() * (bounds.maxZ - bounds.minZ);
      const s = scaleRange[0] + Math.random() * (scaleRange[1] - scaleRange[0]);
      sprite.position.set(bx, bounds.baseY, bz);
      sprite.scale.set(s, s * 0.85, 1);
      this.group.add(sprite);

      this.particles.push({
        sprite,
        baseX: bx,
        baseZ: bz,
        baseY: bounds.baseY,
        speed: 0.22 + Math.random() * 0.25,
        phase: Math.random(),
        scaleBase: s,
        maxRise,
      });
    }
  }

  public update(dt: number, density: number, time: number, qualityScale = 1): void {
    const activeCount = Math.max(4, Math.floor(this.particles.length * qualityScale));
    for (let i = 0; i < this.particles.length; i++) {
      const p = this.particles[i];
      if (i >= activeCount || density <= 0.02) {
        p.sprite.visible = false;
        continue;
      }
      p.sprite.visible = true;
      p.phase = (p.phase + dt * p.speed * (0.45 + density * 0.75)) % 1.0;
      const y = p.baseY + p.phase * p.maxRise;
      const swayX = Math.sin(time * 0.45 + i * 1.7) * 0.45 * p.phase;
      const swayZ = Math.cos(time * 0.38 + i * 2.1) * 0.45 * p.phase;
      p.sprite.position.set(p.baseX + swayX, y, p.baseZ + swayZ);

      const grow = 0.78 + p.phase * 0.85;
      p.sprite.scale.set(p.scaleBase * grow, p.scaleBase * 0.82 * grow, 1);

      const env = Math.sin(p.phase * Math.PI);
      const mat = p.sprite.material as THREE.SpriteMaterial;
      mat.opacity = Math.min(0.56, env * density * 0.52);
      if (density > 0.78) {
        mat.color.setRGB(0.99, 0.88, 0.80);
      } else {
        mat.color.setRGB(0.95, 0.93, 0.90);
      }
    }
  }
}
