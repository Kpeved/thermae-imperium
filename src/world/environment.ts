import * as THREE from 'three';

/**
 * Generates a rich HDR-range PMREM Image-Based Lighting (IBL) environment map representing
 * a sunlit Mediterranean Roman bathhouse courtyard:
 * - Blazing warm Mediterranean sun disc + soft circumsolar halo
 * - Deep azure sky dome overhead (gives crisp cool sky speculars on wet marble & bronze)
 * - Warm travertine & Pompeian terracotta bounce walls around the horizon
 * - Subtle turquoise impluvium reflection from below
 *
 * This single upgrade gives every PBR metal, wet marble slab, water surface, and human eye
 * realistic 2026-era environment reflections instead of flat matte shading!
 */
export function buildMediterraneanIBL(renderer: THREE.WebGLRenderer): THREE.Texture {
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();

  const envScene = new THREE.Scene();

  // Procedural sky-to-terracotta-to-pool HDR bounce dome
  const domeGeo = new THREE.SphereGeometry(30, 32, 20);
  const domeMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    uniforms: {
      uSunDir: { value: new THREE.Vector3(0.42, 0.78, 0.46).normalize() },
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

      void main() {
        vec3 d = normalize(vDir);
        float y = d.y;

        // Upper hemisphere: deep Mediterranean azure zenith -> warm sunlit horizon gold
        vec3 zenith = vec3(0.28, 0.56, 0.92);
        vec3 horizon = vec3(1.18, 0.98, 0.74);
        vec3 skyCol = mix(horizon, zenith, pow(max(y, 0.0), 0.52));

        // Lower hemisphere: warm sunlit travertine & terracotta walls -> turquoise water floor bounce
        vec3 wallBounce = vec3(0.76, 0.56, 0.38);
        vec3 poolBounce = vec3(0.18, 0.42, 0.46);
        vec3 groundCol = mix(wallBounce, poolBounce, pow(max(-y, 0.0), 0.7));

        vec3 col = y >= 0.0 ? skyCol : mix(horizon * 0.85, groundCol, smoothstep(0.0, -0.35, y));

        // High-dynamic-range Mediterranean sun disc & aureole (drives crisp specular glints!)
        float sunDot = max(dot(d, uSunDir), 0.0);
        col += vec3(1.0, 0.86, 0.62) * pow(sunDot, 12.0) * 1.4;
        col += vec3(1.0, 0.95, 0.82) * pow(sunDot, 220.0) * 12.0;

        // Warm interior brazier/oil-lamp specular accents around horizon
        float lampAz = pow(max(0.0, sin(atan(d.z, d.x) * 4.0)), 8.0) * exp(-abs(y + 0.08) * 9.0);
        col += vec3(1.8, 0.92, 0.36) * lampAz;

        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  envScene.add(new THREE.Mesh(domeGeo, domeMat));

  // Add bright sunlit architectural clerestory bounce cards for realistic crisp reflections on marble/metal
  const cardMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 1.9, 1.45) });
  const topCard = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), cardMat);
  topCard.position.set(0, 14, 2);
  topCard.rotation.x = Math.PI / 2;
  envScene.add(topCard);

  const warmWallMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.05, 0.65, 0.42) });
  for (let i = 0; i < 4; i++) {
    const a = (i * Math.PI) / 2 + 0.4;
    const panel = new THREE.Mesh(new THREE.PlaneGeometry(10, 6), warmWallMat);
    panel.position.set(Math.cos(a) * 15, 2, Math.sin(a) * 15);
    panel.lookAt(0, 2, 0);
    envScene.add(panel);
  }

  const rt = pmrem.fromScene(envScene, 0.035);
  pmrem.dispose();
  domeGeo.dispose();
  domeMat.dispose();
  cardMat.dispose();
  warmWallMat.dispose();
  return rt.texture;
}

/**
 * Atmospheric Rayleigh + Mie Mediterranean sky dome with softly drifting sunlit clouds,
 * visibly shifting color from golden Dawn -> radiant Imperial Noon -> crimson Dusk
 * overhead through the open Atrium compluvium skylight!
 */
export class MediterraneanSkyDome {
  public mesh: THREE.Mesh;
  public material: THREE.ShaderMaterial;

