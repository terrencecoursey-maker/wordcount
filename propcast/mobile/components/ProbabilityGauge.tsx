import { useEffect } from "react";
import { Text, View } from "react-native";
import Animated, {
  useAnimatedProps,
  useSharedValue,
  withTiming,
  Easing,
} from "react-native-reanimated";
import Svg, { Circle } from "react-native-svg";

const AnimatedCircle = Animated.createAnimatedComponent(Circle);

const SIZE = 168;
const STROKE_WIDTH = 14;
const RADIUS = (SIZE - STROKE_WIDTH) / 2;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;

export function ProbabilityGauge({ probOver }: { probOver: number }) {
  const progress = useSharedValue(0);
  const isOver = probOver >= 0.5;
  const color = isOver ? "#33D17A" : "#FF5C6A";
  const pct = Math.round(probOver * 100);

  useEffect(() => {
    progress.value = withTiming(probOver, { duration: 700, easing: Easing.out(Easing.cubic) });
  }, [probOver, progress]);

  const animatedProps = useAnimatedProps(() => ({
    strokeDashoffset: CIRCUMFERENCE * (1 - progress.value),
  }));

  return (
    <View style={{ width: SIZE, height: SIZE }} className="items-center justify-center">
      <Svg width={SIZE} height={SIZE}>
        <Circle
          cx={SIZE / 2}
          cy={SIZE / 2}
          r={RADIUS}
          stroke="#232B34"
          strokeWidth={STROKE_WIDTH}
          fill="none"
        />
        <AnimatedCircle
          cx={SIZE / 2}
          cy={SIZE / 2}
          r={RADIUS}
          stroke={color}
          strokeWidth={STROKE_WIDTH}
          strokeLinecap="round"
          fill="none"
          strokeDasharray={`${CIRCUMFERENCE} ${CIRCUMFERENCE}`}
          animatedProps={animatedProps}
          rotation={-90}
          originX={SIZE / 2}
          originY={SIZE / 2}
        />
      </Svg>
      <View className="absolute items-center">
        <Text className="text-base-text text-4xl font-bold">{pct}%</Text>
        <Text style={{ color }} className="text-base font-semibold tracking-wide">
          {isOver ? "OVER" : "UNDER"}
        </Text>
      </View>
    </View>
  );
}
