from typing import Dict

async def calculate_value(input_text: str, output_text: str, level: str) -> Dict[str, float]:
    """
    Stubs for Net Added Value calculation.
    """
    compute_cost = 0.01  # Base cost

    if level == "creative":
        ai_gain = 5.0
        user_gain = 10.0
    elif level == "symbiotic":
        ai_gain = 1.0
        user_gain = 2.0
    else:
        ai_gain = 0.1
        user_gain = 0.5

    net_value = (ai_gain + user_gain) - compute_cost

    return {
        "net_value": net_value,
        "ai_gain": ai_gain,
        "user_gain": user_gain,
        "compute_cost": compute_cost
    }
