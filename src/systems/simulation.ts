import {
  ContractData,
  DayPhase,
  GraphicsQuality,
  SaveSnapshot,
  ServusOrder,
  SkillProgress,
  skillLevel,
  UpgradeState,
} from '../types';
import { BathhouseWorld } from '../world/bathhouse';
import { RomanNpc } from './npcs';

export interface UpgradeDef {
  key: keyof UpgradeState;
  title: string;
  desc: string;
  maxTier: number;
  costs: number[];
}

export const UPGRADE_CATALOG: UpgradeDef[] = [
  {
    key: 'aqueductFilter',
    title: 'Bronze Aqueduct Filters',
    desc: 'Fine perforated bronze screens slow sediment buildup in all pools and flush murky or bloodied water faster.',
    maxTier: 3,
    costs: [85, 165, 270],
  },
  {
    key: 'furnaceBellows',
    title: 'Hypocaust Draft Bellows',
    desc: 'Twin leather bellows extend oak firewood burn time and push the Caldarium to scorching heat rapidly.',
    maxTier: 3,
    costs: [95, 180, 290],
  },
  {
    key: 'oilAlcoves',
    title: 'Imperial Oil & Strigil Alcoves',
    desc: 'Imported Campanian olive oils and carved marble basins boost grooming tips and VIP satisfaction.',
    maxTier: 2,
    costs: [115, 220],
  },
  {
    key: 'latchReinforce',
    title: 'Reinforced Iron Door Brackets',
    desc: 'Oiled iron brackets let you bar or unbar the Caldarium door swiftly and silently.',
    maxTier: 1,
    costs: [120],
  },
  {
    key: 'servusCount',
    title: 'Hire Servus Attendant',
    desc: 'Recruit an autonomous bathhouse helper who cleans and restocks whichever wing you order them to tend (remember: they are honest witnesses!).',
    maxTier: 2,
    costs: [130, 250],
  },
];

export interface DayTally {
  entryFees: number;
  tips: number;
  lootDenarii: number;
  contractPayout: number;
  bribesPaid: number;
  guestsServed: number;
  killsToday: number;
  bodiesBurned: number;
  watchVisits: number;
}

export class BathhouseSimulation {
  public day = 1;
  public phase: DayPhase = 'dawn';
  public phaseElapsed = 0;
  public openDuration = 210; // 3.5 minutes of live Roman Open Hours
  public duskDuration = 55;

  public denarii = 120;
  public reputation = 55;
  public hemlockDoses = 2;

  public skills: SkillProgress = { craft: 0, hospitality: 0, subterfuge: 0 };
  public upgrades: UpgradeState = {
    aqueductFilter: 0,
    furnaceBellows: 0,
    oilAlcoves: 0,
    latchReinforce: 0,
    servusCount: 0,
  };
  public servusOrders: ServusOrder[] = ['atrium', 'tepidarium'];
  public graphicsQuality: GraphicsQuality = 'high';

  // Furnace state
  public furnaceFuel = 18; // Day 1 Dawn starts low so player lights/stokes it!
  public furnaceHeat = 0.25; // 0..1 normalized heat output
  public bellowsBoost = 0; // temporary surge from rhythmic KCD pumping

  // Mission 1 & 2 story flags
  public spokeToGaiusToday = false;
  public stokedFurnaceToday = false;
  public flushedImpluviumToday = false;
  public stockedLinensToday = false;
  public crassusOutcome: SaveSnapshot['crassusOutcome'] = 'pending';
  public crassusSpawnedToday = false;

  // Contracts & Watch state
  public activeContract: ContractData | null = null;
  public watchActive = false;
  public watchTimer = 0;
  public watchSuspicion = 0; // Accumulates from unexplained deaths / missing patrons
  public totalKills = 0;
  public totalCleanKills = 0;
  public totalGuestsServed = 0;

  public tally: DayTally = this.emptyTally();

