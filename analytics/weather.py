import random

def get_current_weather() -> str:
    """Mock weather API. Randomly returns Sunny or Rainy."""
    return random.choice(["Sunny", "Rainy"])
