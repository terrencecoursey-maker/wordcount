import { ScrollView, Pressable, Text } from "react-native";

import type { StatCategory } from "@/lib/types";

export function StatTabs({
  categories,
  selected,
  onSelect,
}: {
  categories: StatCategory[];
  selected: string;
  onSelect: (statKey: string) => void;
}) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} className="gap-2 px-4">
      {categories.map((cat) => {
        const active = cat.stat_key === selected;
        return (
          <Pressable
            key={cat.stat_key}
            onPress={() => onSelect(cat.stat_key)}
            className={`mr-2 rounded-full px-4 py-2 ${active ? "bg-accent" : "bg-base-surface"}`}
          >
            <Text className={`text-sm font-medium ${active ? "text-white" : "text-base-muted"}`}>
              {cat.display_name}
            </Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}
