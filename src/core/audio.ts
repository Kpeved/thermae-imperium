import { RoomId } from '../types';

/**
 * Procedural spatial Web Audio soundscape for Thermae Imperium:
 * - Synthesized marble-hall convolution reverb
 * - Continuous room-weighted ambient layers (aqueduct water, furnace roar, steam hiss, bather murmurs, stealth tension pulse)
 * - Tactile foley SFX (wet marble/brick footsteps, splashes, door bar thunk, dagger strike, coin clink, furnace whoosh, watch horn)
 */
export class SoundEngine {
  private ctx: AudioContext | null = null;
  private masterGain: GainNode | null = null;
  private reverbNode: ConvolverNode | null = null;
  private noiseBuffer: AudioBuffer | null = null;

  private waterGain: GainNode | null = null;
  private furnaceGain: GainNode | null = null;
  private steamGain: GainNode | null = null;
  private crowdGain: GainNode | null = null;
  private tensionGain: GainNode | null = null;
  private tensionOsc: OscillatorNode | null = null;

  private unlocked = false;
  public muted = false;
  private heartbeatTimer = 0;

  public unlock(): void {
    if (this.unlocked) {
      if (this.ctx && this.ctx.state === 'suspended') this.ctx.resume().catch(() => {});
      return;
    }
    try {
      const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      if (!AudioCtx) return;
      this.ctx = new AudioCtx();
      this.masterGain = this.ctx.createGain();
      this.masterGain.gain.value = 0.55;
      this.masterGain.connect(this.ctx.destination);

      this.noiseBuffer = this.createNoiseBuffer(3.0);
      this.reverbNode = this.createMarbleReverb(1.8);
      const reverbWet = this.ctx.createGain();
      reverbWet.gain.value = 0.28;
      this.reverbNode.connect(reverbWet);
      reverbWet.connect(this.masterGain);

      this.initAmbientLoops();
      this.unlocked = true;
    } catch {
      // Headless or restricted audio context fallback
    }
  }

  public setMuted(m: boolean): void {
    this.muted = m;
    if (this.masterGain && this.ctx) {
      this.masterGain.gain.setTargetAtTime(m ? 0.0 : 0.55, this.ctx.currentTime, 0.08);
    }
  }

