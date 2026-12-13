import {
  BeltItem,
  CarryItem,
  DialogueSession,
  GraphicsQuality,
  RoomId,
  skillLevel,
  skillProgressFraction,
} from '../types';
import { ROOM_BOUNDS } from '../world/blueprint';
import { BathhouseWorld } from '../world/bathhouse';
import { ActiveTactileAction } from '../systems/player';
import { BathhouseSimulation, UPGRADE_CATALOG } from '../systems/simulation';

export interface HudCallbacks {
  onPurchaseUpgrade: (key: keyof BathhouseSimulation['upgrades']) => void;
  onSaveNow: () => void;
  onExportSave: () => void;
  onResetGame: () => void;
  onQualityChange: (q: GraphicsQuality) => void;
  onToggleMute: () => boolean;
  onAdvancePhase: () => void;
  onCloseLedger: () => void;
}

export class GameHud {
  public ledgerOpen = false;
  public activeDialogue: DialogueSession | null = null;
  private activeLedgerTab: 'upgrades' | 'skills' | 'contracts' | 'settings' = 'upgrades';
  private callbacks: HudCallbacks;

  // Cached DOM nodes
  private elHud = document.getElementById('hud')!;
  private elDay = document.getElementById('hud-day-label')!;
  private elClock = document.getElementById('hud-clock')!;
  private elDenarii = document.getElementById('hud-denarii')!;
  private elRep = document.getElementById('hud-reputation')!;
  private elSat = document.getElementById('hud-satisfaction')!;
  private elWatchBanner = document.getElementById('hud-watch-alert')!;
  private elWatchText = document.getElementById('hud-watch-text')!;
  private elRoomName = document.getElementById('hud-room-name')!;
  private elRoomTemp = document.getElementById('hud-room-temp')!;
  private elRoomClarity = document.getElementById('hud-room-clarity')!;
  private elRoomWarn = document.getElementById('hud-room-warning')!;
  private elMissionTitle = document.getElementById('hud-mission-title')!;
  private elMissionStep = document.getElementById('hud-mission-step')!;
  private elStealthEye = document.getElementById('stealth-eye')!;
  private elStealthText = document.getElementById('stealth-state-text')!;
  private elSuspFill = document.getElementById('suspicion-fill')!;
  private elContractPill = document.getElementById('hud-contract-pill')!;
  private elContractText = document.getElementById('hud-contract-text')!;
  private elPhaseBtn = document.getElementById('btn-phase-advance') as HTMLButtonElement;

  private elActionSvg = document.getElementById('action-ring-svg')!;
  private elActionProg = document.getElementById('action-ring-progress')!;
  private elActionSweet = document.getElementById('action-ring-sweet')!;
  private elMotionHint = document.getElementById('action-motion-hint')!;
  private elLookPrompt = document.getElementById('look-prompt')!;
  private elLookName = document.getElementById('look-target-name')!;
  private elLookActions = document.getElementById('look-target-actions')!;

  private elCarry = document.getElementById('hud-carry-label')!;
  private elSkCraft = document.getElementById('sk-craft')!;
  private elSkHosp = document.getElementById('sk-hosp')!;
  private elSkSubt = document.getElementById('sk-subt')!;
  private elHemlock = document.getElementById('hemlock-count')!;

  private elDialogue = document.getElementById('dialogue-box')!;
  private elDlgSpeaker = document.getElementById('dialogue-speaker')!;
  private elDlgRole = document.getElementById('dialogue-role')!;
  private elDlgText = document.getElementById('dialogue-text')!;
  private elDlgChoices = document.getElementById('dialogue-choices')!;

  private elLedger = document.getElementById('ledger-modal')!;
  private elLedgerBody = document.getElementById('ledger-body')!;
  private elToastFeed = document.getElementById('toast-feed')!;
  private elPointerBanner = document.getElementById('pointer-banner')!;

  private elFxHeat = document.getElementById('fx-heat')!;
  private elFxStealth = document.getElementById('fx-stealth')!;
  private elFxDanger = document.getElementById('fx-danger')!;