  public onSkillLevelUp?: (skill: keyof SkillProgress, newLevel: number) => void;
  public onPhaseChanged?: (phase: DayPhase) => void;
  public onToast?: (msg: string, tone?: 'normal' | 'warn' | 'danger' | 'skill') => void;

  public emptyTally(): DayTally {
    return {
      entryFees: 0,
      tips: 0,
      lootDenarii: 0,
      contractPayout: 0,
      bribesPaid: 0,
      guestsServed: 0,
      killsToday: 0,
      bodiesBurned: 0,
      watchVisits: 0,
    };
  }

  public applySave(snap: SaveSnapshot): void {
    this.day = snap.day;
    this.denarii = snap.denarii;
    this.reputation = snap.reputation;
    this.hemlockDoses = snap.hemlockDoses;
    this.skills = { ...snap.skills };
    this.upgrades = { ...snap.upgrades };
    this.crassusOutcome = snap.crassusOutcome;
    this.totalKills = snap.totalKills;
    this.totalCleanKills = snap.totalCleanKills;
    this.totalGuestsServed = snap.totalGuestsServed;
    this.activeContract = snap.activeContract;
    this.servusOrders = [...snap.servusOrders];
    this.graphicsQuality = snap.graphicsQuality;
  }

  public toSaveSnapshot(): SaveSnapshot {
    return {
      version: 1,
      day: this.day,
      denarii: Math.round(this.denarii),
      reputation: Math.round(this.reputation),
      hemlockDoses: this.hemlockDoses,
      skills: { ...this.skills },
      upgrades: { ...this.upgrades },
      crassusOutcome: this.crassusOutcome,
      totalKills: this.totalKills,
      totalCleanKills: this.totalCleanKills,
      totalGuestsServed: this.totalGuestsServed,
      activeContract: this.activeContract ? { ...this.activeContract } : null,
      servusOrders: [...this.servusOrders],
      graphicsQuality: this.graphicsQuality,
    };
  }

  public grantSkillXp(skill: keyof SkillProgress, amount: number): void {
    const prev = skillLevel(this.skills[skill]);
    this.skills[skill] = Math.min(2000, this.skills[skill] + amount);
    const next = skillLevel(this.skills[skill]);
    if (next > prev) {
      this.onSkillLevelUp?.(skill, next);
    }
  }

  public get craftLevel(): number {
    return skillLevel(this.skills.craft);
  }
  public get hospitalityLevel(): number {
    return skillLevel(this.skills.hospitality);
  }
  public get subterfugeLevel(): number {
    return skillLevel(this.skills.subterfuge);
  }

  public startDawn(dayNumber: number, world: BathhouseWorld): void {
    this.day = dayNumber;
    this.phase = 'dawn';
    this.phaseElapsed = 0;
    this.tally = this.emptyTally();
    this.spokeToGaiusToday = false;
    this.stokedFurnaceToday = dayNumber > 1;
    this.flushedImpluviumToday = dayNumber > 1;
    this.stockedLinensToday = dayNumber > 1;
    this.crassusSpawnedToday = false;
    this.watchActive = false;
    this.watchTimer = 0;
    this.watchSuspicion = 0;

    // Reset daily fixtures cleanly
    world.clearAllBloodStains();
    world.setDoorBarred('door_caldarium', false);
    world.setDoorBarred('door_womens_caldarium', false);
    world.damperClosed = false;
    world.damperBroken = false;
    for (const alc of world.oilAlcoves) {
      alc.state.poisoned = false;
    }
    for (const c of world.cubbies) {
      c.state.ownerNpcId = null;
      c.state.hasLoot = false;
      c.state.looted = false;
      if (c.purseNode) c.purseNode.visible = false;
    }

    if (dayNumber === 1) {
      this.furnaceFuel = 14;
      this.furnaceHeat = 0.2;
      world.cleanLinenStock = 1;
      const imp = world.pools.get('impluvium');
      if (imp) {
        imp.state.clarity = 48;
        imp.state.valveOpen = false;
        imp.state.bloodLevel = 0;
      }
      this.activeContract = null;
    } else {
      this.furnaceFuel = 48;
      this.furnaceHeat = 0.55;
      world.cleanLinenStock = 3;
      for (const p of world.pools.values()) {
        p.state.clarity = Math.max(76, p.state.clarity);
        p.state.bloodLevel = 0;
        p.state.valveOpen = true;
        p.state.valveBroken = false;
      }
      this.generateDailyContract();
    }
    world.syncLinenVisuals();
    if (world.contractScrollMesh) {
      world.contractScrollMesh.visible = this.activeContract !== null;
    }
  }