  private createNoiseBuffer(seconds: number): AudioBuffer {
    const ctx = this.ctx!;
    const len = Math.floor(ctx.sampleRate * seconds);
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < len; i++) {
      const white = Math.random() * 2 - 1;
      // Soft pink-ish blend
      last = (last + 0.04 * white) / 1.04;
      data[i] = white * 0.45 + last * 2.2;
    }
    return buf;
  }

  private createMarbleReverb(duration: number): ConvolverNode {
    const ctx = this.ctx!;
    const len = Math.floor(ctx.sampleRate * duration);
    const ir = ctx.createBuffer(2, len, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch++) {
      const d = ir.getChannelData(ch);
      for (let i = 0; i < len; i++) {
        const t = i / len;
        d[i] = (Math.random() * 2 - 1) * Math.pow(1 - t, 2.4) * 0.5;
      }
    }
    const conv = ctx.createConvolver();
    conv.buffer = ir;
    return conv;
  }

  private makeLoopFilter(freq: number, q: number, type: BiquadFilterType): GainNode {
    const ctx = this.ctx!;
    const src = ctx.createBufferSource();
    src.buffer = this.noiseBuffer;
    src.loop = true;
    const filter = ctx.createBiquadFilter();
    filter.type = type;
    filter.frequency.value = freq;
    filter.Q.value = q;
    const gain = ctx.createGain();
    gain.gain.value = 0.0001;
    src.connect(filter);
    filter.connect(gain);
    gain.connect(this.masterGain!);
    if (this.reverbNode) gain.connect(this.reverbNode);
    src.start();
    return gain;
  }

  private initAmbientLoops(): void {
    const ctx = this.ctx!;
    // Rushing aqueduct water (bandpass ~820Hz)
    this.waterGain = this.makeLoopFilter(820, 0.9, 'bandpass');
    // Roaring furnace low rumble (lowpass ~150Hz)
    this.furnaceGain = this.makeLoopFilter(155, 0.8, 'lowpass');
    // Hissing steam (highpass ~2600Hz)
    this.steamGain = this.makeLoopFilter(2600, 0.7, 'bandpass');
    // Soft distant crowd murmur (bandpass ~420Hz)
    this.crowdGain = this.makeLoopFilter(420, 2.1, 'bandpass');

    // Low Roman cello stealth drone
    this.tensionOsc = ctx.createOscillator();
    this.tensionOsc.type = 'sawtooth';
    this.tensionOsc.frequency.value = 55;
    const tFilt = ctx.createBiquadFilter();
    tFilt.type = 'lowpass';
    tFilt.frequency.value = 180;
    this.tensionGain = ctx.createGain();
    this.tensionGain.gain.value = 0.0001;
    this.tensionOsc.connect(tFilt);
    tFilt.connect(this.tensionGain);
    this.tensionGain.connect(this.masterGain!);
    this.tensionOsc.start();
  }

  public updateAmbience(
    dt: number,
    room: RoomId,
    furnaceHeat: number,
    caldariumSteam: number,
    guestCount: number,
    tension: number // 0..1 (dragging body, watch inspection, witness suspicion)
  ): void {
    if (!this.unlocked || !this.ctx || this.muted) return;
    const now = this.ctx.currentTime;

    const waterLevels: Record<RoomId, number> = {
      sacred_spring: 0.22,
      frigidarium: 0.17,
      atrium: 0.15,
      tepidarium: 0.10,
      east_womens: 0.09,
      caldarium: 0.08,
      south_gym: 0.05,
      temple_precinct: 0.04,
      north_plaza: 0.03,
      praefurnium: 0.02,
      tunnel: 0.02,
    };
    const furnaceLevels: Record<RoomId, number> = {
      praefurnium: 0.36,
      tunnel: 0.14,
      caldarium: 0.11,
      east_womens: 0.10,
      atrium: 0.015,
      sacred_spring: 0.015,
      temple_precinct: 0.015,
      south_gym: 0.015,
      frigidarium: 0.015,
      tepidarium: 0.015,
      north_plaza: 0.008,
    };
    const steamLevels: Record<RoomId, number> = {
      sacred_spring: 0.14,
      caldarium: 0.22,
      east_womens: 0.17,
      atrium: 0.045,
      tepidarium: 0.04,
      south_gym: 0.012,
      frigidarium: 0.008,
      temple_precinct: 0.008,
      praefurnium: 0.008,
      tunnel: 0.008,
      north_plaza: 0.006,
    };

    const waterTarget = waterLevels[room];
    const furnaceTarget = furnaceLevels[room] * (0.25 + furnaceHeat * 0.95);
    const steamTarget =
      room === 'sacred_spring'
        ? steamLevels.sacred_spring
        : steamLevels[room] * Math.max(0.15, caldariumSteam);
    const crowdTarget =
      room === 'praefurnium' || room === 'tunnel'
        ? 0.01
        : room === 'north_plaza'
          ? Math.min(0.15, guestCount * 0.024)
          : room === 'south_gym'
            ? Math.min(0.13, guestCount * 0.022)
            : Math.min(0.14, guestCount * 0.022);
    const tensionTarget = tension * 0.13;

    this.waterGain?.gain.setTargetAtTime(waterTarget, now, 0.3);
    this.furnaceGain?.gain.setTargetAtTime(furnaceTarget, now, 0.3);
    this.steamGain?.gain.setTargetAtTime(steamTarget, now, 0.3);
    this.crowdGain?.gain.setTargetAtTime(crowdTarget, now, 0.4);
    this.tensionGain?.gain.setTargetAtTime(tensionTarget, now, 0.25);

    if (tension > 0.35) {
      this.heartbeatTimer -= dt;
      if (this.heartbeatTimer <= 0) {
        this.heartbeatTimer = Math.max(0.45, 1.05 - tension * 0.55);
        this.playHeartbeat(tension * 0.45);
      }
    }
  }

  private playHeartbeat(vol: number): void {
    if (!this.ctx || !this.masterGain) return;
    const now = this.ctx.currentTime;
    for (const offset of [0, 0.16]) {
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(offset === 0 ? 58 : 48, now + offset);
      osc.frequency.exponentialRampToValueAtTime(28, now + offset + 0.14);
      g.gain.setValueAtTime(0.001, now + offset);
      g.gain.linearRampToValueAtTime(vol, now + offset + 0.02);
      g.gain.exponentialRampToValueAtTime(0.001, now + offset + 0.16);
      osc.connect(g);
      g.connect(this.masterGain);
      osc.start(now + offset);
      osc.stop(now + offset + 0.18);
    }
  }

  public playFootstep(surface: 'marble' | 'water' | 'brick', crouch: boolean): void {
    if (!this.unlocked || !this.ctx || !this.masterGain || !this.noiseBuffer || this.muted) return;
    const now = this.ctx.currentTime;
    const vol = crouch ? 0.06 : 0.16;

    const src = this.ctx.createBufferSource();
    src.buffer = this.noiseBuffer;
    const filt = this.ctx.createBiquadFilter();
    filt.type = 'bandpass';
    filt.frequency.value = surface === 'water' ? 980 : surface === 'marble' ? 1450 : 520;
    filt.Q.value = surface === 'water' ? 0.9 : 2.2;

    const g = this.ctx.createGain();
    g.gain.setValueAtTime(vol, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + (surface === 'water' ? 0.22 : 0.09));

    src.connect(filt);
    filt.connect(g);
    g.connect(this.masterGain);
    if (surface === 'marble' && this.reverbNode) g.connect(this.reverbNode);
    src.start(now, Math.random() * 2.0, 0.24);
  }

  public playTone(
    freq: number,
    endFreq: number,
    duration: number,
    type: OscillatorType = 'triangle',
    vol = 0.2,
    useReverb = true
  ): void {
    if (!this.unlocked || !this.ctx || !this.masterGain || this.muted) return;
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    osc.frequency.exponentialRampToValueAtTime(Math.max(20, endFreq), now + duration);
    g.gain.setValueAtTime(0.001, now);
    g.gain.linearRampToValueAtTime(vol, now + 0.015);
    g.gain.exponentialRampToValueAtTime(0.001, now + duration);
    osc.connect(g);
    g.connect(this.masterGain);
    if (useReverb && this.reverbNode) g.connect(this.reverbNode);
    osc.start(now);
    osc.stop(now + duration + 0.02);
  }

  public playNoiseBurst(freq: number, duration: number, vol = 0.22, filterType: BiquadFilterType = 'bandpass'): void {
    if (!this.unlocked || !this.ctx || !this.masterGain || !this.noiseBuffer || this.muted) return;
    const now = this.ctx.currentTime;
    const src = this.ctx.createBufferSource();
    src.buffer = this.noiseBuffer;
    const filt = this.ctx.createBiquadFilter();
    filt.type = filterType;
    filt.frequency.value = freq;
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(vol, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + duration);
    src.connect(filt);
    filt.connect(g);
    g.connect(this.masterGain);
    if (this.reverbNode) g.connect(this.reverbNode);
    src.start(now, Math.random() * 1.5, duration + 0.05);
  }

  public playCoin(): void {
    this.playTone(1760, 2140, 0.16, 'sine', 0.14);
    setTimeout(() => this.playTone(2340, 2680, 0.22, 'sine', 0.12), 65);
  }

  public playSkillUp(): void {
    this.playTone(440, 440, 0.22, 'triangle', 0.16);
    setTimeout(() => this.playTone(554, 554, 0.24, 'triangle', 0.16), 110);
    setTimeout(() => this.playTone(659, 660, 0.45, 'triangle', 0.2), 220);
  }

  public playDoor(heavy = false): void {
    this.playTone(heavy ? 115 : 180, heavy ? 62 : 110, 0.24, 'sawtooth', 0.16);
    this.playNoiseBurst(380, 0.22, 0.14, 'lowpass');
  }

  public playBarLatch(): void {
    this.playTone(130, 58, 0.18, 'square', 0.2);
    this.playNoiseBurst(720, 0.12, 0.22, 'bandpass');
  }

  public playStab(): void {
    this.playNoiseBurst(2400, 0.14, 0.28, 'highpass');
    this.playTone(185, 52, 0.22, 'sawtooth', 0.26, false);
  }

  public playDrownBubble(): void {
    this.playTone(260 + Math.random() * 140, 520 + Math.random() * 180, 0.14, 'sine', 0.15);
    this.playNoiseBurst(680, 0.18, 0.15);
  }

  public playFurnaceWhoosh(): void {
    this.playNoiseBurst(240, 0.85, 0.36, 'lowpass');
    this.playTone(95, 42, 0.65, 'sawtooth', 0.22);
  }

  public playScrubStroke(): void {
    this.playNoiseBurst(1600 + Math.random() * 500, 0.12, 0.13);
  }

  public playWatchHorn(): void {
    this.playTone(220, 215, 0.7, 'sawtooth', 0.24);
    setTimeout(() => this.playTone(293, 286, 0.9, 'sawtooth', 0.26), 340);
  }

  public playWitnessScream(): void {
    this.playTone(620, 920, 0.26, 'sawtooth', 0.2);
    setTimeout(() => this.playTone(860, 440, 0.34, 'sawtooth', 0.18), 160);
  }

  public playPoisonPour(): void {
    this.playTone(540, 740, 0.2, 'sine', 0.12);
    this.playNoiseBurst(1900, 0.16, 0.08);
  }

  public playMalletHit(): void {
    this.playTone(210, 88, 0.12, 'triangle', 0.22);
    this.playNoiseBurst(1100, 0.08, 0.18);
  }
}
