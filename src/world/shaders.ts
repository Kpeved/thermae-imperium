import * as THREE from 'three';

/**
 * Next-Gen Roman bath water shader:
 * - Multi-octave animated wave displacement & crisp normal ripples
 * - Realistic Fresnel reflection blending sunlit sky azure & warm travertine colonnade bounce
 * - Shoreline edge meniscus & sparkling micro-foam against marble pool coping
 * - Depth absorption (pale turquoise near marble edges/steps -> rich deep Mediterranean teal in basin center)
 * - Scrolling dual-layer Voronoi caustics
 * - Smooth transition from crystal clarity to murky olive grime + visceral swirling arterial crimson blood
 */
export function createRomanWaterMaterial(causticsTex: THREE.Texture): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0 },
      uClarity: { value: 0.95 },
      uBlood: { value: 0.0 },
      uTempNorm: { value: 0.3 },
      uSunColor: { value: new THREE.Color(0xfff1d0) },
      uSkyColor: { value: new THREE.Color(0x5fa4e6) },
      uCaustics: { value: causticsTex },
    },
    vertexShader: /* glsl */ `
      uniform float uTime;
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      void main() {
        vUv = uv;
        vec3 pos = position;
        float w1 = sin(pos.x * 2.4 + uTime * 1.85) * cos(pos.y * 2.1 + uTime * 1.45) * 0.016;
        float w2 = sin(pos.x * 5.6 - uTime * 2.6 + pos.y * 4.2) * 0.007;
        float w3 = cos(pos.x * 8.4 + pos.y * 7.8 + uTime * 3.4) * 0.003;
        pos.z += w1 + w2 + w3;

        float dx = cos(pos.x * 2.4 + uTime * 1.85) * 2.4 * cos(pos.y * 2.1 + uTime * 1.45) * 0.016
                 + cos(pos.x * 5.6 - uTime * 2.6 + pos.y * 4.2) * 5.6 * 0.007;
        float dy = -sin(pos.x * 2.4 + uTime * 1.85) * sin(pos.y * 2.1 + uTime * 1.45) * 2.1 * 0.016
                 + cos(pos.x * 5.6 - uTime * 2.6 + pos.y * 4.2) * 4.2 * 0.007;
        vec3 localN = normalize(vec3(-dx * 4.2, -dy * 4.2, 1.0));
        vNormal = normalize(mat3(modelMatrix) * localN);

        vec4 wp = modelMatrix * vec4(pos, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      uniform float uClarity;
      uniform float uBlood;
      uniform float uTempNorm;
      uniform vec3 uSunColor;
      uniform vec3 uSkyColor;
      uniform sampler2D uCaustics;

      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      void main() {
        // High-frequency normal ripple detail from caustics gradient
        vec2 uv1 = vWorldPos.xz * 0.25 + vec2(uTime * 0.032, uTime * 0.021);
        vec2 uv2 = vWorldPos.xz * 0.34 - vec2(uTime * 0.026, -uTime * 0.019);
        float c1 = texture2D(uCaustics, uv1).r;
        float c2 = texture2D(uCaustics, uv2).r;
        float caustic = pow(clamp((c1 + c2) * 0.66, 0.0, 1.0), 1.75);

        vec3 n = normalize(vNormal + vec3((c1 - 0.5) * 0.16, 0.0, (c2 - 0.5) * 0.16));
        vec3 viewDir = normalize(cameraPosition - vWorldPos);
        float fresnel = pow(1.0 - max(dot(viewDir, n), 0.0), 3.6);

        // Edge distance for depth absorption & marble meniscus foam!
        float edgeDist = min(min(vUv.x, 1.0 - vUv.x), min(vUv.y, 1.0 - vUv.y));
        float deepMask = smoothstep(0.0, 0.28, edgeDist);

        // Shallow turquoise-aqua -> deep rich Mediterranean emerald-teal
        vec3 shallowClear = mix(vec3(0.24, 0.72, 0.76), vec3(0.28, 0.70, 0.64), uTempNorm);
        vec3 deepClear = mix(vec3(0.04, 0.34, 0.44), vec3(0.07, 0.40, 0.38), uTempNorm);
        vec3 clearCol = mix(shallowClear, deepClear, deepMask);

        // Dirty murky water
        vec3 murkyCol = vec3(0.25, 0.26, 0.15);
        vec3 baseCol = mix(murkyCol, clearCol, clamp(uClarity, 0.0, 1.0));

        // Swirling arterial blood propagation
        vec3 bloodCol = vec3(0.42, 0.025, 0.035);
        float bloodSwirl = clamp(uBlood * (0.84 + 0.32 * sin(vWorldPos.x * 2.1 + vWorldPos.z * 1.4 + uTime * 0.8)), 0.0, 1.0);
        baseCol = mix(baseCol, bloodCol, bloodSwirl);

        // Sky + warm marble colonnade environment reflection via Fresnel
        vec3 warmMarbleRefl = vec3(0.95, 0.85, 0.68);
        vec3 reflCol = mix(warmMarbleRefl, uSkyColor * 1.25, clamp(n.y * 0.65, 0.0, 1.0));

        // Crisp HDR sun specular sparkle (triggers UnrealBloom subtly!)
        vec3 sunDir = normalize(vec3(0.36, 0.86, 0.28));
        vec3 halfV = normalize(sunDir + viewDir);
        float specSharp = pow(max(dot(n, halfV), 0.0), 160.0) * 1.85;
        float specSoft = pow(max(dot(n, halfV), 0.0), 28.0) * 0.25;

        float causticVis = clamp(uClarity * (1.0 - uBlood * 0.82), 0.04, 1.0);
        vec3 col = baseCol + caustic * uSunColor * 0.36 * causticVis;
        col = mix(col, reflCol, clamp(fresnel * 0.62, 0.0, 0.75));
        col += uSunColor * (specSharp * (0.55 + 0.45 * uClarity) + specSoft);

        // Delicate sparkling meniscus foam right along marble rim
        float waveEdge = 0.022 + 0.008 * sin(vWorldPos.x * 5.0 + vWorldPos.z * 5.0 + uTime * 2.5);
        float foam = (1.0 - smoothstep(0.0, waveEdge, edgeDist)) * (0.45 + 0.4 * c1);
        col = mix(col, vec3(0.95, 0.96, 0.94), foam * 0.55);

        float alpha = mix(0.94, mix(0.56, 0.78, deepMask), uClarity);
        alpha = max(alpha, 0.72 + bloodSwirl * 0.25);
        alpha = max(alpha, fresnel * 0.85);

        gl_FragColor = vec4(col, clamp(alpha, 0.54, 0.97));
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
        float edge = pow(abs(dot(normalize(vNormalView), vDir)), 1.75);
        float vFade = smoothstep(0.0, 0.26, vUv.y) * smoothstep(1.0, 0.14, vUv.y);
        float dust = 0.80 + 0.20 * sin(vUv.y * 16.0 - uTime * 0.6 + vUv.x * 6.283);
        float a = edge * vFade * dust * uOpacity;
        gl_FragColor = vec4(uColor * 1.25, a);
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
 * Modern Filmic Color-Grading + Cinematic Contrast + Subtle Vignette + Micro-Grain post-processing pass.
 */
export const RomanFilmicShader = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
    uTime: { value: 0 },
    uWarmth: { value: 0.06 },
    uVignette: { value: 0.28 },
    uSubterranean: { value: 0.0 },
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
    varying vec2 vUv;

    float rand(vec2 co) {
      return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
    }

    void main() {
      vec4 tex = texture2D(tDiffuse, vUv);
      vec3 col = tex.rgb;

      // Subtle S-curve contrast for modern cinematic depth (rich shadows, luminous marble highlights)
      col = mix(col, col * col * (3.0 - 2.0 * col), 0.16);

      // Split-tone Mediterranean grade: warm golden sunlight highlights, deep cool slate shadows
      float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
      vec3 coolShadow = vec3(0.95, 0.97, 1.03);
      vec3 warmHigh = vec3(1.0 + uWarmth, 1.0 + uWarmth * 0.35, 1.0 - uWarmth * 0.55);
      vec3 subGrade = vec3(1.06, 0.94, 0.88);
      vec3 grade = mix(mix(coolShadow, warmHigh, smoothstep(0.18, 0.82, luma)), subGrade, uSubterranean);
      col *= grade;

      // Slight saturation lift so Pompeian frescoes and turquoise water feel lush & modern
      col = mix(vec3(luma), col, 1.08);

      // Soft cinematic lens vignette
      vec2 dist = (vUv - 0.5) * 1.414;
      float vig = 1.0 - dot(dist, dist) * uVignette;
      col *= clamp(vig, 0.62, 1.0);

      // Ultra-subtle film grain (eliminates 8-bit gradient banding on sky/fog)
      float grain = (rand(vUv + fract(uTime * 0.17)) - 0.5) * 0.016;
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
