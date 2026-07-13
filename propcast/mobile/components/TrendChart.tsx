import { Text, View } from "react-native";
import Svg, { Line, Rect, Text as SvgText } from "react-native-svg";

const HEIGHT = 140;
const BAR_GAP = 8;

export function TrendChart({
  values,
  line,
  recentCount = 5,
}: {
  /** Most-recent-first values (as returned by the prediction API). */
  values: number[];
  line: number;
  recentCount?: number;
}) {
  if (values.length === 0) {
    return (
      <View className="items-center justify-center rounded-2xl bg-base-surface p-6">
        <Text className="text-base-muted">No recent game data yet.</Text>
      </View>
    );
  }

  // Chart reads left (oldest) to right (most recent), matching how people
  // scan a trend.
  const chronological = [...values].reverse();
  const maxValue = Math.max(...chronological, line) * 1.15;
  const barWidth = 24;
  const width = chronological.length * (barWidth + BAR_GAP);
  const lineY = HEIGHT - (line / maxValue) * HEIGHT;

  return (
    <View className="rounded-2xl bg-base-surface p-4">
      <Svg width={width} height={HEIGHT + 20}>
        <Line
          x1={0}
          x2={width}
          y1={lineY}
          y2={lineY}
          stroke="#8A94A0"
          strokeWidth={1}
          strokeDasharray="4 4"
        />
        <SvgText x={4} y={lineY - 4} fill="#8A94A0" fontSize={11}>
          Line {line}
        </SvgText>
        {chronological.map((value, i) => {
          const isRecent = i >= chronological.length - recentCount;
          const barHeight = Math.max((value / maxValue) * HEIGHT, 2);
          const x = i * (barWidth + BAR_GAP);
          const y = HEIGHT - barHeight;
          const over = value > line;
          return (
            <Rect
              key={i}
              x={x}
              y={y}
              width={barWidth}
              height={barHeight}
              rx={6}
              fill={over ? "#33D17A" : "#FF5C6A"}
              opacity={isRecent ? 1 : 0.45}
            />
          );
        })}
      </Svg>
      <View className="mt-1 flex-row items-center gap-4">
        <View className="flex-row items-center gap-1">
          <View className="h-2 w-2 rounded-full bg-base-text opacity-45" />
          <Text className="text-base-muted text-xs">Earlier season</Text>
        </View>
        <View className="flex-row items-center gap-1">
          <View className="h-2 w-2 rounded-full bg-base-text" />
          <Text className="text-base-muted text-xs">Last {recentCount} games</Text>
        </View>
      </View>
    </View>
  );
}
