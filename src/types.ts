export type RoomId =
  | 'atrium'
  | 'sacred_spring'
  | 'temple_precinct'
  | 'north_plaza'
  | 'south_gym'
  | 'frigidarium'
  | 'tepidarium'
  | 'east_womens'
  | 'caldarium'
  | 'praefurnium'
  | 'tunnel';

export type DayPhase = 'dawn' | 'open' | 'dusk';

export type BeltItem = 'hands' | 'pugio' | 'strigil' | 'mallet' | 'hemlock';

export type CarryItem =
  | null
  | { type: 'firewood' }
  | { type: 'linen'; state: 'clean' | 'damp' | 'bloody' }
  | { type: 'skimmer' }
  | { type: 'body'; npcId: string; npcName: string };

export type GraphicsQuality = 'high' | 'medium' | 'low';

export type NpcRole = 'gaius' | 'plebeian' | 'merchant' | 'senator' | 'servus' | 'guard';

export type NpcGender = 'male' | 'female';

export type NpcState =
  | 'idle'
  | 'walking'
  | 'changing'
  | 'exercising'
  | 'worshipping'
  | 'soaking'
  | 'lounging'
  | 'needs_grooming'
  | 'overheating'
  | 'poisoned'
  | 'panicking'
  | 'fleeing'
  | 'dying'
  | 'dead'
  | 'dragged'
  | 'incinerated'
  | 'working'
  | 'inspecting'
  | 'leaving'
  | 'gone';

export type ServusOrder = 'atrium' | 'tepidarium' | 'frigidarium' | 'praefurnium' | 'wait';

export interface SkillProgress {
  craft: number;      // 0..1000 XP (Levels 1..10)
  hospitality: number;
  subterfuge: number;
}

export interface UpgradeState {
  aqueductFilter: number;   // 0..3
  furnaceBellows: number;   // 0..3
  oilAlcoves: number;       // 0..2
  latchReinforce: number;   // 0..1
  servusCount: number;      // 0..2
}

export interface ContractData {
  id: string;
  dayIssued: number;
  title: string;
  targetName: string;
  targetRole: NpcRole;
  preferredMethod: 'any' | 'overheat' | 'poison' | 'drown' | 'blade';
  methodLabel: string;
  rewardDenarii: number;
  bonusDenarii: number;
  accepted: boolean;
  completed: boolean;
  bonusEarned: boolean;
  description: string;
}

export interface PoolState {
  id:
    | 'impluvium'
    | 'frigidarium'
    | 'tepidarium'
    | 'caldarium_west'
    | 'caldarium_east'
    | 'east_womens_north'
    | 'east_womens_south';
  roomId: RoomId;
  name: string;
  clarity: number;      // 0..100 (100 = crystal turquoise)
  bloodLevel: number;   // 0..100 (0 = clean, >15 visibly crimson & suspicious)
  temperature: number;  // Celsius
  valveOpen: boolean;
  valveBroken: boolean;
}

export interface RoomClimate {
  temperature: number;  // Celsius
  steamDensity: number; // 0..1
}

export interface BloodStain {
  id: string;
  x: number;
  y: number;
  z: number;
  roomId: RoomId;
  size: number;
  cleanProgress: number; // 0..1
}

export interface CubbySlotState {
  id: string;
  rackIndex: number;
  slotIndex: number;
  ownerNpcId: string | null;
  hasLoot: boolean;
  lootValue: number;
  looted: boolean;
}

export interface OilAlcoveState {
  id: string;
  x: number;
  z: number;
  poisoned: boolean;
  poisonedByPlayer: boolean;
}

export interface DialogueChoice {
  label: string;
  hint?: string;
  disabled?: boolean;
  onSelect: () => void;
}

export interface DialogueSession {
  speaker: string;
  role: string;
  text: string;
  npcId?: string;
  choices: DialogueChoice[];
}

export interface SaveSnapshot {
  version: number;
  day: number;
  denarii: number;
  reputation: number;
  hemlockDoses: number;
  skills: SkillProgress;
  upgrades: UpgradeState;
  crassusOutcome: 'pending' | 'honored' | 'assassinated' | 'disgraced';
  totalKills: number;
  totalCleanKills: number;
  totalGuestsServed: number;
  activeContract: ContractData | null;
  servusOrders: ServusOrder[];
  graphicsQuality: GraphicsQuality;
}

export function skillLevel(xp: number): number {
  return Math.min(10, 1 + Math.floor(Math.sqrt(Math.max(0, xp) / 22)));
}

export function skillProgressFraction(xp: number): number {
  const lvl = skillLevel(xp);
  if (lvl >= 10) return 1;
  const curBase = (lvl - 1) * (lvl - 1) * 22;
  const nextBase = lvl * lvl * 22;
  return Math.min(1, Math.max(0, (xp - curBase) / Math.max(1, nextBase - curBase)));
}
