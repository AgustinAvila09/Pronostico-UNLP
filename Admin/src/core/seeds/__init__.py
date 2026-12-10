from src.core.seeds.users import seed_users


def run_all_seeds() -> list[str]:
    """Ejecuta todos los seeds iniciales del sistema en orden."""
    results = []
    results.extend(seed_users())
    # Próximo paso (cuando se integre el modelo City):
    # results.extend(seed_cities())
    return results