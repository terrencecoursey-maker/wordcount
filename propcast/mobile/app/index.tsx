import { useMemo, useState } from "react";
import { FlatList, Pressable, Text, TextInput, View } from "react-native";
import { useQuery } from "@tanstack/react-query";
import { Link, useRouter } from "expo-router";

import { PlayerCard } from "@/components/PlayerCard";
import { api } from "@/lib/api-client";

const LEAGUE = "nba";

export default function HomeScreen() {
  const router = useRouter();
  const [search, setSearch] = useState("");

  const playersQuery = useQuery({
    queryKey: ["players", LEAGUE, search],
    queryFn: () => api.searchPlayers(LEAGUE, search),
  });

  const emptyState = useMemo(() => {
    if (playersQuery.isLoading) return "Loading players...";
    if (playersQuery.isError) return "Couldn't reach the Propcast API. Is the backend running?";
    if ((playersQuery.data?.length ?? 0) === 0) return "No players found.";
    return null;
  }, [playersQuery.isLoading, playersQuery.isError, playersQuery.data]);

  return (
    <View className="flex-1 bg-base-bg px-4 pt-4">
      <View className="mb-3 flex-row items-center justify-between">
        <Text className="text-base-text text-2xl font-bold">Propcast</Text>
        <Link href="/settings" asChild>
          <Pressable className="rounded-full bg-base-surface px-3 py-1.5">
            <Text className="text-base-muted text-sm">NBA ⌄</Text>
          </Pressable>
        </Link>
      </View>

      <TextInput
        value={search}
        onChangeText={setSearch}
        placeholder="Search players..."
        placeholderTextColor="#8A94A0"
        className="mb-4 rounded-2xl bg-base-surface px-4 py-3 text-base-text"
      />

      {emptyState ? (
        <Text className="text-base-muted mt-8 text-center">{emptyState}</Text>
      ) : (
        <FlatList
          data={playersQuery.data}
          keyExtractor={(item) => String(item.id)}
          ItemSeparatorComponent={() => <View className="h-2" />}
          renderItem={({ item }) => (
            <PlayerCard player={item} onPress={() => router.push(`/player/${item.id}`)} />
          )}
        />
      )}
    </View>
  );
}