  private elSummary = document.getElementById('summary-modal')!;
  private elSummaryCrest = document.getElementById('summary-crest')!;
  private elSummaryHeading = document.getElementById('summary-heading')!;
  private elSummaryStats = document.getElementById('summary-stats')!;
  private elSummaryActions = document.getElementById('summary-actions')!;

  constructor(callbacks: HudCallbacks) {
    this.callbacks = callbacks;

    this.elPhaseBtn.addEventListener('click', () => this.callbacks.onAdvancePhase());
    document.getElementById('btn-close-ledger')!.addEventListener('click', () => this.closeLedger());

    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const tab = (btn as HTMLElement).dataset.tab as typeof this.activeLedgerTab;
        this.activeLedgerTab = tab;
        document.querySelectorAll('.tab-btn').forEach((b) => b.classList.toggle('active', b === btn));
        this.renderLedgerContent();
      });
    });
  }

  private lastSim?: BathhouseSimulation;
  private isMuted = false;

  public showHud(): void {
    this.elHud.classList.remove('hidden');
  }

  public setPointerBanner(visible: boolean): void {
    this.elPointerBanner.classList.toggle('hidden', !visible);
  }

  public toast(msg: string, tone: 'normal' | 'warn' | 'danger' | 'skill' = 'normal'): void {
    const div = document.createElement('div');
    div.className = `toast ${tone}`;
    div.textContent = msg;
    this.elToastFeed.appendChild(div);
    setTimeout(() => {
      div.style.opacity = '0';
      div.style.transition = 'opacity 0.35s ease';
      setTimeout(() => div.remove(), 380);
    }, 4400);
    while (this.elToastFeed.children.length > 5) {
      this.elToastFeed.firstChild?.remove();
    }
  }

  public openDialogue(session: DialogueSession): void {
    this.activeDialogue = session;
    this.elDlgSpeaker.textContent = session.speaker.toUpperCase();
    this.elDlgRole.textContent = session.role;
    this.elDlgText.textContent = session.text;
    this.elDlgChoices.innerHTML = '';

    session.choices.forEach((ch, idx) => {
      const btn = document.createElement('button');
      btn.className = 'dialogue-choice';
      if (ch.disabled) btn.disabled = true;
      btn.innerHTML = `<kbd>${idx + 1}</kbd><span>${ch.label}${ch.hint ? ` <em style="color:#c9a66b">(${ch.hint})</em>` : ''}</span>`;
      btn.addEventListener('click', () => {
        if (!ch.disabled) ch.onSelect();
      });
      this.elDlgChoices.appendChild(btn);
    });
    this.elDialogue.classList.remove('hidden');
  }

  public closeDialogue(): void {
    this.activeDialogue = null;
    this.elDialogue.classList.add('hidden');
  }

  public selectDialogueIndex(idx: number): boolean {
    if (!this.activeDialogue) return false;
    const ch = this.activeDialogue.choices[idx];
    if (!ch || ch.disabled) return false;
    ch.onSelect();
    return true;
  }

  public openLedger(sim: BathhouseSimulation, tab?: typeof this.activeLedgerTab): void {
    this.lastSim = sim;
    if (tab) this.activeLedgerTab = tab;
    this.ledgerOpen = true;
    document.querySelectorAll('.tab-btn').forEach((b) => {
      b.classList.toggle('active', (b as HTMLElement).dataset.tab === this.activeLedgerTab);
    });
    this.renderLedgerContent();
    this.elLedger.classList.remove('hidden');
  }

  public closeLedger(): void {
    if (!this.ledgerOpen) return;
    this.ledgerOpen = false;
    this.elLedger.classList.add('hidden');
    this.callbacks.onCloseLedger();
  }

  public renderLedgerContent(): void {
    const sim = this.lastSim;
    if (!sim) return;

    if (this.activeLedgerTab === 'upgrades') {
      const cards = UPGRADE_CATALOG.map((u) => {
        const tier = sim.upgrades[u.key];
        const maxed = tier >= u.maxTier;
        const cost = maxed ? 0 : u.costs[tier];
        const canAfford = !maxed && sim.denarii >= cost;
        return `
          <div class="ledger-item">
            <h3>${u.title} <span style="float:right;color:#bfa98b">Tier ${tier}/${u.maxTier}</span></h3>
            <p>${u.desc}</p>
            <button class="btn-roman ${canAfford ? 'btn-primary' : ''}" data-buy="${u.key}" ${!canAfford ? 'disabled' : ''}>
              ${maxed ? 'IMPERIAL MAX' : `Commission · ${cost} Denarii`}
            </button>
          </div>
        `;
      }).join('');

      this.elLedgerBody.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;font-size:13px;color:#d9c7a6">
          <span>Treasury: <b style="color:#f2ca77">${Math.round(sim.denarii)} Denarii</b> · Reputation: <b>${Math.round(sim.reputation)}</b></span>
          <span>Speak to hired Servus attendants directly to assign their wing!</span>
        </div>
        <div class="ledger-grid">${cards}</div>
      `;
      this.elLedgerBody.querySelectorAll<HTMLButtonElement>('[data-buy]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const key = btn.dataset.buy as keyof BathhouseSimulation['upgrades'];
          this.callbacks.onPurchaseUpgrade(key);
          this.renderLedgerContent();
        });
      });
      return;
    }

    if (this.activeLedgerTab === 'skills') {
      const defs: Array<{ key: keyof BathhouseSimulation['skills']; name: string; desc: string }> = [
        {
          key: 'craft',
          name: 'Thermae Craft',
          desc: 'Stoking the hypocaust furnace, pumping bellows, skimming murky basins, washing linens, and repairing valves. Higher skill speeds all bathkeeping strokes and stretches firewood.',
        },
        {
          key: 'hospitality',
          name: 'Hospitality & Rhetoric',
          desc: 'Oil & strigil grooming, welcoming VIPs, and bluffing or bribing Roman Watch Officers. Higher skill widens grooming sweet-spots, boosts Denarii tips, and lowers Watch bribes.',
        },
        {
          key: 'subterfuge',
          name: 'Subterfuge',
          desc: 'Sneaking in Caldarium steam, looting Apodyterium cubbies, quiet stabbings, drowning, hemlock dosing, and dragging corpses faster & quieter down service tunnels.',
        },
      ];
      this.elLedgerBody.innerHTML = defs
        .map((d) => {
          const xp = sim.skills[d.key];
          const lvl = skillLevel(xp);
          const pct = Math.round(skillProgressFraction(xp) * 100);
          return `
            <div class="ledger-item">
              <h3>${d.name} <span style="float:right;color:#f2ca77">Level ${lvl} / 10</span></h3>
              <div class="skill-bar-track"><div class="skill-bar-fill" style="width:${pct}%"></div></div>
              <p>${d.desc}</p>
            </div>
          `;
        })
        .join('');
      return;
    }

    if (this.activeLedgerTab === 'contracts') {
      const c = sim.activeContract;
      const contractHtml = c
        ? `
          <div class="ledger-item" style="border-color:rgba(195,55,45,0.65)">
            <h3>${c.title} <span style="float:right;color:#e97568">${c.completed ? 'FULFILLED' : c.accepted ? 'ACTIVE' : 'UNCLAIMED IN PRAEFURNIUM'}</span></h3>
            <p>${c.description}</p>
            <p><b>Target:</b> ${c.targetName} · <b>Method Bonus:</b> ${c.methodLabel}<br/>
            <b>Payout:</b> ${c.rewardDenarii} Denarii (+${c.bonusDenarii} bonus)</p>
          </div>`
        : `<div class="ledger-item"><h3>No Wax Contract Active</h3><p>Check the exterior SW Furnace Stoking Yard (S2) table starting on Day II for secret Roman political commissions — or act freely on any patron in the baths.</p></div>`;

      this.elLedgerBody.innerHTML = `
        ${contractHtml}
        <div class="ledger-item">
          <h3>Bathkeeper Dossier</h3>
          <p>
            Guests Served: <b>${sim.totalGuestsServed}</b> · Total Eliminations: <b>${sim.totalKills}</b> · Clean Unseen Kills: <b>${sim.totalCleanKills}</b><br/>
            Senator Crassus Status: <b style="text-transform:uppercase">${sim.crassusOutcome}</b> · Hemlock Doses on Belt: <b>${sim.hemlockDoses}</b>
          </p>
        </div>
      `;
      return;
    }

    // Settings & Save tab
    this.elLedgerBody.innerHTML = `
      <div class="ledger-grid">
        <div class="ledger-item">
          <h3>Imperial Save Ledger</h3>
          <p>Your bathhouse auto-saves at every Dawn and Dusk. Save manually or export a JSON backup anytime.</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button id="btn-save-now" class="btn-roman btn-primary">Save Now</button>
            <button id="btn-export-json" class="btn-roman">Export JSON</button>
            <button id="btn-reset-run" class="btn-roman btn-ghost">Reset Campaign</button>
          </div>
        </div>
        <div class="ledger-item">
          <h3>Graphics & Audio</h3>
          <p>Adjust rendering fidelity (shadows, god-rays, steam count) and audio ambience.</p>
          <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
            <select id="modal-quality" style="background:#241a14;color:#efe4cf;border:1px solid rgba(215,168,79,0.45);padding:8px;border-radius:4px">
              <option value="high" ${sim.graphicsQuality === 'high' ? 'selected' : ''}>Imperial (High)</option>
              <option value="medium" ${sim.graphicsQuality === 'medium' ? 'selected' : ''}>Balanced (Medium)</option>
              <option value="low" ${sim.graphicsQuality === 'low' ? 'selected' : ''}>Performance (Low)</option>
            </select>
            <button id="btn-toggle-mute" class="btn-roman">${this.isMuted ? 'Unmute Audio' : 'Mute Audio'}</button>
          </div>
        </div>
      </div>
    `;
    document.getElementById('btn-save-now')?.addEventListener('click', () => this.callbacks.onSaveNow());
    document.getElementById('btn-export-json')?.addEventListener('click', () => this.callbacks.onExportSave());
    document.getElementById('btn-reset-run')?.addEventListener('click', () => this.callbacks.onResetGame());
    document.getElementById('modal-quality')?.addEventListener('change', (e) => {
      this.callbacks.onQualityChange((e.target as HTMLSelectElement).value as GraphicsQuality);
    });
    document.getElementById('btn-toggle-mute')?.addEventListener('click', () => {
      this.isMuted = this.callbacks.onToggleMute();
      this.renderLedgerContent();
    });
  }

  public showSummaryModal(opts: {
    crest: string;
    heading: string;
    rows: Array<[string, string]>;
    buttons: Array<{ label: string; primary?: boolean; onClick: () => void }>;
  }): void {
    this.elSummaryCrest.textContent = opts.crest;
    this.elSummaryHeading.textContent = opts.heading;
    this.elSummaryStats.innerHTML = opts.rows
      .map(([k, v]) => `<div class="summary-row"><span>${k}</span><b style="color:#f2ca77">${v}</b></div>`)
      .join('');
    this.elSummaryActions.innerHTML = '';
    for (const b of opts.buttons) {
      const btn = document.createElement('button');
      btn.className = `btn-roman ${b.primary ? 'btn-primary' : ''}`;
      btn.textContent = b.label;
      btn.addEventListener('click', () => {
        this.elSummary.classList.add('hidden');
        b.onClick();
      });
      this.elSummaryActions.appendChild(btn);
    }
    this.elSummary.classList.remove('hidden');
  }

  public update(params: {
    sim: BathhouseSimulation;
    world: BathhouseWorld;
    roomId: RoomId;
    avgSatisfaction: number;
    beltItem: BeltItem;
    carryItem: CarryItem;
    crouching: boolean;
    awareness: number;
    beingWatchedBy: string | null;
    inSteamCover: boolean;
    lookPrompt: { title: string; lines: string[] } | null;
    activeAction: ActiveTactileAction | null;
  }): void {
    const { sim, world, roomId } = params;
    const romanDays = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'];
    const dayRoman = romanDays[sim.day - 1] ?? String(sim.day);
    const phaseLabel = sim.phase === 'dawn' ? 'DAWN PREP' : sim.phase === 'open' ? 'OPEN HOURS' : 'DUSK CLOSING';

    this.elDay.textContent = `DAY ${dayRoman} · ${phaseLabel}`;
    this.elClock.textContent = sim.getFormattedClock();
    this.elDenarii.textContent = String(Math.round(sim.denarii));
    this.elRep.textContent = String(Math.round(sim.reputation));
    this.elSat.textContent = `${Math.round(params.avgSatisfaction)}%`;

    // Watch alert banner
    if (sim.watchActive) {
      this.elWatchBanner.classList.remove('hidden');
      this.elWatchText.textContent = `CITY WATCH INSPECTING · ${Math.ceil(sim.watchTimer)}s`;
    } else {
      this.elWatchBanner.classList.add('hidden');
    }

    // Room climate bar
    const roomLabel = roomId === 'tunnel' ? 'North Great Drain Culvert (Z = -17.0m · -2.00m)' : ROOM_BOUNDS[roomId].label;
    const climate = world.climates[roomId] ?? { temperature: 20, steamDensity: 0 };
    this.elRoomName.textContent = roomLabel.toUpperCase();
    this.elRoomTemp.textContent = `${Math.round(climate.temperature)}°C`;

    const roomPool = Array.from(world.pools.values()).find((p) => p.state.roomId === roomId);
    if (roomId === 'south_gym') {
      this.elRoomClarity.textContent = 'Outdoor Roman Palaestra & Sunken Latrines (-0.76m)';
    } else if (roomId === 'north_plaza') {
      this.elRoomClarity.textContent = 'NE Tholos Civic Plaza & East Street';
    } else if (roomId === 'east_womens') {
      this.elRoomClarity.textContent = roomPool
        ? roomPool.state.bloodLevel > 15
          ? `BLOODIED (${Math.round(roomPool.state.bloodLevel)}%)`
          : `Women's Heated Wing · Water ${Math.round(roomPool.state.clarity)}%`
        : "Women's Heated Wing (Rooms D -> E -> F)";
    } else if (roomPool) {
      this.elRoomClarity.textContent =
        roomPool.state.bloodLevel > 15
          ? `BLOODIED (${Math.round(roomPool.state.bloodLevel)}%)`
          : `Water ${Math.round(roomPool.state.clarity)}%`;
    } else if (roomId === 'sacred_spring') {
      this.elRoomClarity.textContent = '46°C Sacred Spring · 3 South Windows (W3) / Priest Door (P1)';
    } else if (roomId === 'temple_precinct') {
      this.elRoomClarity.textContent = 'Sealed Temenos (+1.15m) · East Gate (T1)';
    } else if (roomId === 'praefurnium') {
      this.elRoomClarity.textContent = `S1 NE / S2 SW Furnaces · Fuel ${Math.round(sim.furnaceFuel)}%`;
    } else {
      this.elRoomClarity.textContent = 'North Flank Overflow Culvert (Staff Only)';
    }

    // Warnings (Lethally hot, bloody pool, cold furnace)
    if (climate.temperature >= 55 && (roomId === 'caldarium' || roomId === 'east_womens')) {
      this.elRoomWarn.textContent = 'LETHAL HEAT';
      this.elRoomWarn.classList.remove('hidden');
    } else if (roomPool && roomPool.state.bloodLevel > 15) {
      this.elRoomWarn.textContent = 'CRIMSON WATER';
      this.elRoomWarn.classList.remove('hidden');
    } else if (roomPool && roomPool.state.clarity < 42) {
      this.elRoomWarn.textContent = 'MURKY POOL';
      this.elRoomWarn.classList.remove('hidden');
    } else {
      this.elRoomWarn.classList.add('hidden');
    }

    // Mission strip
    const obj = sim.getMissionObjective();
    this.elMissionTitle.textContent = obj.title;
    this.elMissionStep.textContent = obj.step;

    // Phase quick-advance button
    if (sim.phase === 'dawn') {
      this.elPhaseBtn.textContent = 'Open the Gates →';
      this.elPhaseBtn.classList.remove('hidden');
    } else if (sim.phase === 'dusk') {
      this.elPhaseBtn.textContent = 'Close Evening Ledger →';
      this.elPhaseBtn.classList.remove('hidden');
    } else {
      this.elPhaseBtn.classList.add('hidden');
    }

    // Stealth & Suspicion eye
    this.elSuspFill.style.width = `${Math.round(params.awareness)}%`;
    if (params.awareness > 60) {
      this.elStealthEye.className = 'eye-icon exposed';
      this.elStealthText.textContent = params.beingWatchedBy ? `SEEN: ${params.beingWatchedBy.split(' ')[0].toUpperCase()}` : 'SPOTTED';
    } else if (params.awareness > 12) {
      this.elStealthEye.className = 'eye-icon caution';
      this.elStealthText.textContent = 'SUSPICIOUS';
    } else if (params.inSteamCover) {
      this.elStealthEye.className = 'eye-icon';
      this.elStealthText.textContent = 'SHROUDED IN STEAM';
    } else if (params.crouching) {
      this.elStealthEye.className = 'eye-icon';
      this.elStealthText.textContent = 'CROUCHED · UNSEEN';
    } else {
      this.elStealthEye.className = 'eye-icon';
      this.elStealthText.textContent = 'UNSEEN';
    }

    // Active contract pill
    if (sim.activeContract && sim.activeContract.accepted && !sim.activeContract.completed) {
      this.elContractPill.classList.remove('hidden');
      this.elContractText.textContent = `${sim.activeContract.targetName} — ${sim.activeContract.methodLabel}`;
    } else {
      this.elContractPill.classList.add('hidden');
    }

    // Hands & Belt
    if (params.carryItem) {
      const c = params.carryItem;
      this.elCarry.textContent =
        c.type === 'firewood'
          ? 'Oak Firewood Bundle [F drop]'
          : c.type === 'skimmer'
            ? 'Bronze Pool Skimmer [F drop]'
            : c.type === 'linen'
              ? `Folded Linens (${c.state.toUpperCase()}) [F drop]`
              : `Dragging: ${c.npcName} [F release]`;
    } else {
      this.elCarry.textContent = params.beltItem === 'hands' ? 'Empty Hands' : `Belt: ${params.beltItem.toUpperCase()}`;
    }

    this.elSkCraft.textContent = String(sim.craftLevel);
    this.elSkHosp.textContent = String(sim.hospitalityLevel);
    this.elSkSubt.textContent = String(sim.subterfugeLevel);
    this.elHemlock.textContent = String(sim.hemlockDoses);

    const slotMap: Record<BeltItem, string> = { hands: '1', pugio: '2', strigil: '3', mallet: '4', hemlock: '5' };
    document.querySelectorAll<HTMLElement>('.belt-slot').forEach((el) => {
      el.classList.toggle('active', !params.carryItem && el.dataset.slot === slotMap[params.beltItem]);
    });

    // KCD Tactile Hold Action Ring
    if (params.activeAction) {
      const act = params.activeAction;
      this.elActionSvg.classList.remove('hidden');
      const dashOff = 220 * (1 - Math.min(1, act.progress));
      this.elActionProg.style.strokeDashoffset = String(dashOff);
      this.elActionSweet.style.strokeDashoffset = String(176 * (1 - act.sweetSpotScore));
      this.elActionSweet.style.stroke = act.sweetActive ? '#6ce8a0' : 'rgba(215,168,79,0.45)';
      this.elMotionHint.classList.remove('hidden');
      this.elMotionHint.textContent = act.sweetActive ? `${act.label} · SWEET SPOT!` : act.motionHint;
    } else {
      this.elActionSvg.classList.add('hidden');
      this.elMotionHint.classList.add('hidden');
    }

    // Contextual Look-At Prompt
    if (params.lookPrompt && !this.activeDialogue) {
      this.elLookPrompt.classList.remove('hidden');
      this.elLookName.textContent = params.lookPrompt.title;
      this.elLookActions.innerHTML = params.lookPrompt.lines.join('<br/>');
    } else {
      this.elLookPrompt.classList.add('hidden');
    }

    // Screen FX vignettes (Heat glow, Crouch stealth vignette, Danger pulse)
    this.elFxHeat.style.opacity =
      (roomId === 'caldarium' || roomId === 'east_womens') && climate.temperature > 50
        ? String(Math.min(0.85, (climate.temperature - 50) / 22))
        : '0';
    this.elFxStealth.style.opacity = params.crouching ? '0.65' : '0';
    this.elFxDanger.style.opacity = sim.watchActive || params.awareness > 60 ? '0.65' : '0';
  }
}
