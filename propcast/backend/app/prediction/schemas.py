from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    player_id: int
    stat_key: str
    line: float = Field(gt=0)


class PredictionResult(BaseModel):
    player_id: int
    stat_key: str
    line: float
    prob_over: float
    prob_under: float
    confidence_label: str
    mu_season: float
    mu_last5: float
    sigma_blend: float
    hit_rate_last10: float
    games_played_season: int
    last5_values: list[float]
    last10_values: list[float]
    model_version: str = "v1-normal-blend"
    insufficient_sample: bool = False