  private generateDailyContract(): void {
    if (this.day === 2 && this.crassusOutcome === 'pending') {
      this.activeContract = {
        id: 'contract_crassus',
        dayIssued: 2,
        title: 'The Silencing of Senator Crassus',
        targetName: 'Senator Marcus Crassus',
        targetRole: 'senator',
        preferredMethod: 'overheat',
        methodLabel: 'Caldarium Overheat Accident (or Hemlock)',
        rewardDenarii: 320,
        bonusDenarii: 150,
        accepted: false,
        completed: false,
        bonusEarned: false,
        description:
          'A rival patrician faction left crimson wax in your furnace room: eliminate Senator Crassus during his inspection and burn every trace. Bonus if it looks like heatstroke or poison.',
      };
      return;
    }

    const targets: Array<{
      name: string;
      role: 'merchant' | 'plebeian';
      method: ContractData['preferredMethod'];
      methodLabel: string;
      reward: number;
      bonus: number;
      title: string;
    }> = [
      {
        name: 'Cassius Longinus (Wine Trader)',
        role: 'merchant',
        method: 'poison',
        methodLabel: 'Tainted Tepidarium Bath Oil',
        reward: 240,
        bonus: 110,
        title: 'Bitter Vintage',
      },
      {
        name: 'Aulus Vettius (Silk Merchant)',
        role: 'merchant',
        method: 'drown',
        methodLabel: 'Silent Deep-Pool Drowning',
        reward: 260,
        bonus: 120,
        title: 'Weighted Silk',
      },
      {
        name: 'Numerius Popidius (Olive Magnate)',
        role: 'merchant',
        method: 'overheat',
        methodLabel: 'Caldarium Heatstroke Trap',
        reward: 275,
        bonus: 130,
        title: 'Scorched Press',
      },
      {
        name: 'Flavius Sabinus (Spice Importer)',
        role: 'merchant',
        method: 'blade',
        methodLabel: 'Quiet Pugio Strike + Incineration',
        reward: 250,
        bonus: 100,
        title: 'Debt to the Aventine',
      },
    ];
    const pick = targets[(this.day - 3 + targets.length) % targets.length];
    this.activeContract = {
      id: `contract_day_${this.day}`,
      dayIssued: this.day,
      title: pick.title,
      targetName: pick.name,
      targetRole: pick.role,
      preferredMethod: pick.method,
      methodLabel: pick.methodLabel,
      rewardDenarii: pick.reward,
      bonusDenarii: pick.bonus,
      accepted: false,
      completed: false,
      bonusEarned: false,
      description: `An anonymous Roman broker demands the quiet disappearance of ${pick.name}. Dispose of the body in the furnace and avoid City Watch arrest.`,
    };
  }

  public advanceToOpenHours(): void {
    if (this.phase !== 'dawn') return;
    this.phase = 'open';
    this.phaseElapsed = 0;
    this.onPhaseChanged?.('open');
  }

  public advanceToDusk(): void {
    if (this.phase !== 'open') return;
    this.phase = 'dusk';
    this.phaseElapsed = 0;
    this.onPhaseChanged?.('dusk');
  }

  public stokeFurnace(): void {
    const fuelGain = 36 + (this.craftLevel - 1) * 3;
    this.furnaceFuel = Math.min(100, this.furnaceFuel + fuelGain);
    this.stokedFurnaceToday = true;
    this.grantSkillXp('craft', 18);
  }

