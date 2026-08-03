"""
Centralized Waste Recommendation Engine.

Single source of truth for 27+ waste types with rich, actionable disposal guidance:
- category & coarse_type
- compostable & biodegradable status
- disposal bin & icon
- badge icon & badge color
- disposal_summary (clean 1-sentence explanation)
- step-by-step instructions ("What You Should Do")
- warnings ("Avoid Doing This")
- environmental impact tip
- estimated decomposition time
- recycling tips
- educational eco facts & facts pool for dynamic rotation
"""

import random

RECOMMENDATIONS = {
    "Plastic Bottle": {
        "label": "Plastic Bottle",
        "category": "Plastic",
        "coarse_type": "recyclable",
        "badge_icon": "♻️",
        "badge_color": "#3b82f6",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Plastic Recycling Bin",
        "disposal_icon": "🟦",
        "disposal_summary": "Rinse and recycle the bottle to reduce plastic waste and support reuse.",
        "instructions": [
            "Empty contents completely",
            "Rinse with clean water",
            "Remove cap or crush bottle to save space",
            "Place into Plastic Recycling Bin"
        ],
        "avoid": [
            "Do not compost plastic bottles",
            "Do not burn plastic (releases toxic fumes)",
            "Do not litter or dump in water bodies",
            "Do not mix with organic food waste"
        ],
        "environmental_tip": "Recycling plastic conserves raw petroleum materials and reduces landfill accumulation.",
        "decomposition_time": "450 years",
        "recycling_tips": [
            "Remove labels if possible",
            "Empty and rinse before recycling",
            "Crush bottle to maximize bin space"
        ],
        "eco_fact": "Recycling one plastic bottle saves enough energy to power a 60W light bulb for up to 6 hours.",
        "facts_pool": [
            "Recycling one plastic bottle saves enough energy to power a 60W light bulb for up to 6 hours.",
            "Over 8 million tons of plastic enter our oceans each year; recycling directly reduces this marine threat.",
            "Plastic bottles take up to 450 years to decompose in landfills."
        ]
    },
    "Plastic Bag": {
        "label": "Plastic Bag",
        "category": "Plastic",
        "coarse_type": "recyclable",
        "badge_icon": "🛍️",
        "badge_color": "#3b82f6",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Plastic Film Drop-off Bin",
        "disposal_icon": "🟦",
        "disposal_summary": "Return to retail plastic bag drop-off points to prevent microplastic pollution.",
        "instructions": [
            "Ensure bag is completely empty and dry",
            "Bundle soft plastic bags together",
            "Take to retail store plastic bag drop-off point"
        ],
        "avoid": [
            "Do not put soft plastic bags in curbside bins (they jam sorting machinery)",
            "Do not burn plastic bags",
            "Do not litter outdoors"
        ],
        "environmental_tip": "Plastic bag recycling prevents marine ingestion and reduces microplastic contamination.",
        "decomposition_time": "10–20 years",
        "recycling_tips": [
            "Stuff multiple plastic bags inside one bag for neat drop-off",
            "Keep bags clean and dry",
            "Reuse bags for shopping whenever possible"
        ],
        "eco_fact": "An average plastic bag is used for only 12 minutes, but stays in the environment for up to 20 years.",
        "facts_pool": [
            "An average plastic bag is used for only 12 minutes, but stays in the environment for up to 20 years.",
            "Using reusable bags saves hundreds of single-use plastic bags per person every year."
        ]
    },
    "Glass Bottle": {
        "label": "Glass Bottle",
        "category": "Glass",
        "coarse_type": "recyclable",
        "badge_icon": "🍾",
        "badge_color": "#8b5cf6",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Glass Recycling Bin",
        "disposal_icon": "🟪",
        "disposal_summary": "Recycle separately so the glass can be reused without creating extra waste.",
        "instructions": [
            "Empty all liquid contents",
            "Rinse bottle with clean water",
            "Separate metal or plastic cap",
            "Place in designated Glass Recycling Bin"
        ],
        "avoid": [
            "Do not break glass bottles before disposal",
            "Do not mix broken glass with regular recycling",
            "Do not compost glass"
        ],
        "environmental_tip": "Glass can be recycled infinitely without losing quality or purity.",
        "decomposition_time": "Over 1 million years",
        "recycling_tips": [
            "Do not intentionally break bottles",
            "Remove metal caps or corks",
            "Separate by color if required by local facility"
        ],
        "eco_fact": "Recycling 1 ton of glass saves over 1.1 tons of natural raw materials including sand and limestone.",
        "facts_pool": [
            "Recycling 1 ton of glass saves over 1.1 tons of natural raw materials including sand and limestone.",
            "Glass containers are 100% recyclable and can be reused endlessly without loss of purity."
        ]
    },
    "Glass Jar": {
        "label": "Glass Jar",
        "category": "Glass",
        "coarse_type": "recyclable",
        "badge_icon": "🫙",
        "badge_color": "#8b5cf6",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Glass Recycling Bin",
        "disposal_icon": "🟪",
        "disposal_summary": "Rinse clean and place in glass recycling so it can be endlessly recycled.",
        "instructions": [
            "Scrape out remaining food residue",
            "Rinse thoroughly with water",
            "Remove metal or plastic lid",
            "Place into Glass Recycling Bin"
        ],
        "avoid": [
            "Do not leave food inside the jar",
            "Do not mix cookware (Pyrex) glass with container glass",
            "Do not break glass"
        ],
        "environmental_tip": "Recycling glass jars saves energy because melted cullet melts at a lower temperature than raw sand.",
        "decomposition_time": "Over 1 million years",
        "recycling_tips": [
            "Rinse clean before recycling",
            "Reuse jars for home pantry storage",
            "Recycle metal lids separately in metal bin"
        ],
        "eco_fact": "Glass is 100% recyclable and can be recycled endlessly without quality degradation.",
        "facts_pool": [
            "Glass is 100% recyclable and can be recycled endlessly without quality degradation.",
            "Recycling a glass jar saves enough energy to run a computer for 25 minutes."
        ]
    },
    "Paper": {
        "label": "Paper",
        "category": "Paper",
        "coarse_type": "recyclable",
        "badge_icon": "📄",
        "badge_color": "#64748b",
        "compostable": False,
        "biodegradable": True,
        "disposal_bin": "Paper Recycling Bin",
        "disposal_icon": "⚪",
        "disposal_summary": "Keep it dry and recycle it to save resources and reduce waste.",
        "instructions": [
            "Keep paper clean and dry",
            "Remove plastic wrappers or heavy tape",
            "Flatten paper sheets",
            "Place in Paper Recycling Bin"
        ],
        "avoid": [
            "Do not recycle paper contaminated with food grease or oil",
            "Do not mix with wet organic waste",
            "Do not burn indoors"
        ],
        "environmental_tip": "Recycling 1 ton of paper saves 17 mature trees, 7,000 gallons of water, and 4,000 kWh of electricity.",
        "decomposition_time": "2–6 weeks",
        "recycling_tips": [
            "Shred confidential papers",
            "Keep clean and dry",
            "Flatten pages"
        ],
        "eco_fact": "Recycling paper uses 70% less energy than making paper from virgin wood pulp.",
        "facts_pool": [
            "Recycling paper uses 70% less energy than making paper from virgin wood pulp.",
            "Recycling 1 ton of paper saves 17 mature trees and 7,000 gallons of water."
        ]
    },
    "Newspaper": {
        "label": "Newspaper",
        "category": "Paper",
        "coarse_type": "recyclable",
        "badge_icon": "📰",
        "badge_color": "#64748b",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Paper Recycling Bin",
        "disposal_icon": "⚪",
        "disposal_summary": "Keep dry for paper recycling or shred to add carbon to your compost.",
        "instructions": [
            "Remove plastic sleeves or rubber bands",
            "Keep dry if placing in recycling bin",
            "Shred or tear if using in compost pile as carbon material",
            "Place in Paper Recycling Bin"
        ],
        "avoid": [
            "Do not mix wet or soiled newspaper in paper recycling",
            "Do not burn printed paper outside controlled areas"
        ],
        "environmental_tip": "Newspaper fibers can be recycled 5 to 7 times into new newsprint or paper towels.",
        "decomposition_time": "2–6 weeks",
        "recycling_tips": [
            "Bundle newspapers together",
            "Can be shredded for composting or garden mulch"
        ],
        "eco_fact": "If all newspapers were recycled, over 250 million trees could be saved each year!",
        "facts_pool": [
            "If all newspapers were recycled, over 250 million trees could be saved each year!",
            "Newspaper print ink today is predominantly soy-based and non-toxic."
        ]
    },
    "Cardboard": {
        "label": "Cardboard",
        "category": "Paper",
        "coarse_type": "recyclable",
        "badge_icon": "📦",
        "badge_color": "#d97706",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Cardboard Recycling Bin",
        "disposal_icon": "⚪",
        "disposal_summary": "Flatten and keep dry to support paper recycling and save forest resources.",
        "instructions": [
            "Remove plastic packing tape and shipping labels",
            "Flatten boxes completely to save space",
            "Keep dry",
            "Place in Cardboard Recycling Bin"
        ],
        "avoid": [
            "Do not recycle greasy pizza boxes (compost grease-free parts only)",
            "Do not leave cardboard boxes outdoors in rain"
        ],
        "environmental_tip": "Recycling cardboard uses 75% of the energy required to make new cardboard from scratch.",
        "decomposition_time": "2–3 months",
        "recycling_tips": [
            "Break down and flatten boxes",
            "Remove plastic bubble wrap inside",
            "Keep dry"
        ],
        "eco_fact": "Over 90% of all products shipped in the US are packaged in cardboard.",
        "facts_pool": [
            "Over 90% of all products shipped in the US are packaged in cardboard.",
            "Recycling corrugated cardboard saves valuable landfill space and tree fiber."
        ]
    },
    "Aluminum Can": {
        "label": "Aluminum Can",
        "category": "Metal",
        "coarse_type": "recyclable",
        "badge_icon": "🥫",
        "badge_color": "#eab308",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Metal Recycling Bin",
        "disposal_icon": "🟨",
        "disposal_summary": "Rinse and crush to save energy and return valuable metal into production.",
        "instructions": [
            "Empty beverage or liquid",
            "Rinse with water",
            "Crush can to save space",
            "Place in Metal Recycling Bin"
        ],
        "avoid": [
            "Do not throw in general trash",
            "Do not leave food or liquid inside",
            "Do not incinerate"
        ],
        "environmental_tip": "Recycling aluminum saves 95% of the energy required to produce it from raw bauxite ore.",
        "decomposition_time": "80–200 years",
        "recycling_tips": [
            "Crush cans to save bin space",
            "Rinse thoroughly",
            "Leave pop tabs attached"
        ],
        "eco_fact": "Recycling one aluminum can saves enough energy to power a TV for several hours.",
        "facts_pool": [
            "Recycling one aluminum can saves enough energy to power a TV for several hours.",
            "An aluminum can can be recycled and back on grocery shelves as a new can in as little as 60 days."
        ]
    },
    "Steel Can": {
        "label": "Steel Can",
        "category": "Metal",
        "coarse_type": "recyclable",
        "badge_icon": "🥫",
        "badge_color": "#eab308",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Metal Recycling Bin",
        "disposal_icon": "🟨",
        "disposal_summary": "Rinse clean and place in metal recycling to save raw iron ore and energy.",
        "instructions": [
            "Scrape out food residue",
            "Rinse clean",
            "Tuck lid inside can if sharp",
            "Place in Metal Recycling Bin"
        ],
        "avoid": [
            "Do not leave sharp raw edges exposed without safety precautions",
            "Do not put food-soiled cans into recycling bin"
        ],
        "environmental_tip": "Steel is the most recycled material on Earth; every ton recycled saves 2,500 lbs of iron ore.",
        "decomposition_time": "50 years",
        "recycling_tips": [
            "Rinse food residue",
            "Push lid inside the can",
            "Paper labels can usually stay on"
        ],
        "eco_fact": "Steel recycling saves 74% of the energy needed to produce steel from raw ore.",
        "facts_pool": [
            "Steel recycling saves 74% of the energy needed to produce steel from raw ore.",
            "Steel cans are magnetic, making them extremely easy to separate at recycling facilities."
        ]
    },
    "Food Waste": {
        "label": "Food Waste",
        "category": "Organic",
        "coarse_type": "compostable",
        "badge_icon": "🌱",
        "badge_color": "#22c55e",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Compost Bin",
        "disposal_icon": "🟩",
        "disposal_summary": "Add it to compost where it naturally breaks down into nutrient-rich soil.",
        "instructions": [
            "Separate non-compostable wrappers",
            "Place food scraps into organic green bin or compost pail",
            "Mix with dry leaves or carbon materials",
            "Maintain proper moisture level"
        ],
        "avoid": [
            "Do not put plastic wrappers in compost",
            "Avoid composting excessive meat/dairy in small home piles to prevent pests",
            "Do not dump in storm drains"
        ],
        "environmental_tip": "Composting organic waste diverts material from landfills, dramatically reducing methane gas emissions.",
        "decomposition_time": "2–4 weeks",
        "recycling_tips": [
            "Use a kitchen countertop caddy",
            "Add dry leaves/cardboard to balance nitrogen/carbon ratio"
        ],
        "eco_fact": "Food waste accounts for nearly 20% of landfill volume, emitting powerful greenhouse gases as it rots anaerobically.",
        "facts_pool": [
            "Food waste accounts for nearly 20% of landfill volume, emitting powerful greenhouse gases as it rots anaerobically.",
            "Composting turns kitchen scraps into rich soil conditioner full of beneficial microbes."
        ]
    },
    "Fruit Peel": {
        "label": "Fruit Peel",
        "category": "Organic",
        "coarse_type": "compostable",
        "badge_icon": "🌱",
        "badge_color": "#22c55e",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Compost Bin",
        "disposal_icon": "🟩",
        "disposal_summary": "Compost natural peels to enrich garden soil and eliminate landfill methane.",
        "instructions": [
            "Remove synthetic price stickers",
            "Chop large peels for faster breakdown",
            "Add to home compost pile or green bin"
        ],
        "avoid": [
            "Do not leave plastic price tags on fruit peels",
            "Do not throw into recycling bins"
        ],
        "environmental_tip": "Fruit peels decompose naturally into nutrient-rich humus that rejuvenates garden soil.",
        "decomposition_time": "2–5 weeks",
        "recycling_tips": [
            "Remove stickers first",
            "Chop citrus peels to speed composting",
            "Great nitrogen source"
        ],
        "eco_fact": "Organic fruit waste feeds soil microbes, reducing the need for chemical fertilizers.",
        "facts_pool": [
            "Organic fruit waste feeds soil microbes, reducing the need for chemical fertilizers.",
            "Citrus fruit peels can also be used to make eco-friendly household cleaners."
        ]
    },
    "Vegetable Waste": {
        "label": "Vegetable Waste",
        "category": "Organic",
        "coarse_type": "compostable",
        "badge_icon": "🌱",
        "badge_color": "#22c55e",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Compost Bin",
        "disposal_icon": "🟩",
        "disposal_summary": "Compost scraps to return vital nitrogen and nutrients back to garden soil.",
        "instructions": [
            "Collect vegetable scraps, stems, and skins",
            "Add to organic compost bin",
            "Mix green waste with brown carbon materials"
        ],
        "avoid": [
            "Do not mix plastic bags or twist ties with vegetable waste",
            "Do not dispose in plastic trash bags"
        ],
        "environmental_tip": "Vegetable waste returns vital nitrogen, potassium, and phosphorus directly back into agricultural soil.",
        "decomposition_time": "2–4 weeks",
        "recycling_tips": [
            "Can be used to make homemade vegetable stock before composting",
            "Chop thick stems"
        ],
        "eco_fact": "Vegetable scraps break down quickly in warm compost, generating natural heat that kills weed seeds.",
        "facts_pool": [
            "Vegetable scraps break down quickly in warm compost, generating natural heat that kills weed seeds.",
            "Vegetable composting reduces municipal solid waste transport emissions."
        ]
    },
    "Banana Peel": {
        "label": "Banana Peel",
        "category": "Organic",
        "coarse_type": "compostable",
        "badge_icon": "🌱",
        "badge_color": "#22c55e",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Compost Bin",
        "disposal_icon": "🟩",
        "disposal_summary": "Add it to compost where it naturally breaks down into nutrient-rich soil.",
        "instructions": [
            "Remove PLU price sticker",
            "Place in Compost Bin",
            "Mix with dry leaves or shredded paper",
            "Compost within 2–5 weeks"
        ],
        "avoid": [
            "Do not compost with plastic stickers attached",
            "Do not burn",
            "Do not litter",
            "Do not mix with plastic food packaging"
        ],
        "environmental_tip": "Composting organic waste like banana peels enriches soil with potassium and reduces landfill methane emissions.",
        "decomposition_time": "2–5 weeks",
        "recycling_tips": [
            "Chop peel into smaller bits for rapid breakdown",
            "Soak in water to create potassium-rich liquid fertilizer for house plants"
        ],
        "eco_fact": "Banana peels are exceptionally rich in potassium, calcium, and magnesium, making them superfood for garden soil.",
        "facts_pool": [
            "Banana peels are exceptionally rich in potassium, calcium, and magnesium, making them superfood for garden soil.",
            "A banana peel decomposes in just a few weeks under active composting conditions."
        ]
    },
    "Eggshell": {
        "label": "Eggshell",
        "category": "Organic",
        "coarse_type": "compostable",
        "badge_icon": "🌱",
        "badge_color": "#22c55e",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Compost Bin",
        "disposal_icon": "🟩",
        "disposal_summary": "Crush and add to compost or soil for natural calcium enrichment.",
        "instructions": [
            "Rinse remaining egg white if desired",
            "Crush shells into small pieces",
            "Add to compost bin or till directly into garden soil"
        ],
        "avoid": [
            "Do not throw whole uncrushed shells if you want fast decomposition",
            "Do not place in recycling bin"
        ],
        "environmental_tip": "Eggshells provide essential calcium carbonate to plants, preventing blossom end rot in tomatoes and peppers.",
        "decomposition_time": "1–2 years (crushed: 2–4 months)",
        "recycling_tips": [
            "Crush finely before adding to compost",
            "Bake and crush to make natural pest barrier for garden beds"
        ],
        "eco_fact": "Crushed eggshells provide vital calcium and deter soft-bodied garden pests like slugs.",
        "facts_pool": [
            "Crushed eggshells provide vital calcium and deter soft-bodied garden pests like slugs.",
            "Eggshell calcium carbonate neutralizes soil acidity naturally."
        ]
    },
    "Leaves": {
        "label": "Leaves",
        "category": "Organic",
        "coarse_type": "compostable",
        "badge_icon": "🌱",
        "badge_color": "#22c55e",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Compost Bin / Yard Waste Bin",
        "disposal_icon": "🟩",
        "disposal_summary": "Compost or use as yard mulch to protect soil and return natural nutrients.",
        "instructions": [
            "Collect fallen dry leaves",
            "Shred with lawnmower to speed decomposition",
            "Use as 'brown' carbon material in compost pile or mulch garden beds"
        ],
        "avoid": [
            "Do not burn leaves (causes severe air pollution and smog)",
            "Do not rake into storm gutters"
        ],
        "environmental_tip": "Leaf mulch protects soil from erosion, retains moisture, and feeds earthworms naturally.",
        "decomposition_time": "6–12 months",
        "recycling_tips": [
            "Shred leaves before composting",
            "Use as natural garden bed mulch to prevent weeds"
        ],
        "eco_fact": "Fallen leaves contain up to 80% of the nutrients a tree absorbs during the growing season.",
        "facts_pool": [
            "Fallen leaves contain up to 80% of the nutrients a tree absorbs during the growing season.",
            "Leaf composting generates nutrient-rich leaf mold ideal for seedling growth."
        ]
    },
    "Wood": {
        "label": "Wood",
        "category": "Organic",
        "coarse_type": "compostable",
        "badge_icon": "🪵",
        "badge_color": "#78350f",
        "compostable": True,
        "biodegradable": True,
        "disposal_bin": "Yard Waste Bin / Wood Drop-off",
        "disposal_icon": "🟩",
        "disposal_summary": "Chip for garden mulch or take clean wood to yard waste drop-off sites.",
        "instructions": [
            "Check if wood is untreated and paint-free",
            "Chop or chip into wood mulch/sawdust",
            "Dispose in yard waste bin or specialized wood recycling facility"
        ],
        "avoid": [
            "Do not compost pressure-treated, painted, or varnished wood (contains heavy metals/chemicals)",
            "Do not burn treated wood"
        ],
        "environmental_tip": "Recycling clean wood into woodchips prevents unnecessary deforestation and sequesters carbon.",
        "decomposition_time": "1–3 years",
        "recycling_tips": [
            "Ensure wood is free of nails and paint",
            "Chip for garden path mulch"
        ],
        "eco_fact": "Untreated wood waste can be ground into biomass fuel or animal bedding.",
        "facts_pool": [
            "Untreated wood waste can be ground into biomass fuel or animal bedding.",
            "Mulching wood conserves soil moisture and prevents weed invasion."
        ]
    },
    "Textile": {
        "label": "Textile",
        "category": "Textile",
        "coarse_type": "landfill",
        "badge_icon": "🧵",
        "badge_color": "#ec4899",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Textile Recycling Drop-off",
        "disposal_icon": "🟣",
        "disposal_summary": "Donate wearable clothes or use textile drop-off bins to divert fabric waste.",
        "instructions": [
            "Clean and wash fabric items",
            "If wearable, donate to local thrift or shelter",
            "If damaged, take to clothing recycling drop-off bin"
        ],
        "avoid": [
            "Do not throw reusable clothing in trash",
            "Do not put textiles in standard curbside recycling bins"
        ],
        "environmental_tip": "Donating or recycling textiles prevents fashion waste from clogging landfills and reduces water pollution.",
        "decomposition_time": "20–200 years (synthetic fabrics)",
        "recycling_tips": [
            "Repurpose old clothes into cleaning rags",
            "Donate clean garments",
            "Use textile drop-off bins"
        ],
        "eco_fact": "It takes over 2,700 liters of water to make a single cotton t-shirt!",
        "facts_pool": [
            "It takes over 2,700 liters of water to make a single cotton t-shirt!",
            "Nearly 85% of all textiles produced end up in landfill or burned every year."
        ]
    },
    "Shoes": {
        "label": "Shoes",
        "category": "Textile",
        "coarse_type": "landfill",
        "badge_icon": "👟",
        "badge_color": "#ec4899",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Shoe Recycling / Donation Bin",
        "disposal_icon": "🟣",
        "disposal_summary": "Donate usable pairs or recycle worn sneakers into athletic turf surfacing.",
        "instructions": [
            "Tie shoes together in pairs",
            "If in good condition, donate to community drive",
            "If worn out, drop in athletic shoe recycling programs"
        ],
        "avoid": [
            "Do not place in curbside recycling bins",
            "Do not throw away functional shoes"
        ],
        "environmental_tip": "Recycled sneakers can be ground up into athletic turf, playground surfacing, and running tracks.",
        "decomposition_time": "25–40 years",
        "recycling_tips": [
            "Pair shoes up before donating",
            "Look for specialized athletic shoe recycling initiatives"
        ],
        "eco_fact": "Over 300 million pairs of shoes are thrown into landfills every year.",
        "facts_pool": [
            "Over 300 million pairs of shoes are thrown into landfills every year.",
            "Recycle-a-shoe programs turn old soles into community playground rubber mats."
        ]
    },
    "Electronics": {
        "label": "Electronics",
        "category": "Electronic Waste",
        "coarse_type": "hazardous",
        "badge_icon": "💻",
        "badge_color": "#6366f1",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "E-Waste Recycling Center",
        "disposal_icon": "💻",
        "disposal_summary": "Recycle electronics properly to recover materials and prevent pollution.",
        "instructions": [
            "Remove batteries if removable",
            "Wipe personal data from digital storage",
            "Take to designated E-Waste collection facility or retail electronics drop-off"
        ],
        "avoid": [
            "Do not throw in household trash",
            "Do not break circuit boards or screens",
            "Do not incinerate"
        ],
        "environmental_tip": "E-waste contains valuable gold, silver, copper, and palladium that can be recovered and reused.",
        "decomposition_time": "1 million+ years (non-biodegradable)",
        "recycling_tips": [
            "Wipe data before disposal",
            "Recycle cables and power cords together",
            "Use certified e-waste recyclers"
        ],
        "eco_fact": "Recycling 1 million laptops saves the energy equivalent to electricity used by 3,600 US homes in a year.",
        "facts_pool": [
            "Recycling 1 million laptops saves the energy equivalent to electricity used by 3,600 US homes in a year.",
            "E-waste represents 2% of trash in landfills, but equals 70% of overall toxic waste."
        ]
    },
    "Mobile Phone": {
        "label": "Mobile Phone",
        "category": "Electronic Waste",
        "coarse_type": "hazardous",
        "badge_icon": "📱",
        "badge_color": "#6366f1",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "E-Waste Recycling Center",
        "disposal_icon": "💻",
        "disposal_summary": "Factory reset and drop off at e-waste centers to recover precious metals safely.",
        "instructions": [
            "Back up data and factory reset device",
            "Remove SIM card and memory cards",
            "Drop off at electronics store or e-waste recycling point"
        ],
        "avoid": [
            "Never throw mobile phones in regular trash (li-ion battery fire hazard)",
            "Do not puncture battery"
        ],
        "environmental_tip": "For every 1 million cell phones recycled, 35,000 lbs of copper, 772 lbs of silver, and 75 lbs of gold can be recovered.",
        "decomposition_time": "500+ years",
        "recycling_tips": [
            "Perform factory data reset",
            "Remove SIM card",
            "Trade-in or donate if still functional"
        ],
        "eco_fact": "There are more mobile phones on Earth than human beings, making e-waste recycling critical.",
        "facts_pool": [
            "There are more mobile phones on Earth than human beings, making e-waste recycling critical.",
            "Recycling 1 metric ton of smartphones yields 100 times more gold than 1 metric ton of gold ore."
        ]
    },
    "Laptop": {
        "label": "Laptop",
        "category": "Electronic Waste",
        "coarse_type": "hazardous",
        "badge_icon": "💻",
        "badge_color": "#6366f1",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "E-Waste Recycling Center",
        "disposal_icon": "💻",
        "disposal_summary": "Wipe personal data and take to e-waste centers to prevent heavy metal contamination.",
        "instructions": [
            "Back up all important files",
            "Perform hard drive wipe/format",
            "Take to certified e-waste recycler or manufacturer trade-in program"
        ],
        "avoid": [
            "Do not throw in curb trash",
            "Do not puncture lithium battery",
            "Do not dismantle without training"
        ],
        "environmental_tip": "Proper laptop recycling keeps lead, mercury, and flame retardants out of soil and groundwater.",
        "decomposition_time": "500+ years",
        "recycling_tips": [
            "Remove external accessories",
            "Wipe hard drive securely",
            "Trade in for credit if working"
        ],
        "eco_fact": "Over 70% of heavy metals in landfills come from improperly discarded electronic devices like laptops.",
        "facts_pool": [
            "Over 70% of heavy metals in landfills come from improperly discarded electronic devices like laptops.",
            "A refurbished laptop saves over 1,200 kg of raw materials used during manufacturing."
        ]
    },
    "Charger": {
        "label": "Charger",
        "category": "Electronic Waste",
        "coarse_type": "hazardous",
        "badge_icon": "🔌",
        "badge_color": "#6366f1",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "E-Waste Recycling Center",
        "disposal_icon": "💻",
        "disposal_summary": "Recycle e-waste cords to reclaim high-purity copper and eliminate standby waste.",
        "instructions": [
            "Bundle cord neatly",
            "Drop off at electronics recycler or retail cable collection box"
        ],
        "avoid": [
            "Do not put in curbside plastic recycling",
            "Do not burn cords (emits toxic PVC fumes)"
        ],
        "environmental_tip": "Recycling cables reclaims high-purity copper and reduces copper mining impacts.",
        "decomposition_time": "100–500 years",
        "recycling_tips": [
            "Bundle cables together",
            "Check if local electronics stores accept cable drop-offs"
        ],
        "eco_fact": "Unused chargers waste millions of kWh in standby power globally every year.",
        "facts_pool": [
            "Unused chargers waste millions of kWh in standby power globally every year.",
            "Standardizing universal USB-C chargers eliminates over 11,000 tons of e-waste annually."
        ]
    },
    "Battery": {
        "label": "Battery",
        "category": "Battery",
        "coarse_type": "hazardous",
        "badge_icon": "🔋",
        "badge_color": "#ef4444",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Battery Collection Center",
        "disposal_icon": "🔋",
        "disposal_summary": "Dispose safely to prevent harmful chemicals from polluting the environment.",
        "instructions": [
            "Tape battery terminals with clear tape to prevent short circuits",
            "Store in cool, dry container",
            "Take to designated battery collection site or retail drop-off"
        ],
        "avoid": [
            "Do not throw in household garbage or curbside recycling",
            "Do not crush, puncture, or heat",
            "Do not throw into fire (explosion hazard)"
        ],
        "environmental_tip": "Proper disposal prevents toxic heavy metals (lithium, cadmium, lead) from contaminating groundwater.",
        "decomposition_time": "100–500 years",
        "recycling_tips": [
            "Tape battery terminals before drop-off",
            "Keep lithium-ion batteries separated from household trash"
        ],
        "eco_fact": "A single improperly discarded battery can contaminate up to 600,000 liters of fresh water.",
        "facts_pool": [
            "A single improperly discarded battery can contaminate up to 600,000 liters of fresh water.",
            "Recycled batteries provide essential metals needed for electric vehicle manufacturing."
        ]
    },
    "Light Bulb": {
        "label": "Light Bulb",
        "category": "Hazardous",
        "coarse_type": "hazardous",
        "badge_icon": "💡",
        "badge_color": "#ef4444",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Hazardous Waste Facility",
        "disposal_icon": "⚠",
        "disposal_summary": "Take CFLs to hardware store recycling kiosks to capture mercury safely.",
        "instructions": [
            "Wrap bulb carefully to prevent breakage",
            "Take CFLs and fluorescent tubes to hardware store recycling kiosks",
            "Incandescent bulbs can go in regular waste if unbroken"
        ],
        "avoid": [
            "Do not break CFL bulbs (contains mercury vapor)",
            "Do not put fluorescent tubes in glass recycling bins"
        ],
        "environmental_tip": "Recycling CFL bulbs safely captures mercury so it cannot pollute air or waterways.",
        "decomposition_time": "Indefinite",
        "recycling_tips": [
            "Handle CFLs carefully to avoid mercury leaks",
            "Many hardware retailers accept bulbs for free"
        ],
        "eco_fact": "Switching to LED bulbs reduces household energy use by up to 80% compared to incandescent bulbs.",
        "facts_pool": [
            "Switching to LED bulbs reduces household energy use by up to 80% compared to incandescent bulbs.",
            "Fluorescent bulbs contain small amounts of mercury that must be reclaimed in specialized facilities."
        ]
    },
    "Medicine": {
        "label": "Medicine",
        "category": "Medical Waste",
        "coarse_type": "hazardous",
        "badge_icon": "🏥",
        "badge_color": "#ef4444",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "Medical Waste Facility / Pharmacy Take-Back",
        "disposal_icon": "🏥",
        "disposal_summary": "Drop off at pharmacy take-back kiosks to protect water supplies and public health.",
        "instructions": [
            "Keep medication in original packaging with personal info blacked out",
            "Take to pharmacy drug take-back kiosk or police department collection box",
            "If no program exists, mix with unpalatable substance in sealed bag before trash disposal"
        ],
        "avoid": [
            "Do NOT flush medications down the toilet or sink",
            "Do not leave accessible to children or pets",
            "Do not throw loose pills in trash"
        ],
        "environmental_tip": "Pharmacy take-back programs stop pharmaceuticals from contaminating aquatic ecosystems and drinking water supplies.",
        "decomposition_time": "Varies / Chemical persistent",
        "recycling_tips": [
            "Black out personal data on prescription bottles",
            "Use pharmacy take-back boxes"
        ],
        "eco_fact": "Flushing unused medicines pollutes rivers and harms fish and aquatic life.",
        "facts_pool": [
            "Flushing unused medicines pollutes rivers and harms fish and aquatic life.",
            "National prescription drug take-back days collect hundreds of tons of unused medicine safely each year."
        ]
    },
    "Sanitary Waste": {
        "label": "Sanitary Waste",
        "category": "Medical Waste",
        "coarse_type": "landfill",
        "badge_icon": "🩹",
        "badge_color": "#64748b",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "General Waste Bin",
        "disposal_icon": "⚫",
        "disposal_summary": "Wrap securely and place in general waste to prevent plumbing blockages.",
        "instructions": [
            "Wrap item securely in paper or dedicated disposal bag",
            "Place in general trash or sanitary waste bin",
            "Wash hands thoroughly after handling"
        ],
        "avoid": [
            "Do NOT flush sanitary items down toilets (causes severe pipe blockages)",
            "Do not place in recycling or compost bins"
        ],
        "environmental_tip": "Using biodegradable sanitary products reduces long-term landfill contamination.",
        "decomposition_time": "500 years (synthetic items)",
        "recycling_tips": [
            "Wrap securely before trash disposal",
            "Never flush in plumbing system"
        ],
        "eco_fact": "Flushed sanitary items are a leading cause of ocean plastic pollution and sewer blockages worldwide.",
        "facts_pool": [
            "Flushed sanitary items are a leading cause of ocean plastic pollution and sewer blockages worldwide.",
            "Switching to reusable or plastic-free alternatives prevents thousands of single-use sanitary items per person."
        ]
    },
    "Unknown Waste": {
        "label": "Unknown Waste",
        "category": "Landfill",
        "coarse_type": "landfill",
        "badge_icon": "❓",
        "badge_color": "#64748b",
        "compostable": False,
        "biodegradable": False,
        "disposal_bin": "General Waste Bin",
        "disposal_icon": "⚫",
        "disposal_summary": "Place in general waste if composite or check local city portal rules.",
        "instructions": [
            "Check item for material recycling symbols",
            "If composite material, place in General Waste",
            "Consult local municipal waste guidelines for specialized disposal"
        ],
        "avoid": [
            "When in doubt, do not contaminate recycling bins",
            "Do not burn unidentified waste"
        ],
        "environmental_tip": "Preventing bin contamination keeps recycling streams clean and efficient for entire communities.",
        "decomposition_time": "Unknown",
        "recycling_tips": [
            "Look for resin numbers (1-7) on plastics",
            "Check local city recycling portal"
        ],
        "eco_fact": "Wishcycling (throwing unknown items into recycling) causes entire truckloads of recyclable material to be sent to landfills.",
        "facts_pool": [
            "Wishcycling (throwing unknown items into recycling) causes entire truckloads of recyclable material to be sent to landfills.",
            "Sorting waste accurately at home doubles the efficiency of municipal recycling centers."
        ]
    }
}

