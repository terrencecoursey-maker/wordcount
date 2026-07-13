import { Text, View } from "react-native";

import type { ConfidenceLabel } from "@/lib/types";

const STYLES: Record<ConfidenceLabel, { bg: string; text: string; label: string }> = {
  LOW: { bg: "bg-base-border", text: "text-base-muted", label: "Low confidence" },
  MEDIUM: { bg: "bg-accent/20", text: "text-accent", label: "Medium confidence" },
  HIGH: { bg: "bg-over/20", text: "text-over", label: "High confidence" },
};

export function ConfidenceBadge({ level }: { level: ConfidenceLabel }) {
  const s = STYLES[level];
  return (
    <View className={`rounded-full px-3 py-1 ${s.bg}`}>
      <Text className={`text-xs font-semibold ${s.text}`}>{s.label}</Text>
    </View>
  );
}