  public pumpBellows(quality: number): void {
    const mult = 1 + this.upgrades.furnaceBellows * 0.25 + (this.craftLevel - 1) * 0.06;
    this.bellowsBoost = Math.min(0.6, this.bellowsBoost + (0.24 + quality * 0.16) * mult);
    this.furnaceFuel = Math.min(100, this.furnaceFuel + 4);
    this.grantSkillXp('craft', Math.round(12 + quality * 10));
  }

  public purchaseUpgrade(key: keyof UpgradeState): boolean {
    const def = UPGRADE_CATALOG.find((u) => u.key === key);
    if (!def) return false;
    const cur = this.upgrades[key];
    if (cur >= def.maxTier) return false;
    const cost = def.costs[cur];
    if (this.denarii < cost) return false;
    this.denarii -= cost;
    this.upgrades[key] = cur + 1;
    this.reputation = Math.min(100, this.reputation + 4);
    return true;
  }

  public getFormattedClock(): string {
    let totalMinutes = 6 * 60 + 30;
    if (this.phase === 'dawn') {
      totalMinutes = 6 * 60 + 30 + Math.min(90, Math.floor(this.phaseElapsed * 0.6));
    } else if (this.phase === 'open') {
      const frac = Math.min(1, this.phaseElapsed / this.openDuration);
      totalMinutes = 8 * 60 + Math.floor(frac * 10 * 60); // 08:00 -> 18:00
    } else {
      const frac = Math.min(1, this.phaseElapsed / this.duskDuration);
      totalMinutes = 18 * 60 + Math.floor(frac * 2 * 60); // 18:00 -> 20:00
    }
    const hh = Math.floor(totalMinutes / 60);
    const mm = totalMinutes % 60;
    return `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`;
  }

  public getDayProgress(): number {
    if (this.phase === 'dawn') return 0.05;
    if (this.phase === 'dusk') return 0.96;
    return Math.min(1, this.phaseElapsed / this.openDuration);
  }

  public getMissionObjective(): { title: string; step: string } {
    if (this.watchActive) {
      return {
        title: 'CITY WATCH INSPECTION',
        step: `Hide bodies, scrub blood, vent Caldarium, or bribe/bluff the Watch (${Math.ceil(this.watchTimer)}s left)`,
      };
    }

    if (this.day === 1) {
      if (!this.spokeToGaiusToday) {
        return { title: 'MISSION I · AQUAE SULIS OPENING', step: 'Speak with Gaius on the Great Bath North Dais' };
      }
      if (!this.flushedImpluviumToday) {
        return { title: 'MISSION I · AQUAE SULIS OPENING', step: 'Turn the Great Bath Thermal Sluice Valve (NW corner) to clarify the water' };
      }
      if (!this.stokedFurnaceToday) {
        return {
          title: 'MISSION I · AQUAE SULIS OPENING',
          step: 'Descend a service door to the Dual Hypocausts and feed firewood into the furnace',
        };
      }
      if (this.phase === 'dawn') {
        return {
          title: 'MISSION I · AQUAE SULIS OPENING',
          step: 'Stock linens if needed, then click "Open the Gates" (top-right) or speak to Gaius',
        };
      }
      if (this.phase === 'open') {
        return {
          title: 'MISSION I · AQUAE SULIS OPENING',
          step: "Tend the Great Bath, Men's & Women's Suites, Outdoor Gym, heat & grooming to earn Denarii",
        };
      }
      return { title: 'DUSK CLOSING', step: 'Finish cleanup or close the evening ledger when ready' };
    }

    if (this.day === 2 && this.crassusOutcome === 'pending') {
      if (this.phase === 'dawn') {
        return {
          title: 'MISSION II · SENATORIAL INSPECTION',
          step: 'Prep Aquae Sulis for Senator Crassus — or inspect the wax contract downstairs in the West Hypocaust',
        };
      }
      return {
        title: 'MISSION II · SENATORIAL INSPECTION',
        step: 'Win Senator Crassus with flawless service — OR eliminate him quietly and incinerate every trace',
      };
    }

    if (this.activeContract && this.activeContract.accepted && !this.activeContract.completed) {
      return {
        title: `DAY ${this.day} · ${this.activeContract.title.toUpperCase()}`,
        step: `Eliminate ${this.activeContract.targetName} (${this.activeContract.methodLabel}) & burn remains`,
      };
    }

    return {
      title: `DAY ${this.day} · AQUAE SULIS`,
      step:
        this.phase === 'dawn'
          ? 'Inspect the West Hypocaust wax contract, buy upgrades via Tab, or open the Precinct Archway'
          : this.phase === 'open'
            ? 'Run the Bath Roman Baths honestly, or stalk targets through the steam and Great Drain'
            : 'Clean remaining evidence before closing the Dusk Ledger',
    };
  }

