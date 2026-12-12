import * as THREE from 'three';

/**
 * Custom GLSL Roman bath water shader:
 * - Animated dual-direction surface ripples & shimmering Fresnel sunlight highlights
 * - Projected Voronoi caustics tile scrolling across the water surface
 * - Smooth visual transition from crystal-clear Mediterranean turquoise (clarity=1) to murky olive grime (clarity=0)
 * - Dynamic arterial crimson tint propagation when blood enters the pool (bloodLevel 0..1)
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
      uTempNorm: { value: 0.3 }, // 0=cold blue, 1=steaming warm teal
      uSunColor: { value: new THREE.Color(0xfff1d0) },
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
        float w1 = sin(pos.x * 2.6 + uTime * 1.9) * cos(pos.y * 2.3 + uTime * 1.5) * 0.018;
        float w2 = sin(pos.x * 5.2 - uTime * 2.7 + pos.y * 3.8) * 0.008;
        pos.z += w1 + w2;

        float dx = cos(pos.x * 2.6 + uTime * 1.9) * 2.6 * cos(pos.y * 2.3 + uTime * 1.5) * 0.018;
        float dy = -sin(pos.x * 2.6 + uTime * 1.9) * sin(pos.y * 2.3 + uTime * 1.5) * 2.3 * 0.018;
        vec3 localN = normalize(vec3(-dx * 4.5, -dy * 4.5, 1.0));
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
      uniform sampler2D uCaustics;

      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      void main() {
        vec2 uv1 = vWorldPos.xz * 0.24 + vec2(uTime * 0.032, uTime * 0.021);
        vec2 uv2 = vWorldPos.xz * 0.31 - vec2(uTime * 0.025, -uTime * 0.019);
        float c1 = texture2D(uCaustics, uv1).r;
        float c2 = texture2D(uCaustics, uv2).r;
        float caustic = pow(clamp((c1 + c2) * 0.68, 0.0, 1.0), 1.6);

        // Crystal turquoise (cold) -> lush warm emerald-teal (hot)
        vec3 clearCold = vec3(0.11, 0.56, 0.64);
        vec3 clearWarm = vec3(0.16, 0.60, 0.56);
        vec3 clearCol = mix(clearCold, clearWarm, uTempNorm);

        // Murky dirty bathwater
        vec3 murkyCol = vec3(0.28, 0.29, 0.17);
        vec3 baseCol = mix(murkyCol, clearCol, clamp(uClarity, 0.0, 1.0));

        // Blood taint swirls visibly into deep arterial crimson
        vec3 bloodCol = vec3(0.46, 0.04, 0.05);
        float bloodSwirl = clamp(uBlood * (0.85 + 0.3 * sin(vWorldPos.x * 1.8 + uTime * 0.7)), 0.0, 1.0);
        baseCol = mix(baseCol, bloodCol, bloodSwirl);

        // Fresnel + sunlight glints
        vec3 viewDir = normalize(cameraPosition - vWorldPos);
        vec3 n = normalize(vNormal);
        float fresnel = pow(1.0 - max(dot(viewDir, n), 0.0), 3.0);

        vec3 sunDir = normalize(vec3(0.35, 0.88, 0.25));
        vec3 halfV = normalize(sunDir + viewDir);
        float spec = pow(max(dot(n, halfV), 0.0), 72.0) * (0.65 + 0.55 * uClarity);

        // Caustic glow dims when water is murky or bloody
        float causticVis = clamp(uClarity * (1.0 - uBlood * 0.8), 0.05, 1.0);
        vec3 col = baseCol + caustic * uSunColor * 0.34 * causticVis;
        col = mix(col, uSunColor * 0.75, fresnel * 0.36);
        col += uSunColor * spec * 0.9;

        // Clean water is transparent to reveal underwater marble & steps; dirty/bloody water grows opaque!
        float alpha = mix(0.92, 0.66, uClarity);
        alpha = max(alpha, 0.72 + bloodSwirl * 0.25);

        gl_FragColor = vec4(col, clamp(alpha, 0.58, 0.96));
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
      uColor: { value: new THREE.Color(0xffdfa6) },
      uOpacity: { value: 0.14 },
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
        // Soft edge fade using view dot normal so shaft never has hard cylinder edges
        vec3 vDir = normalize(vViewPos);
        float edge = pow(abs(dot(normalize(vNormalView), vDir)), 1.6);
        // Smooth vertical fade at ceiling and floor
        float vFade = smoothstep(0.0, 0.22, vUv.y) * smoothstep(1.0, 0.18, vUv.y);
        // Subtle drifting sunlit dust/steam striations
        float dust = 0.82 + 0.18 * sin(vUv.y * 14.0 - uTime * 0.55 + vUv.x * 6.283);
        float a = edge * vFade * dust * uOpacity;
        gl_FragColor = vec4(uColor, a);
      }
    `,
  });
}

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
 * Visually thickens as chamber heat rises, matching stealth sightline occlusion!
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
      // Warm orange-amber steam tint when lethally overheated!
      if (density > 0.78) {
        mat.color.setRGB(0.98, 0.89, 0.82);
      } else {
        mat.color.setRGB(0.95, 0.93, 0.90);
      }
    }
  }
}
