import Constants from "expo-constants";

import type {
  GameLogEntry,
  League,
  Player,
  PredictionResult,
  StatCategory,
} from "@/lib/types";

const API_BASE_URL: string =
  (Constants.expoConfig?.extra?.apiBaseUrl as string | undefined) ?? "http://localhost:8000";

class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    const body = await response.text();
    throw new ApiError(body || response.statusText, response.status);
  }
  return response.json() as Promise<T>;
}

export const api = {
  listLeagues: () => request<League[]>("/leagues"),

  searchPlayers: (league: string, search: string) =>
    request<Player[]>(
      `/players?league=${encodeURIComponent(league)}&search=${encodeURIComponent(search)}`,
    ),

  getPlayer: (playerId: number) => request<Player>(`/players/${playerId}`),

  getGameLog: (playerId: number, limit = 10) =>
    request<GameLogEntry[]>(`/players/${playerId}/game-log?limit=${limit}`),

  getStatCategories: (league: string) =>
    request<StatCategory[]>(`/stat-categories?league=${encodeURIComponent(league)}`),

  predict: (playerId: number, statKey: string, line: number) =>
    request<PredictionResult>("/predictions", {
      method: "POST",
      body: JSON.stringify({ player_id: playerId, stat_key: statKey, line }),
    }),
};

export { ApiError };
