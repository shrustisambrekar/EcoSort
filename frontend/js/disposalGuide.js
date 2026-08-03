/* ============================================================
   DISPOSAL GUIDE DATA MAPPING ENGINE
   Provides dynamic disposal guidance (where, do, avoid, impact)
   for all EcoSort waste categories.
   ============================================================ */

const disposalGuide = {
  organic: {
    icon: "🌱",
    where: "Compost Bin",
    do: "Add fruit peels to compost to create natural fertilizer.",
    avoid: "Do not put organic waste inside plastic bags.",
    impact: "Composting returns nutrients to soil and reduces landfill waste."
  },
  plastic: {
    icon: "♻️",
    where: "Plastic Recycling Bin",
    do: "Rinse and recycle after removing leftover contents.",
    avoid: "Do not burn or mix with compost.",
    impact: "Recycling reduces plastic pollution and conserves raw petroleum resources."
  },
  paper: {
    icon: "📄",
    where: "Paper & Cardboard Recycling Bin",
    do: "Keep paper clean and dry, flatten boxes before recycling.",
    avoid: "Do not recycle greasy or food-stained paper.",
    impact: "Recycling paper conserves trees, water, and reduces landfill methane."
  },
  glass: {
    icon: "🍾",
    where: "Glass Recycling Bin",
    do: "Rinse clean and separate glass containers by color.",
    avoid: "Do not break glass bottles before disposal or mix with ceramics.",
    impact: "Glass is 100% infinitely recyclable without loss of quality."
  },
  metal: {
    icon: "🥫",
    where: "Metal Recycling Bin",
    do: "Rinse metal cans and crush aluminium items to save space.",
    avoid: "Do not mix hazardous aerosol cans with regular metal scrap.",
    impact: "Recycling aluminium saves 95% of the energy needed to make new metal."
  },
  electronics: {
    icon: "💻",
    where: "E-Waste Collection Center",
    do: "Remove batteries, wipe personal data, and drop off at certified centers.",
    avoid: "Never throw electronics into general household waste bins.",
    impact: "Prevents toxic heavy metals like lead and mercury from polluting water."
  },
  hazardous: {
    icon: "⚠️",
    where: "Hazardous Waste Facility",
    do: "Seal in original containers and deliver to safe hazardous waste sites.",
    avoid: "Do not pour chemicals down drains or toss in regular trash.",
    impact: "Protects soil, rivers, and wildlife from toxic contamination."
  },
  textile: {
    icon: "🧵",
    where: "Textile Recycling / Clothing Donation Bin",
    do: "Clean fabrics before donating or dropping off for fabric recycling.",
    avoid: "Do not discard usable clothing in general landfill trash.",
    impact: "Extends fabric lifespan and conserves massive amounts of water."
  },
  default: {
    icon: "🗑️",
    where: "General Waste Bin",
    do: "Check local municipal portal for specific material sorting instructions.",
    avoid: "Do not mix unknown composite waste with clean recyclable streams.",
    impact: "Proper waste sorting keeps recycling streams clean and efficient."
  }
};

/**
 * Returns dynamic disposal recommendation object based on category or label.
 * @param {string} category 
 * @param {string} label 
 * @returns {object} { icon, where, do, avoid, impact }
 */
function getDisposalGuide(category = "", label = "") {
  const cat = String(category).toLowerCase();
  const lbl = String(label).toLowerCase();

  if (cat.includes("organic") || cat.includes("compost") || lbl.includes("peel") || lbl.includes("food") || lbl.includes("fruit") || lbl.includes("vegetable") || lbl.includes("leaves")) {
    return disposalGuide.organic;
  }
  if (cat.includes("plastic") || lbl.includes("plastic") || lbl.includes("bottle") || lbl.includes("bag")) {
    return disposalGuide.plastic;
  }
  if (cat.includes("paper") || cat.includes("cardboard") || lbl.includes("paper") || lbl.includes("cardboard") || lbl.includes("newspaper") || lbl.includes("box")) {
    return disposalGuide.paper;
  }
  if (cat.includes("glass") || lbl.includes("glass") || lbl.includes("bottle") || lbl.includes("jar")) {
    return disposalGuide.glass;
  }
  if (cat.includes("metal") || lbl.includes("metal") || lbl.includes("can") || lbl.includes("aluminum") || lbl.includes("steel")) {
    return disposalGuide.metal;
  }
  if (cat.includes("electronic") || cat.includes("e-waste") || lbl.includes("phone") || lbl.includes("laptop") || lbl.includes("charger")) {
    return disposalGuide.electronics;
  }
  if (cat.includes("hazardous") || lbl.includes("battery") || lbl.includes("chemical") || lbl.includes("light bulb")) {
    return disposalGuide.hazardous;
  }
  if (cat.includes("textile") || lbl.includes("clothes") || lbl.includes("fabric") || lbl.includes("shoes")) {
    return disposalGuide.textile;
  }

  return disposalGuide.default;
}

if (typeof window !== "undefined") {
  window.disposalGuide = disposalGuide;
  window.getDisposalGuide = getDisposalGuide;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { disposalGuide, getDisposalGuide };
}
