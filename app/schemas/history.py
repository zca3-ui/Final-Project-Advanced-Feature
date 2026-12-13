from pydantic import BaseModel, ConfigDict

from app.schemas.calculation import CalculationRead

class CalculationHistoryRead(BaseModel):
    """Response schema for a user's calculation history and statistics."""

    total_calculations: int
    average_a: float | None
    average_b: float | None
    operation_counts: dict[str, int]
    recent_calculations: list[CalculationRead]

    model_config = ConfigDict(from_attributes=True)