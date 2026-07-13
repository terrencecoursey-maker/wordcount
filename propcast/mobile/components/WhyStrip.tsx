import { Text, View } from "react-native";

import type { PredictionResult } from "@/lib/types";

export function WhyStrip({ prediction }: { prediction: PredictionResult }) {
  const items = [
    { label: "Season avg", value: prediction.mu_season.toFixed(1) },
    { label: "Last 5 avg", value: prediction.mu_last5.toFixed(1) },
    { label: "Hit rate (L10)", value: `${Math.round(prediction.hit_rate_last10 * 100)}%` },
  ];

  return (
    <View className="flex-row justify-between rounded-2xl bg-base-surface p-4">
      {items.map((item) => (
        <View key={item.label} className="items-center">
          <Text className="text-base-text text-lg font-semibold">{item.value}</Text>
          <Text className="text-base-muted text-xs">{item.label}</Text>
        </View>
      ))}
    </View>
  );
}
