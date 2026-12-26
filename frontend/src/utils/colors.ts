export const ENTITY_COLORS: Record<string, string> = {
  Person: '#3b82f6',
  Phone: '#f59e0b',
  Vehicle: '#a855f7',
  Location: '#10b981',
  Organization: '#6366f1',
  Account: '#06b6d4',
  Case: '#ef4444',
  Event: '#ec4899',
  Default: '#94a3b8'
};

export const ENTITY_SHAPES: Record<string, string> = {
  Person: 'ellipse',
  Phone: 'round-rectangle',
  Vehicle: 'hexagon',
  Location: 'diamond',
  Organization: 'barrel',
  Account: 'rectangle',
  Case: 'pentagon',
  Event: 'star',
  Default: 'ellipse'
};

export const RELATIONSHIP_COLORS: Record<string, string> = {
  CALLED: '#f59e0b',
  TRANSFERRED: '#06b6d4',
  VISITED: '#10b981',
  USED: '#a855f7',
  MET: '#3b82f6',
  ASSOCIATED_WITH: '#ef4444',
  WORKED_FOR: '#6366f1',
  OWNED: '#8b5cf6',
  LOCATED_AT: '#14b8a6',
  MENTIONED_IN: '#d946ef',
  PART_OF_CASE: '#f43f5e',
  Default: '#64748b'
};

export function getEntityColor(type?: string): string {
  if (!type) return ENTITY_COLORS.Default;
  return ENTITY_COLORS[type] || ENTITY_COLORS.Default;
}

export function getRelationshipColor(rel?: string): string {
  if (!rel) return RELATIONSHIP_COLORS.Default;
  return RELATIONSHIP_COLORS[rel] || RELATIONSHIP_COLORS.Default;
}

export function getSeverityBadgeColor(severity: string): string {
  switch (severity?.toUpperCase()) {
    case 'HIGH':
      return 'bg-rose-500/10 text-rose-400 border-rose-500/30';
    case 'MEDIUM':
      return 'bg-amber-500/10 text-amber-400 border-amber-500/30';
    case 'LOW':
      return 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30';
    default:
      return 'bg-slate-500/10 text-slate-400 border-slate-500/30';
  }
}
