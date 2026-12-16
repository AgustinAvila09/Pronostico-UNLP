from src.core.seeds.cities import seed_cities
from src.core.seeds.forecasts import seed_forecasts
from src.core.seeds.users import seed_users


def run_all_seeds() -> list[str]:
    """Ejecuta todos los seeds iniciales del sistema en orden."""
    results = []
    results.extend(seed_users())
    results.extend(seed_cities())
    results.extend(seed_forecasts())
    return results
