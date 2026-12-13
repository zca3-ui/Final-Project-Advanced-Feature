from app.database.models import Calculation
from app.operations.factory import CalculationFactory
from app.schemas.calculation import CalculationType, CalculationRead
from app.schemas.history import CalculationHistoryRead

def summarize_calculations(
    calculations: list[Calculation]
) -> CalculationHistoryRead:
    """Generate usage statistics and recent history for a user."""

    total = len(calculations)

    # Count calculations by operation type.
    operation_counts = {
        calculation_type.value: 0
        for calculation_type in CalculationType
    }

    for calculation in calculations:
        operation_counts[calculation.type] += 1

    # Calculate average operands.
    if total > 0:
        average_a = sum(c.a for c in calculations) / total
        average_b = sum(c.b for c in calculations) / total
    else:
        average_a = None
        average_b = None

    # Retrieve the five most recent calculations.
    recent_calculations = []

    for calculation in calculations[:5]:
        calculation_type = CalculationType(calculation.type)

        result = CalculationFactory.calculate(
            calculation.a,
            calculation.b,
            calculation_type
        )

        recent_calculations.append(
            CalculationRead(
                id=calculation.id,
                a=calculation.a,
                b=calculation.b,
                type=calculation_type,
                result=result
            )
        )

    return CalculationHistoryRead(
        total_calculations=total,
        average_a=average_a,
        average_b=average_b,
        operation_counts=operation_counts,
        recent_calculations=recent_calculations
    )