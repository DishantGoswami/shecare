"""
health_content.py
==================
Editorial content for the Smart Health & Nutrition Guide.
Kept as plain Python data so it's trivial to expand or move into the
database later without touching route logic.
"""

PHASE_GUIDE = {
    "Menstrual": {
        "tagline": "Rest, replenish iron, keep warm.",
        "eat": [
            "Iron-rich foods: spinach, lentils, red meat, or fortified cereals",
            "Warm soups and broths to ease bloating",
            "Dark chocolate (magnesium helps cramps)",
            "Herbal teas: ginger or chamomile",
        ],
        "avoid": ["Excess salt (worsens bloating)", "Too much caffeine", "Alcohol"],
        "lifestyle": "Gentle movement like walking or restorative yoga; prioritize sleep.",
    },
    "Follicular": {
        "tagline": "Energy is rising — fuel fresh starts.",
        "eat": [
            "Fermented foods: yogurt, kimchi, sauerkraut (support gut + hormone balance)",
            "Lean proteins: chicken, eggs, tofu",
            "Fresh fruit and leafy greens for B-vitamins",
            "Nuts and seeds (flaxseed, pumpkin seed)",
        ],
        "avoid": ["Heavy, greasy foods that can sap energy"],
        "lifestyle": "Great phase for trying a new workout or tackling big projects.",
    },
    "Ovulatory": {
        "tagline": "Peak energy — support it, don't crash it.",
        "eat": [
            "Fiber-rich vegetables (broccoli, cauliflower) to help metabolize estrogen",
            "Antioxidant-rich berries",
            "Quinoa and whole grains",
            "Plenty of water — energy needs hydration",
        ],
        "avoid": ["Overly processed snacks"],
        "lifestyle": "Good window for high-intensity workouts or social plans.",
    },
    "Luteal": {
        "tagline": "Cravings rise — steady your blood sugar.",
        "eat": [
            "Complex carbs: sweet potato, brown rice (eases mood dips)",
            "Magnesium-rich foods: dark leafy greens, dark chocolate, almonds",
            "Calcium: yogurt, fortified plant milk (may reduce PMS symptoms)",
            "Herbal tea instead of extra coffee",
        ],
        "avoid": ["Excess sugar and salt (amplify bloating & mood swings)", "Too much alcohol"],
        "lifestyle": "Wind down workouts to moderate intensity; add extra sleep buffer.",
    },
}


# Actionable relief content, triggered dynamically when a user logs high pain.
PAIN_RELIEF = {
    "home_remedies": [
        "Apply a heating pad or hot water bottle to your lower abdomen or back for 15-20 minutes.",
        "Sip warm ginger or chamomile tea — both have natural anti-inflammatory properties.",
        "Gently massage the lower belly in circular motions with warm sesame or coconut oil.",
        "Stay hydrated; dehydration can intensify cramping.",
    ],
    "yoga_poses": [
        "Child's Pose (Balasana) — releases tension in the lower back.",
        "Cat-Cow (Marjaryasana-Bitilasana) — mobilizes the spine and eases cramping.",
        "Reclining Bound Angle (Supta Baddha Konasana) — relaxes the pelvic area.",
        "Legs-Up-The-Wall (Viparita Karani) — improves circulation and reduces bloating.",
    ],
    "otc_note": "Over-the-counter NSAIDs (like ibuprofen), taken as directed on the label, "
                "can help — but check with a pharmacist or doctor if you take other medication.",
    "doctor_warning": (
        "See a doctor if pain is sudden/severe, lasts beyond your period, comes with heavy "
        "bleeding (soaking a pad/tampon every hour), fever, or doesn't respond to usual relief. "
        "This app offers general wellness information only and is not a medical diagnosis."
    ),
}


def get_phase_content(phase: str) -> dict:
    return PHASE_GUIDE.get(phase, PHASE_GUIDE["Follicular"])


def get_pain_relief() -> dict:
    return PAIN_RELIEF