ALIASES = {
    "fruit peels": "Fruit Peel",
    "fruit peel": "Fruit Peel",
    "vegetable waste": "Vegetable Waste",
    "food scraps": "Food Waste",
    "food waste": "Food Waste",
    "eggshells": "Eggshell",
    "eggshell": "Eggshell",
    "tea/coffee waste": "Food Waste",
    "dry leaves": "Leaves",
    "leaves": "Leaves",
    "garden waste": "Leaves",
    "wood": "Wood",
    "paper": "Paper",
    "newspaper": "Newspaper",
    "cardboard": "Cardboard",
    "plastic": "Plastic Bottle",
    "plastic bottle": "Plastic Bottle",
    "plastic bag": "Plastic Bag",
    "glass": "Glass Bottle",
    "glass bottle": "Glass Bottle",
    "glass jar": "Glass Jar",
    "metal": "Aluminum Can",
    "aluminum can": "Aluminum Can",
    "steel can": "Steel Can",
    "hazardous": "Battery",
    "battery": "Battery",
    "electronics": "Electronics",
    "mobile phone": "Mobile Phone",
    "laptop": "Laptop",
    "charger": "Charger",
    "light bulb": "Light Bulb",
    "medicine": "Medicine",
    "sanitary waste": "Sanitary Waste",
    "textile": "Textile",
    "shoes": "Shoes",
    "other": "Unknown Waste",
    "unknown waste": "Unknown Waste"
}


