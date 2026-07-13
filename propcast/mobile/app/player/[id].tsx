import { useEffect, useMemo, useState } from "react";
import { Pressable, ScrollView, Text, View } from "react-native";
import { useQuery } from "@tanstack/react-query";
import { useLocalSearchParams } from "expo-router";

import { ConfidenceBadge } from "@/components/ConfidenceBadge";
import { ProbabilityGauge } from "@/components/ProbabilityGauge";
import { StatTabs } from "@/components/StatTabs";
import { TrendChart } from "@/components/TrendChart";
import { WhyStrip } from "@/components/WhyStrip";
import { api } from "@/lib/api-client";

const LEAGUE = "nba";
const LINE_STEP = 0.5;

export default function PlayerDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const playerId = Number(id);

  const playerQuery = useQuery({
    queryKey: ["player", playerId],
    queryFn: () => api.getPlayer(playerId),
    enabled: Number.isFinite(playerId),
  });

  const categoriesQuery = useQuery({
    queryKey: ["stat-categories", LEAGUE],
    queryFn: () => api.getStatCategories(LEAGUE),
  });

  const [statKey, setStatKey] = useState<string>("pts");
  const [line, setLine] = useState<number>(20.5);

  const seasonAvgForStat = useMemo(
    () => playerQuery.data?.season_averages.find((a) => a.stat_key === statKey)?.avg_value,
    [playerQuery.data, statKey],
  );

  // Default the line stepper to a sensible starting point once we know the
  // player's season average for the selected stat.
  useEffect(() => {
    if (seasonAvgForStat != null) {
      setLine(Math.round(seasonAvgForStat * 2) / 2);
    }
  }, [seasonAvgForStat]);

  const predictionQuery = useQuery({
    queryKey: ["prediction", playerId, statKey, line],
    queryFn: () => api.predict(playerId, statKey, line),
    enabled: Number.isFinite(playerId) && line > 0,
  });

  if (playerQuery.isLoading) {
    return (
      <View className="flex-1 items-center justify-center bg-base-bg">
        <Text className="text-base-muted">Loading player...</Text>
      </View>
    );
  }

  if (playerQuery.isError || !playerQuery.data) {
    return (
      <View className="flex-1 items-center justify-center bg-base-bg px-6">
        <Text className="text-base-muted text-center">
          Couldn't load this player. Check that the backend is running and reachable.
        </Text>
      </View>
    );
  }

  const player = playerQuery.data;

  return (
    <ScrollView className="flex-1 bg-base-bg" contentContainerClassName="pb-10">
      <View className="px-4 pt-4">
        <Text className="text-base-text text-2xl font-bold">{player.full_name}</Text>
        <Text className="text-base-muted mb-4">
          {player.team?.name ?? "Free Agent"} · {player.position ?? "-"}
        </Text>
      </View>

      <StatTabs
        categories={categoriesQuery.data ?? []}
        selected={statKey}
        onSelect={setStatKey}
      />

      <View className="mt-5 flex-row items-center justify-center gap-4">
        <Pressable
          onPress={() => setLine((l) => Math.max(LINE_STEP, l - LINE_STEP))}
          className="h-10 w-10 items-center justify-center rounded-full bg-base-surface"
        >
          <Text className="text-base-text text-xl">-</Text>
        </Pressable>
        <Text className="text-base-text w-20 text-center text-3xl font-bold">{line}</Text>
        <Pressable
          onPress={() => setLine((l) => l + LINE_STEP)}
          className="h-10 w-10 items-center justify-center rounded-full bg-base-surface"
        >
          <Text className="text-base-text text-xl">+</Text>
        </Pressable>
      </View>

      <View className="mt-6 items-center px-4">
        {predictionQuery.data && !predictionQuery.data.insufficient_sample ? (
          <>
            <ProbabilityGauge probOver={predictionQuery.data.prob_over} />
            <View className="mt-3">
              <ConfidenceBadge level={predictionQuery.data.confidence_label} />
            </View>
          </>
        ) : (
          <Text className="text-base-muted my-8">
            {predictionQuery.isLoading ? "Calculating..." : "Not enough games played yet to predict this stat."}
          </Text>
        )}
      </View>

      {predictionQuery.data && (
        <View className="mt-6 gap-4 px-4">
          <WhyStrip prediction={predictionQuery.data} />
          <TrendChart values={predictionQuery.data.last10_values} line={line} />
        </View>
      )}

      <View className="mx-4 mt-6 rounded-2xl bg-base-surface p-4">
        <Text className="text-base-muted text-xs leading-5">
          Propcast is a statistics and analytics tool for informational and entertainment
          purposes only. Predictions are model estimates, not guarantees, and this app does not
          facilitate placing any real-money wagers.
        </Text>
      </View>
    </ScrollView>
  );
}
