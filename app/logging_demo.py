import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s %(message)s"
)

logger = logging.getLogger("tasks")

def calculate_average(total: int, count: int) -> float:
    try:
        return total / count
    except ZeroDivisionError:
        logger.exception("average_calculation_failed")
        raise


calculate_average(12, 0)
