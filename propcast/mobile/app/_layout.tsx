import "@/global.css";

import { QueryClientProvider } from "@tanstack/react-query";
import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider } from "react-native-safe-area-context";

import { queryClient } from "@/lib/query-client";

export default function RootLayout() {
  return (
    <SafeAreaProvider>
      <QueryClientProvider client={queryClient}>
        <StatusBar style="light" />
        <Stack
          screenOptions={{
            headerStyle: { backgroundColor: "#0B0F14" },
            headerTintColor: "#F4F6F8",
            headerShadowVisible: false,
            contentStyle: { backgroundColor: "#0B0F14" },
          }}
        >
          <Stack.Screen name="index" options={{ title: "Propcast" }} />
          <Stack.Screen name="player/[id]" options={{ title: "" }} />
          <Stack.Screen name="settings" options={{ title: "Settings" }} />
        </Stack>
      </QueryClientProvider>
    </SafeAreaProvider>
  );
}