  constructor() {
    const geo = new THREE.SphereGeometry(85, 32, 20);
    this.material = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      depthWrite: false,
      uniforms: {
        uTime: { value: 0 },
        uSunDir: { value: new THREE.Vector3(0.35, 0.8, 0.4).normalize() },
        uZenithColor: { value: new THREE.Color(0x2869b8) },
        uHorizonColor: { value: new THREE.Color(0xf0d6a8) },
        uSunColor: { value: new THREE.Color(0xfff1cc) },
      },
      vertexShader: /* glsl */ `
        varying vec3 vDir;
        void main() {
          vDir = normalize(position);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: /* glsl */ `
        uniform float uTime;
        uniform vec3 uSunDir;
        uniform vec3 uZenithColor;
        uniform vec3 uHorizonColor;
        uniform vec3 uSunColor;
        varying vec3 vDir;

        float hash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }

        float noise(vec2 p) {
          vec2 i = floor(p);
          vec2 f = fract(p);
          vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(
            mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
            mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
            u.y
          );
        }

        float fbm(vec2 p) {
          float v = 0.0;
          float a = 0.5;
          for (int i = 0; i < 4; i++) {
            v += a * noise(p);
            p = p * 2.04 + vec2(13.1, 7.7);
            a *= 0.5;
          }
          return v;
        }

        void main() {
          vec3 d = normalize(vDir);
          float h = clamp(d.y, 0.0, 1.0);
          vec3 sky = mix(uHorizonColor, uZenithColor, pow(h, 0.48));

          // Mie solar aureole & sun disc
          float sunDot = max(dot(d, normalize(uSunDir)), 0.0);
          sky += uSunColor * pow(sunDot, 9.0) * 0.45;
          sky += uSunColor * pow(sunDot, 160.0) * 2.4;

          // Soft drifting Mediterranean cumulus clouds overhead
          if (d.y > 0.08) {
            vec2 cloudUv = d.xz / (d.y + 0.25) * 1.45 + vec2(uTime * 0.012, uTime * 0.006);
            float c = fbm(cloudUv);
            float mask = smoothstep(0.48, 0.78, c) * smoothstep(0.08, 0.35, d.y);
            vec3 cloudCol = mix(vec3(0.95, 0.92, 0.88), uSunColor * 1.15, pow(sunDot, 2.5) * 0.75);
            sky = mix(sky, cloudCol, mask * 0.65);
          }

          gl_FragColor = vec4(sky, 1.0);
        }
      `,
    });
    this.mesh = new THREE.Mesh(geo, this.material);
  }

  public update(time: number, sunPos: THREE.Vector3, sunArc: number): void {
    this.material.uniforms.uTime.value = time;
    this.material.uniforms.uSunDir.value.copy(sunPos).normalize();

    if (sunArc < 0.25) {
      this.material.uniforms.uZenithColor.value.setRGB(0.24, 0.46, 0.78);
      this.material.uniforms.uHorizonColor.value.setRGB(0.96, 0.74, 0.52);
      this.material.uniforms.uSunColor.value.setRGB(1.0, 0.86, 0.64);
    } else if (sunArc < 0.72) {
      this.material.uniforms.uZenithColor.value.setRGB(0.16, 0.44, 0.82);
      this.material.uniforms.uHorizonColor.value.setRGB(0.88, 0.86, 0.78);
      this.material.uniforms.uSunColor.value.setRGB(1.0, 0.96, 0.84);
    } else {
      const t = Math.min(1, (sunArc - 0.72) / 0.28);
      this.material.uniforms.uZenithColor.value.setRGB(0.14 - t * 0.09, 0.22 - t * 0.14, 0.46 - t * 0.22);
      this.material.uniforms.uHorizonColor.value.setRGB(0.95 - t * 0.35, 0.48 - t * 0.24, 0.30 - t * 0.16);
      this.material.uniforms.uSunColor.value.setRGB(1.0, 0.58 - t * 0.2, 0.32 - t * 0.12);
    }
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
      // Distribute across Atrium compluvium, Frigidarium, Tepidarium, Caldarium
      const region = i % 4;
      let bx = 0;
      let by = 0.8 + Math.random() * 4.2;
      let bz = 0;
      if (region === 0 || region === 1) {
        bx = (Math.random() - 0.5) * 9.0;
        bz = -1.5 + Math.random() * 9.5;
      } else if (region === 2) {
        bx = -18 + Math.random() * 7;
        bz = (Math.random() - 0.5) * 6;
      } else {
        bx = 11 + Math.random() * 7;
        bz = (Math.random() - 0.5) * 6;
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
