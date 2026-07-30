"""
Reference data for the 13 fine-grained waste categories this AI module
predicts. This is the single source of truth the rest of the AI
integration reads from — to add/edit a category, change it here only.

`coarse_type` maps each fine-grained category onto the 4 coarse types the
rest of the app (frontend chips, dashboard charts, segregation guide,
waste_categories.type check constraint) already understands, so this
integration slots into the existing architecture instead of requiring it
to be redesigned.
"""

CATEGORIES = {
    "Fruit Peels": {
        "coarse_type": "compostable",
        "biodegradable": True,
        "compostable": True,
        "estimated_compost_time": "2-4 weeks",
        "disposal_instruction": "Add to your compost bin or home compost pile.",
    },
    "Vegetable Waste": {
        "coarse_type": "compostable",
        "biodegradable": True,
        "compostable": True,
        "estimated_compost_time": "2-4 weeks",
        "disposal_instruction": "Add to your compost bin or home compost pile.",
    },
    "Food Scraps": {
        "coarse_type": "compostable",
        "biodegradable": True,
        "compostable": True,
        "estimated_compost_time": "3-6 weeks",
        "disposal_instruction": "Compost if your bin accepts cooked food; otherwise use municipal organic waste collection.",
    },
    "Eggshells": {
        "coarse_type": "compostable",
        "biodegradable": True,
        "compostable": True,
        "estimated_compost_time": "1-2 years (crush to speed this up)",
        "disposal_instruction": "Crush before composting to help them break down faster.",
    },
    "Tea/Coffee Waste": {
        "coarse_type": "compostable",
        "biodegradable": True,
        "compostable": True,
        "estimated_compost_time": "2-4 weeks",
        "disposal_instruction": "Compost grounds/leaves directly; paper tea bags can go in too (remove staples).",
    },
    "Dry Leaves": {
        "coarse_type": "compostable",
        "biodegradable": True,
        "compostable": True,
        "estimated_compost_time": "6-12 months",
        "disposal_instruction": "Great 'brown' material for balancing a compost pile's moisture.",
    },
    "Garden Waste": {
        "coarse_type": "compostable",
        "biodegradable": True,
        "compostable": True,
        "estimated_compost_time": "2-6 months",
        "disposal_instruction": "Compost or use municipal green-waste collection for larger trimmings.",
    },
    "Paper": {
        "coarse_type": "recyclable",
        "biodegradable": True,
        "compostable": False,
        "estimated_compost_time": "N/A — recycle instead",
        "disposal_instruction": "Keep dry and place in your paper/cardboard recycling bin.",
    },
    "Plastic": {
        "coarse_type": "recyclable",
        "biodegradable": False,
        "compostable": False,
        "estimated_compost_time": "N/A — does not compost",
        "disposal_instruction": "Rinse and place in your plastics recycling bin; check the resin code for local rules.",
    },
    "Glass": {
        "coarse_type": "recyclable",
        "biodegradable": False,
        "compostable": False,
        "estimated_compost_time": "N/A — does not compost",
        "disposal_instruction": "Rinse and recycle; check whether your area separates glass by color.",
    },
    "Metal": {
        "coarse_type": "recyclable",
        "biodegradable": False,
        "compostable": False,
        "estimated_compost_time": "N/A — does not compost",
        "disposal_instruction": "Rinse and place in your metal/cans recycling bin.",
    },
    "Hazardous": {
        "coarse_type": "hazardous",
        "biodegradable": False,
        "compostable": False,
        "estimated_compost_time": "N/A",
        "disposal_instruction": "Do not place in regular bins — take to a designated hazardous waste collection point.",
    },
    "Other": {
        "coarse_type": "landfill",
        "biodegradable": False,
        "compostable": False,
        "estimated_compost_time": "Unknown",
        "disposal_instruction": "Could not confidently identify this item — dispose of via general waste and check local guidance.",
    },
}

CLASS_NAMES = list(CATEGORIES.keys())  # canonical label order for a freshly-trained model


def get_reference(category_name):
    """Looks up reference data by name, falling back to 'Other' for anything unrecognized
    (e.g. a label from a Teachable Machine export that doesn't match our list)."""
    return CATEGORIES.get(category_name, CATEGORIES["Other"])