def get_recommendation(label: str) -> dict:
    """
    Looks up full disposal recommendation by label.
    Supports exact matches, case-insensitive alias lookup, and fallback to Unknown Waste.
    """
    if not label:
        return RECOMMENDATIONS["Unknown Waste"]

    if label in RECOMMENDATIONS:
        rec = dict(RECOMMENDATIONS[label])
    else:
        norm = label.strip().lower()
        matched_key = ALIASES.get(norm)
        if matched_key and matched_key in RECOMMENDATIONS:
            rec = dict(RECOMMENDATIONS[matched_key])
        else:
            rec = None
            for key in RECOMMENDATIONS:
                if key.lower() in norm or norm in key.lower():
                    rec = dict(RECOMMENDATIONS[key])
                    break
            if not rec:
                rec = dict(RECOMMENDATIONS["Unknown Waste"])

    if "facts_pool" in rec and rec["facts_pool"]:
        rec["eco_fact"] = random.choice(rec["facts_pool"])

    instructions = rec.get("instructions", [])
    avoid_list = rec.get("avoid", [])

    rec["disposal"] = {
        "where": rec.get("disposal_bin", "General Waste Bin"),
        "do": instructions[0] if instructions else "Rinse and place into designated bin.",
        "avoid": avoid_list[0] if avoid_list else "Do not litter or burn.",
        "impact": rec.get("environmental_tip", "Reduces waste accumulation and protects ecosystems.")
    }

    return rec
