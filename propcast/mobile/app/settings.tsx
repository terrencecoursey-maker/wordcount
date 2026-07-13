import { Text, View } from "react-native";
import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api-client";

export default function SettingsScreen() {
  const leaguesQuery = useQuery({ queryKey: ["leagues"], queryFn: api.listLeagues });

  return (
    <View className="flex-1 bg-base-bg px-4 pt-4">
      <Text className="text-base-muted mb-2 text-sm uppercase tracking-wide">Leagues</Text>
      <View className="gap-2">
        {(leaguesQuery.data ?? []).map((league) => (
          <View
            key={league.code}
            className="flex-row items-center justify-between rounded-2xl bg-base-surface px-4 py-3"
          >
            <Text className="text-base-text font-medium">{league.name}</Text>
            <Text className={league.status === "active" ? "text-over" : "text-base-muted"}>
              {league.status === "active" ? "Active" : "Coming soon"}
            </Text>
          </View>
        ))}
      </View>

      <Text className="text-base-muted mb-2 mt-8 text-sm uppercase tracking-wide">About</Text>
      <View className="rounded-2xl bg-base-surface p-4">
        <Text className="text-base-muted text-sm leading-5">
          Propcast is a sports statistics and analytics tool. It estimates the likelihood of a
          player going over or under a stat line you enter, using season averages weighted
          against their last 5 games played. It is for informational and entertainment purposes
          only — it does not place bets, connect to any sportsbook, or guarantee outcomes.
        </Text>
      </View>
    </View>
  );
}
