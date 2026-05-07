import { Zap, Brain, Clock, Archive, type LucideProps } from "lucide-react";

const TIER_ICONS: Record<string, React.FC<LucideProps>> = {
  A: Zap,
  D: Brain,
  S: Clock,
  L: Archive,
};

interface Props {
  tier: string;
  size?: number;
  className?: string;
}

export function TierIcon({ tier, size = 12, className }: Props) {
  const Icon = TIER_ICONS[tier];
  if (!Icon) return <span>{tier}</span>;
  return <Icon size={size} className={className} />;
}
