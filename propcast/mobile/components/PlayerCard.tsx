import { Image, Pressable, Text, View } from "react-native";

import type { Player } from "@/lib/types";

export function PlayerCard({ player, onPress }: { player: Player; onPress: () => void }) {
  return (
    <Pressable
      onPress={onPress}
      className="flex-row items-center gap-3 rounded-2xl bg-base-surface px-4 py-3 active:opacity-70"
    >
      {player.headshot_url ? (
        <Image source={{ uri: player.headshot_url }} className="h-12 w-12 rounded-full bg-base-border" />
      ) : (
        <View className="h-12 w-12 items-center justify-center rounded-full bg-base-border">
          <Text className="text-base-muted text-xs font-semibold">
            {player.full_name
              .split(" ")
              .map((p) => p[0])
              .join("")}
          </Text>
        </View>
      )}
      <View className="flex-1">
        <Text className="text-base-text text-base font-semibold">{player.full_name}</Text>
        <Text className="text-base-muted text-sm">
          {player.team?.abbreviation ?? "FA"} · {player.position ?? "-"}
        </Text>
      </View>
    </Pressable>
  );
}
