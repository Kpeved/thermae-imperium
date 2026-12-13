import * as THREE from 'three';

/**
 * Generates a rich multi-band HDR PMREM Image-Based Lighting (IBL) environment map
 * tuned for Aquae Sulis (Bath) and the surrounding Romano-British Somerset valley:
 * - Blazing HDR Somerset sun disc + Mie circumsolar aureole (drives razor-crisp metallic specular glints!)
 * - Deep cerulean sky zenith with soft luminous cumulus reflection streaks overhead
 * - High-contrast architectural Bath honey-limestone piers alternating with shadowed colonnade arches
 *   & warm terracotta eaves around the horizon (makes gilded Sulis Minerva gold & antique bronze truly gleam!)
 * - Luminous emerald-jade Great Bath water bounce & warm flagstone reflectance from below
 * - Clerestory skylight & brazier HDR highlight cards for realistic wet-flagstone & marble reflections
 */
export function buildMediterraneanIBL(renderer: THREE.WebGLRenderer): THREE.Texture {
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();

  const envScene = new THREE.Scene();
  const tempGeos: THREE.BufferGeometry[] = [];
  const tempMats: THREE.Material[] = [];

  // Multi-band HDR sky / Bath-stone colonnade / emerald thermal-pool reflection dome
  const domeGeo = new THREE.SphereGeometry(32, 48, 32);
  tempGeos.push(domeGeo);
  const domeMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    uniforms: {
      uSunDir: { value: new THREE.Vector3(0.42, 0.80, 0.36).normalize() },
    },
    vertexShader: /* glsl */ `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      uniform vec3 uSunDir;
      varying vec3 vDir;

      float iblHash(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
      }

      float iblNoise(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(
          mix(iblHash(i + vec2(0.0, 0.0)), iblHash(i + vec2(1.0, 0.0)), u.x),
          mix(iblHash(i + vec2(0.0, 1.0)), iblHash(i + vec2(1.0, 1.0)), u.x),
          u.y
        );
      }

      void main() {
        vec3 d = normalize(vDir);
        float y = d.y;
        float az = atan(d.z, d.x);

        // 1. Upper hemisphere: Somerset cerulean zenith -> luminous warm golden-mist horizon
        vec3 zenith = vec3(0.20, 0.48, 0.88);
        vec3 midSky = vec3(0.50, 0.74, 0.96);
        vec3 horizon = vec3(1.26, 1.08, 0.82);
        float hy = max(y, 0.0);
        vec3 skyCol = mix(horizon, midSky, smoothstep(0.0, 0.28, hy));
        skyCol = mix(skyCol, zenith, pow(hy, 0.62));

        // Soft luminous cumulus cloud bands in upper IBL (gives realistic soft reflections on wet marble & gold!)
        if (y > 0.06) {
          vec2 cUv = d.xz / (y + 0.35) * 1.4;
          float c = iblNoise(cUv) * 0.65 + iblNoise(cUv * 2.3 + 4.1) * 0.35;
          float cMask = smoothstep(0.46, 0.78, c) * smoothstep(0.06, 0.34, y);
          skyCol = mix(skyCol, vec3(1.45, 1.38, 1.24), cMask * 0.48);
        }

        // 2. Architectural mid-horizon contrast band: sunlit Bath honey-limestone piers vs shadowed colonnade arches
        float archWave = sin(az * 6.0) * 0.5 + 0.5;
        float pierMask = smoothstep(0.28, 0.72, archWave);
        vec3 sunlitLimestone = vec3(1.18, 0.92, 0.60);
        vec3 terracottaEave  = vec3(0.96, 0.52, 0.30);
        vec3 shadowColonnade = vec3(0.24, 0.28, 0.34);
        vec3 archBand = mix(shadowColonnade, sunlitLimestone, pierMask);
        archBand = mix(archBand, terracottaEave, smoothstep(0.04, 0.14, y) * (1.0 - smoothstep(0.14, 0.24, y)) * 0.55);

        // 3. Lower hemisphere: warm sunlit Bath flagstone & Somerset oolitic stone bounce
        // (Localized emerald thermal pool caustics are projected per-pool in lightingShader.ts so dry outdoor cornices stay warmly golden!)
        vec3 flagstoneBounce = vec3(0.58, 0.48, 0.36);
        vec3 warmStoneBounce = vec3(0.32, 0.27, 0.20);
        vec3 groundCol = mix(flagstoneBounce, warmStoneBounce, pow(max(-y, 0.0), 0.68));

        vec3 col = y >= 0.0 ? skyCol : mix(horizon * 0.82, groundCol, smoothstep(0.0, -0.36, y));
        // Blend architectural colonnade reflection band gently around the horizon (-0.18 .. +0.20)
        float bandEnv = smoothstep(-0.24, -0.02, y) * (1.0 - smoothstep(0.05, 0.24, y));
        col = mix(col, archBand, bandEnv * 0.52);

        // 4. High-dynamic-range golden sun disc & Mie aureole (drives sharp metallic highlights!)
        float sunDot = max(dot(d, uSunDir), 0.0);
        col += vec3(1.0, 0.86, 0.60) * pow(sunDot, 14.0) * 1.65;
        col += vec3(1.0, 0.96, 0.84) * pow(sunDot, 260.0) * 16.0;

        // 5. Warm interior Roman brazier & hanging oil-lamp specular accents around lower horizon
        float lampAz = pow(max(0.0, sin(az * 4.0 + 0.35)), 10.0) * exp(-abs(y + 0.07) * 11.0);
        col += vec3(2.2, 1.02, 0.34) * lampAz;

        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  tempMats.push(domeMat);
  envScene.add(new THREE.Mesh(domeGeo, domeMat));

  // Crisp HDR clerestory skylight strips (mimic Great Bath arched windows for mirror-crisp wet-floor & gold glints!)
  const skylightGeo = new THREE.PlaneGeometry(16, 5.5);
  const skylightMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.75, 2.35, 1.75) });
  tempGeos.push(skylightGeo);
  tempMats.push(skylightMat);

  const southClerestory = new THREE.Mesh(skylightGeo, skylightMat);
  southClerestory.position.set(0, 14.5, 6.5);
  southClerestory.lookAt(0, 0, 0);
  envScene.add(southClerestory);

  const oculusGeo = new THREE.CircleGeometry(5.2, 24);
  const oculusMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.45, 1.85, 2.35) });
  tempGeos.push(oculusGeo);
  tempMats.push(oculusMat);
  const skyFillCard = new THREE.Mesh(oculusGeo, oculusMat);
  skyFillCard.position.set(-4, 17, -6);
  skyFillCard.lookAt(0, 0, 0);
  envScene.add(skyFillCard);

  // Warm sunlit Bath honey-limestone bounce walls + golden flagstone under-card
  const wallGeo = new THREE.PlaneGeometry(11, 6.5);
  const warmWallMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.18, 0.86, 0.56) });
  tempGeos.push(wallGeo);
  tempMats.push(warmWallMat);
  for (let i = 0; i < 4; i++) {
    const a = (i * Math.PI) / 2 + 0.42;
    const panel = new THREE.Mesh(wallGeo, warmWallMat);
    panel.position.set(Math.cos(a) * 16, 2.2, Math.sin(a) * 16);
    panel.lookAt(0, 2.2, 0);
    envScene.add(panel);
  }

  const poolCardGeo = new THREE.PlaneGeometry(18, 10);
  const poolCardMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.46, 0.39, 0.30) });
  tempGeos.push(poolCardGeo);
  tempMats.push(poolCardMat);
  const poolBounceCard = new THREE.Mesh(poolCardGeo, poolCardMat);
  poolBounceCard.position.set(0, -14, 0);
  poolBounceCard.rotation.x = -Math.PI / 2;
  envScene.add(poolBounceCard);

  const rt = pmrem.fromScene(envScene, 0.032);
  pmrem.dispose();
  for (const g of tempGeos) g.dispose();
  for (const m of tempMats) m.dispose();
  return rt.texture;
}

/**
 * Physically-inspired Romano-British Somerset atmospheric sky dome:
 * - 380m-radius dome (camera-centered infinite skybox with depth clamp so 250m-half-extent Somerset valley hills NEVER clip!)
 * - Rayleigh zenith-to-horizon scattering with warm solar-azimuth forward scatter vs cool anti-solar blue
 * - Henyey-Greenstein Mie sun halo, luminous corona & crisp HDR solar disc
 * - Layered drifting procedural FBM clouds (wispy high cirrus + multi-octave sunlit cumulus with soft cool-blue undersides!)
 * - Warm golden-mist horizon haze blending seamlessly into distant Cotswold hills & valley fog
 */
export class MediterraneanSkyDome {
  public mesh: THREE.Mesh;
  public material: THREE.ShaderMaterial;

  constructor() {
    const geo = new THREE.SphereGeometry(380, 48, 32);
    this.material = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      depthWrite: false,
      depthFunc: THREE.LessEqualDepth,
      uniforms: {
        uTime: { value: 0 },
        uSunDir: { value: new THREE.Vector3(0.42, 0.80, 0.36).normalize() },
        uZenithColor: { value: new THREE.Color(0x225eb0) },
        uHorizonColor: { value: new THREE.Color(0xe6d9be) },
        uSunColor: { value: new THREE.Color(0xfff1cc) },
        uHazeColor: { value: new THREE.Color(0xdadcd2) },
        uCloudLitColor: { value: new THREE.Color(0xfffaf0) },
        uCloudShadeColor: { value: new THREE.Color(0x7c97b8) },
        uSunArc: { value: 0.45 },
      },
      vertexShader: /* glsl */ `
        varying vec3 vDir;
        void main() {
          vDir = normalize(position);
          // Infinite-sky camera-centered dome at 380m radius with safe NDC far-depth clamp:
          // never clipped by camera.far (720m) and never clips 250m-half-extent Somerset valley hills!
          vec4 wp = vec4(position + cameraPosition, 1.0);
          vec4 clip = projectionMatrix * viewMatrix * wp;
          clip.z = clip.w * 0.999995;
          gl_Position = clip;
        }
      `,
      fragmentShader: /* glsl */ `
        uniform float uTime;
        uniform vec3 uSunDir;
        uniform vec3 uZenithColor;
        uniform vec3 uHorizonColor;
        uniform vec3 uSunColor;
        uniform vec3 uHazeColor;
        uniform vec3 uCloudLitColor;
        uniform vec3 uCloudShadeColor;
        uniform float uSunArc;
        varying vec3 vDir;

        float skyHash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }

        float skyNoise(vec2 p) {
          vec2 i = floor(p);
          vec2 f = fract(p);
          vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(
            mix(skyHash(i + vec2(0.0, 0.0)), skyHash(i + vec2(1.0, 0.0)), u.x),
            mix(skyHash(i + vec2(0.0, 1.0)), skyHash(i + vec2(1.0, 1.0)), u.x),
            u.y
          );
        }

        // Rotated 5-octave FBM prevents grid alignment artifacts in drifting Somerset cumulus
        const mat2 FBM_ROT = mat2(0.80, 0.60, -0.60, 0.80);

        float skyFbm(vec2 p) {
          float v = 0.0;
          float a = 0.5;
          for (int i = 0; i < 5; i++) {
            v += a * skyNoise(p);
            p = FBM_ROT * p * 2.03 + vec2(11.3, 6.7);
            a *= 0.5;
          }
          return v;
        }

        // Henyey-Greenstein Mie forward-scattering phase function
        float hgPhase(float cosTheta, float g) {
          float g2 = g * g;
          float denom = max(1.0 + g2 - 2.0 * g * cosTheta, 0.0005);
          return (1.0 - g2) / (4.0 * 3.14159265 * pow(denom, 1.5));
        }

        void main() {
          vec3 d = normalize(vDir);
          vec3 sunDir = normalize(uSunDir);
          float h = clamp(d.y, 0.0, 1.0);
          float sunDot = dot(d, sunDir);
          float sunDotPos = max(sunDot, 0.0);

          // 1. Physically-inspired Rayleigh atmospheric gradient (optical airmass falloff)
          float rayleighCurve = pow(h, 0.46);
          vec3 midAtmosphere = mix(uHorizonColor, uZenithColor, 0.58) * vec3(0.95, 1.01, 1.06);
          vec3 sky = mix(uHorizonColor, midAtmosphere, smoothstep(0.0, 0.32, h));
          sky = mix(sky, uZenithColor, smoothstep(0.18, 0.96, rayleighCurve));

          // Solar-azimuth atmospheric asymmetry (warmer golden scatter toward sun, cooler blue opposite!)
          vec2 dXZ = normalize(d.xz + vec2(1e-5));
          vec2 sXZ = normalize(sunDir.xz + vec2(1e-5));
          float sunAz = dot(dXZ, sXZ) * 0.5 + 0.5;
          float lowBand = pow(1.0 - h, 2.8);
          sky += uSunColor * vec3(0.24, 0.16, 0.06) * sunAz * lowBand * 0.65;
          sky = mix(sky, sky * vec3(0.90, 0.95, 1.06), (1.0 - sunAz) * lowBand * 0.35);

          // 2. Mie sun-halo scattering, luminous corona & crisp HDR solar disc
          float mieWide = hgPhase(sunDot, 0.68) * 0.38;
          float mieHalo = hgPhase(sunDot, 0.90) * 0.22;
          float sunCorona = pow(sunDotPos, 64.0) * 0.85 + pow(sunDotPos, 280.0) * 2.4;
          float sunDisc = smoothstep(0.9988, 0.99965, sunDot) * 6.5;
          float aboveHorizon = smoothstep(-0.04, 0.04, d.y);
          sky += uSunColor * (mieWide + mieHalo + sunCorona + sunDisc) * aboveHorizon;

          // 3. Layered Somerset procedural clouds (high wispy cirrus + billowing sunlit cumulus!)
          if (d.y > 0.02) {
            float horizonFade = smoothstep(0.02, 0.24, d.y);

            // Layer A: Delicate high-altitude wind-sheared cirrus wisps
            vec2 cirrusUv = d.xz / (d.y + 0.18) * vec2(0.85, 1.75) + vec2(uTime * 0.0045, uTime * 0.0022);
            float cirWarp = skyNoise(cirrusUv * 1.4);
            float cir = skyFbm(cirrusUv + vec2(cirWarp * 0.45, -cirWarp * 0.25));
            float cirMask = smoothstep(0.56, 0.82, cir) * horizonFade * 0.36;
            vec3 cirCol = mix(uCloudLitColor * 0.94, uSunColor * 1.15, pow(sunDotPos, 2.2) * 0.55);
            sky = mix(sky, cirCol, cirMask);

            // Layer B: Billowing multi-octave Somerset cumulus with sunlit tops & soft cool-blue undersides!
            vec2 cloudProj = d.xz / (d.y + 0.24);
            vec2 cloudUv = cloudProj * 1.18 + vec2(uTime * 0.0095, uTime * 0.0048);
            // Gentle domain warp for natural puffy cumulus edges
            vec2 warp = vec2(skyNoise(cloudUv * 0.9 + 2.3), skyNoise(cloudUv * 0.9 + 7.1)) - 0.5;
            vec2 warpedUv = cloudUv + warp * 0.42;
            float cDensity = skyFbm(warpedUv);

            // Directional shadow sample offset toward sun to shade bright tops vs soft cool undersides!
            vec2 sunStep = normalize(sunDir.xz + vec2(1e-4)) * 0.18;
            float cSunSample = skyFbm(warpedUv + sunStep);
            float lightTrans = clamp((cDensity - cSunSample) * 2.5 + 0.54, 0.0, 1.0);
            // Upper crown lift + directional sun transmission
            float cloudMask = smoothstep(0.45, 0.77, cDensity) * horizonFade;
            float cloudThickness = smoothstep(0.45, 0.86, cDensity);

            // Soft cool-blue Somerset cloud underside -> warm luminous sunlit cumulus tops!
            vec3 baseCloud = mix(uCloudShadeColor, uCloudLitColor, clamp(lightTrans * 0.78 + (1.0 - cloudThickness) * 0.32, 0.0, 1.0));
            // Mie silver-lining rim around sunlit cloud edges near the solar disc
            float silverLining = pow(sunDotPos, 5.0) * (1.0 - cloudThickness * 0.55) * 0.72;
            baseCloud += uSunColor * silverLining;
            // Atmospheric aerial perspective tint on distant low clouds
            baseCloud = mix(uHazeColor * 1.04, baseCloud, smoothstep(0.02, 0.30, d.y));

            sky = mix(sky, baseCloud, cloudMask * 0.82);
          }

          // 4. Warm Somerset golden-mist horizon haze band (seamlessly blends distant Cotswold hills & FogExp2!)
          float mistBand = exp(-abs(d.y - 0.015) * 11.5);
          vec3 goldenMist = mix(uHazeColor, uHorizonColor * 1.04, 0.35 + 0.45 * sunAz);
          sky = mix(sky, goldenMist, mistBand * 0.76);

          // Soft sub-horizon valley ground blend (avoids any hard horizon seam below d.y = 0)
          if (d.y < 0.0) {
            vec3 valleyGround = mix(uHazeColor * 0.82, vec3(0.24, 0.30, 0.22), smoothstep(0.0, -0.35, d.y));
            sky = mix(goldenMist, valleyGround, smoothstep(0.0, -0.18, d.y));
          }

          gl_FragColor = vec4(sky, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }
      `,
    });
    this.mesh = new THREE.Mesh(geo, this.material);
    this.mesh.frustumCulled = false;
  }

  public update(time: number, sunPos: THREE.Vector3, sunArc: number): void {
    const u = this.material.uniforms;
    u.uTime.value = time;
    u.uSunDir.value.copy(sunPos).normalize();
    u.uSunArc.value = sunArc;

    // Smooth continuous diurnal Somerset sky palette (Dawn -> Imperial Noon -> Golden Afternoon -> Dusk)
    const smooth = (edge0: number, edge1: number, x: number): number => {
      const t = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
      return t * t * (3 - 2 * t);
    };

    const toDay = smooth(0.14, 0.34, sunArc);
    const toDusk = smooth(0.68, 0.96, sunArc);

    const lerp3 = (a: [number, number, number], b: [number, number, number], t: number): [number, number, number] => [
      a[0] + (b[0] - a[0]) * t,
      a[1] + (b[1] - a[1]) * t,
      a[2] + (b[2] - a[2]) * t,
    ];

    const evalKey = (
      dawn: [number, number, number],
      day: [number, number, number],
      dusk: [number, number, number]
    ): [number, number, number] => lerp3(lerp3(dawn, day, toDay), dusk, toDusk);

    // Calibrated linear-HDR colors (matches bathhouse.ts water reflection reads & main.ts Somerset fog!)
    const zenith = evalKey([0.20, 0.42, 0.76], [0.13, 0.38, 0.78], [0.06, 0.11, 0.28]);
    const horizon = evalKey([0.98, 0.74, 0.50], [0.84, 0.85, 0.77], [0.68, 0.30, 0.18]);
    const sunCol = evalKey([1.00, 0.84, 0.58], [1.00, 0.95, 0.82], [1.00, 0.44, 0.22]);
    const hazeCol = evalKey([0.84, 0.74, 0.62], [0.74, 0.78, 0.73], [0.46, 0.28, 0.22]);
    const cloudLit = evalKey([1.06, 0.88, 0.72], [1.05, 1.02, 0.95], [0.92, 0.50, 0.34]);
    const cloudShade = evalKey([0.38, 0.44, 0.60], [0.40, 0.52, 0.68], [0.16, 0.17, 0.28]);

    u.uZenithColor.value.setRGB(zenith[0], zenith[1], zenith[2]);
    u.uHorizonColor.value.setRGB(horizon[0], horizon[1], horizon[2]);
    u.uSunColor.value.setRGB(sunCol[0], sunCol[1], sunCol[2]);
    u.uHazeColor.value.setRGB(hazeCol[0], hazeCol[1], hazeCol[2]);
    u.uCloudLitColor.value.setRGB(cloudLit[0], cloudLit[1], cloudLit[2]);
    u.uCloudShadeColor.value.setRGB(cloudShade[0], cloudShade[1], cloudShade[2]);
  }
}

export function createSoftParticleTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 64;
  c.height = 64;
  const ctx = c.getContext('2d')!;
  const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0.0, 'rgba(255,255,255,1.0)');
  g.addColorStop(0.32, 'rgba(255,248,225,0.72)');
  g.addColorStop(0.7, 'rgba(255,235,190,0.18)');
  g.addColorStop(1.0, 'rgba(255,220,160,0.0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Drifting golden sunlit dust motes dancing inside the Atrium & wing clerestory sunbeams.
 */
export class SunlitDustMotes {
  public points: THREE.Points;
  private phases: Float32Array;
  private basePos: Float32Array;
  private positions: Float32Array;

  constructor(count = 160, spriteTex?: THREE.Texture) {
    this.positions = new Float32Array(count * 3);
    this.basePos = new Float32Array(count * 3);
    this.phases = new Float32Array(count);

    for (let i = 0; i < count; i++) {
      // Distribute across v2 1:1 Aquae Sulis sunlit halls: Great Bath, Circular Bath, Lucas Bath,
      // Men's West Suite & SW Laconicum, Women's East Suite, and South Outdoor Roman Gym
      const region = i % 7;
      let bx = 0;
      let by = 1.0 + Math.random() * 8.0;
      let bz = 0;
      if (region === 0 || region === 1) {
        // Great Bath Basilica Hall clerestory sunbeams (X: -11..+11, Z: -5.5..+5.5)
        bx = -11.0 + Math.random() * 22.0;
        bz = -5.5 + Math.random() * 11.0;
      } else if (region === 2) {
        // Circular Bath skylight (X: -22.5..-16, Z: -4.5..+1.5)
        bx = -22.5 + Math.random() * 6.5;
        by = 0.8 + Math.random() * 5.2;
        bz = -4.5 + Math.random() * 6.0;
      } else if (region === 3) {
        // Lucas Bath clerestory & apses (X: +16..+22.5, Z: -5..+5)
        bx = 16.0 + Math.random() * 6.5;
        by = 0.8 + Math.random() * 5.2;
        bz = -5.0 + Math.random() * 10.0;
      } else if (region === 4) {
        // Men's West Suite & SW Domed Laconicum oculus (X: -38..-26, Z: -5..+11)
        bx = -38.0 + Math.random() * 12.0;
        by = 0.8 + Math.random() * 5.5;
        bz = -5.0 + Math.random() * 16.0;
      } else if (region === 5) {
        // Women's East Suite (Caldarium F & Tepidarium E) (X: +26..+35, Z: -5..+6.5)
        bx = 26.0 + Math.random() * 9.0;
        by = 0.8 + Math.random() * 5.2;
        bz = -5.0 + Math.random() * 11.5;
      } else {
        // South Outdoor Roman Gym / Palaestra courtyard sunbeams (X: -12..+22, Z: +12.5..+18.5)
        bx = -12.0 + Math.random() * 34.0;
        by = 0.7 + Math.random() * 4.5;
        bz = 12.5 + Math.random() * 6.0;
      }
      this.basePos[i * 3] = bx;
      this.basePos[i * 3 + 1] = by;
      this.basePos[i * 3 + 2] = bz;
      this.phases[i] = Math.random() * Math.PI * 2;
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(this.positions, 3));

    const mat = new THREE.PointsMaterial({
      color: 0xffe6ad,
      map: spriteTex ?? createSoftParticleTexture(),
      size: 0.095,
      transparent: true,
      opacity: 0.62,
      alphaTest: 0.01,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    this.points = new THREE.Points(geo, mat);
  }

  public update(time: number, visible: boolean): void {
    this.points.visible = visible;
    if (!visible) return;
    const attr = this.points.geometry.getAttribute('position') as THREE.BufferAttribute;
    for (let i = 0; i < this.phases.length; i++) {
      const p = this.phases[i];
      this.positions[i * 3] = this.basePos[i * 3] + Math.sin(time * 0.25 + p) * 0.45;
      this.positions[i * 3 + 1] = this.basePos[i * 3 + 1] + Math.cos(time * 0.19 + p * 1.3) * 0.32;
      this.positions[i * 3 + 2] = this.basePos[i * 3 + 2] + Math.sin(time * 0.21 + p * 0.8) * 0.45;
    }
    attr.needsUpdate = true;
  }
}
