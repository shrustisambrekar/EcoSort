"""
Reference data & recommendation mapping wrapper for waste categories.
Connects the model class names to the Centralized Recommendation Engine.
"""

from services.recommendation_engine import RECOMMENDATIONS, get_recommendation

CLASS_NAMES = [
    "Fruit Peels", "Vegetable Waste", "Food Scraps", "Eggshells", "Tea/Coffee Waste",
    "Dry Leaves", "Garden Waste", "Paper", "Plastic", "Glass", "Metal", "Hazardous", "Other"
]

def get_reference(category_name):
    """
    Looks up reference and recommendation data by category name.
    Returns a unified dict containing both coarse legacy fields and enriched disposal recommendations.
    """
    rec = get_recommendation(category_name)
    return {
        "coarse_type": rec.get("coarse_type", "landfill"),
        "biodegradable": rec.get("biodegradable", False),
        "compostable": rec.get("compostable", False),
        "estimated_compost_time": rec.get("decomposition_time", "N/A"),
        "disposal_instruction": rec.get("instructions", ["Dispose appropriately"])[-1] if isinstance(rec.get("instructions"), list) else "Dispose properly",
        "recommendation": rec
    }
