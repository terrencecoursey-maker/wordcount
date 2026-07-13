export interface Team {
  id: number;
  league: string;
  name: string;
  abbreviation: string;
  conference: string | null;
  division: string | null;
  logo_url: string | null;
}

export interface SeasonAverage {
  stat_key: string;
  avg_value: number;
  std_dev: number;
  games_played: number;
}

export interface Player {
  id: number;
  league: string;
  full_name: string;
  position: string | null;
  headshot_url: string | null;
  team: Team | null;
  season_averages: SeasonAverage[];
}

export interface GameLogEntry {
  game_date: string;
  minutes_played: number;
  stats: Record<string, number>;
}

export interface StatCategory {
  stat_key: string;
  display_name: string;
  category: string;
}

export interface League {
  code: string;
  name: string;
  status: "active" | "coming_soon";
}

export type ConfidenceLabel = "LOW" | "MEDIUM" | "HIGH";

export interface PredictionResult {
  player_id: number;
  stat_key: string;
  line: number;
  prob_over: number;
  prob_under: number;
  confidence_label: ConfidenceLabel;
  mu_season: number;
  mu_last5: number;
  sigma_blend: number;
  hit_rate_last10: number;
  games_played_season: number;
  last5_values: number[];
  last10_values: number[];
  model_version: string;
  insufficient_sample: boolean;
}