  public update(dt: number, world: BathhouseWorld, npcs: RomanNpc[]): { duskFinished: boolean } {
    this.phaseElapsed += dt;

    // 1. Furnace fuel & heat propagation
    const burnRate = Math.max(0.28, 0.72 - this.upgrades.furnaceBellows * 0.14 - (this.craftLevel - 1) * 0.03);
    this.furnaceFuel = Math.max(0, this.furnaceFuel - burnRate * dt);
    this.bellowsBoost = Math.max(0, this.bellowsBoost - dt * 0.055);

    const targetHeat = Math.min(1.0, (this.furnaceFuel / 100) * 0.85 + this.bellowsBoost);
    this.furnaceHeat += (targetHeat - this.furnaceHeat) * Math.min(1, dt * 0.8);

    // 2. Room Temperatures & Steam Density across Aquae Sulis (Men's & Women's Caldarium Damper + Door Bar traps!)
    const caldDoor = world.doors.get('door_caldarium');
    const doorSealed = caldDoor ? !caldDoor.open || caldDoor.barred : false;

    // Open damper -> pleasant 40..47°C; CLOSED damper + strong fire -> lethal 60..72°C!!
    const caldTargetTemp = world.damperClosed
      ? 34 + this.furnaceHeat * 36 + (doorSealed ? 6 : -4)
      : 26 + this.furnaceHeat * 22 + (doorSealed ? 2 : -3);
    const caldC = world.climates.caldarium;
    caldC.temperature += (caldTargetTemp - caldC.temperature) * Math.min(1, dt * (world.damperClosed ? 0.35 : 0.48));
    caldC.steamDensity = Math.min(1.0, Math.max(0.12, (caldC.temperature - 28) / 34));

    // Women's East Heated Suite driven by furnaceHeat & door_womens_caldarium!
    if (world.climates.east_womens) {
      const womensDoor = world.doors.get('door_womens_caldarium');
      const womensDoorSealed = womensDoor ? !womensDoor.open || womensDoor.barred : false;
      const womensTargetTemp =
        world.damperClosed && womensDoorSealed
          ? 34 + this.furnaceHeat * 35 + 6
          : 26 + this.furnaceHeat * 21 + (womensDoorSealed ? 2 : -2);
      const ewC = world.climates.east_womens;
      ewC.temperature += (womensTargetTemp - ewC.temperature) * Math.min(1, dt * (world.damperClosed && womensDoorSealed ? 0.34 : 0.44));
      ewC.steamDensity = Math.min(0.95, Math.max(0.10, (ewC.temperature - 28) / 36));
    }

    // Geothermal King's Spring (46°C), open-air Somerset Temple Precinct, NE Tholos Plaza & Sunlit South Outdoor Gym!
    world.climates.sacred_spring.temperature = 46;
    world.climates.sacred_spring.steamDensity = 0.48;
    const somersetTemp = this.phase === 'dawn' ? 15 : this.phase === 'dusk' ? 15 : 19;
    world.climates.temple_precinct.temperature = somersetTemp;
    world.climates.temple_precinct.steamDensity = 0.0;
    if (world.climates.north_plaza) {
      world.climates.north_plaza.temperature = somersetTemp;
      world.climates.north_plaza.steamDensity = 0.0;
    }
    if (world.climates.south_gym) {
      world.climates.south_gym.temperature = this.phase === 'dawn' ? 16 : this.phase === 'dusk' ? 16 : 21;
      world.climates.south_gym.steamDensity = 0.0;
    }

    // Warm mineral water & hypocaust heat across Lucas Bath, Great Bath, Circular Bath & Dual Hypocausts
    const tepTarget = 24 + this.furnaceHeat * 14 + (caldC.temperature - 35) * 0.16;
    world.climates.tepidarium.temperature += (tepTarget - world.climates.tepidarium.temperature) * Math.min(1, dt * 0.25);
    world.climates.tepidarium.steamDensity = Math.max(0.06, Math.min(0.35, (world.climates.tepidarium.temperature - 28) / 28));

    const atrTarget = 28 + (world.climates.tepidarium.temperature - 24) * 0.22;
    world.climates.atrium.temperature += (atrTarget - world.climates.atrium.temperature) * Math.min(1, dt * 0.2);
    world.climates.atrium.steamDensity = 0.14;
    world.climates.frigidarium.temperature = 14 + (1 - (world.pools.get('frigidarium')?.state.valveOpen ? 1 : 0)) * 4;
    world.climates.praefurnium.temperature = 28 + this.furnaceHeat * 34;

    // 3. Pool water clarification & blood flushing when aqueduct valves are open
    const filterBonus = 1 + this.upgrades.aqueductFilter * 0.35;
    for (const pr of world.pools.values()) {
      if (pr.state.valveOpen && !pr.state.valveBroken) {
        pr.state.clarity = Math.min(100, pr.state.clarity + 2.4 * filterBonus * dt);
        if (pr.state.bloodLevel > 0) {
          pr.state.bloodLevel = Math.max(0, pr.state.bloodLevel - 4.2 * filterBonus * dt);
        }
      }
      // Update pool water temperature gently toward its room climate
      const roomTemp = world.climates[pr.state.roomId]?.temperature ?? pr.rect.targetTemp;
      pr.state.temperature += (roomTemp - pr.state.temperature) * Math.min(1, dt * 0.15);
    }

    // Occasional realistic mechanical wear on aqueduct valves during busy open hours
    if (this.phase === 'open' && Math.random() < dt * 0.0045) {
      const candidates = Array.from(world.pools.values()).filter(
        (p) => (p.rect.id === 'impluvium' || p.rect.id === 'frigidarium' || p.rect.id === 'tepidarium') && !p.state.valveBroken
      );
      if (candidates.length > 0) {
        const pick = candidates[Math.floor(Math.random() * candidates.length)];
        pick.state.valveBroken = true;
        this.onToast?.(`Bronze seal sprung on the ${pick.rect.name} valve! Repair it with your Mallet [4].`, 'warn');
      }
    }

    // 4. Watch Inspection countdown
    if (this.watchActive) {
      this.watchTimer -= dt;
      if (this.watchTimer <= 0) {
        this.watchActive = false;
        this.watchTimer = 0;
        for (const n of npcs) {
          if (n.role === 'guard' && n.state !== 'dead' && n.state !== 'incinerated') {
            n.state = 'gone';
            n.root.visible = false;
          }
        }
        this.onToast?.('The City Watch found nothing decisive and departed. Breathe easy, Bathkeeper.', 'skill');
      }
    }

    // 5. Phase progression
    if (this.phase === 'open' && this.phaseElapsed >= this.openDuration) {
      this.advanceToDusk();
    } else if (this.phase === 'dusk' && this.phaseElapsed >= this.duskDuration) {
      return { duskFinished: true };
    }

    return { duskFinished: false };
  }
}
