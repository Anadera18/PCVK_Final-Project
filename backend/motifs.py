"""Curated reference data for the five motif classes supported by the API."""

MOTIFS = {
    "megamendung": {
        "slug": "megamendung",
        "name": "Megamendung",
        "origin": "Cirebon, West Java",
        "description": "A Cirebon batik design recognised by layered, flowing cloud forms. The repeated curves give the pattern a calm, continuous rhythm.",
        "colours": "Often blue; colours vary by design",
        "pattern": "Layered curved cloud bands",
        "short": "Curved cloud bands",
        "clue": "The model compares texture and colour with its learned examples.",
        "sources": [{"title": "Cirebon Batik - Indonesian Ministry of Foreign Affairs", "url": "https://kemlu.go.id/files/repositori/72970/ICC%20Newsletter%20West%20Java.pdf"}],
    },
    "parang": {
        "slug": "parang",
        "name": "Parang",
        "origin": "Yogyakarta, Java",
        "description": "A repeating diagonal design built from connected S-like forms. Parang belongs to the Javanese batik tradition and has many local variations.",
        "colours": "Varies by design",
        "pattern": "Repeating diagonal lines",
        "short": "Repeating diagonal lines",
        "clue": "The model compares texture and colour with its learned examples.",
        "sources": [{"title": "Batik Patterns of Indonesia", "url": "https://eeas.europa.eu/sites/default/files/documents/2024/EU-Indonesia%20Cooperation%202024-2025%20LR.pdf"}],
    },
    "celup": {
        "slug": "celup",
        "name": "Celup",
        "origin": "Indonesia; regional styles vary",
        "description": "Batik Celup uses dye-resist techniques that create bold colour fields, rings, and irregular transitions. Individual designs differ widely by maker and region.",
        "colours": "Often high-contrast and multicoloured",
        "pattern": "Dye-resist circles and irregular colour fields",
        "short": "Dye-resist colour patterns",
        "clue": "The model compares texture and colour with its learned examples.",
        "sources": [{"title": "Indonesian Batik - UNESCO", "url": "https://ich.unesco.org/en/RL/indonesian-batik-00170"}],
    },
    "lasem": {
        "slug": "lasem",
        "name": "Lasem",
        "origin": "Lasem, Central Java",
        "description": "Lasem batik is associated with the coastal town of Lasem. It is known for detailed decorative compositions and a long history of cultural exchange.",
        "colours": "Often red, blue, brown, and cream",
        "pattern": "Detailed floral and decorative compositions",
        "short": "Detailed coastal batik",
        "clue": "The model compares texture and colour with its learned examples.",
        "sources": [{"title": "Indonesian Batik - UNESCO", "url": "https://ich.unesco.org/en/RL/indonesian-batik-00170"}],
    },
    "sidomukti": {
        "slug": "sidomukti",
        "name": "Sidomukti",
        "origin": "Surakarta and Yogyakarta, Java",
        "description": "Sidomukti is a Javanese batik pattern family often arranged in ordered geometric panels. Designs vary, but commonly use symmetrical ornamental forms.",
        "colours": "Often brown, cream, and indigo; varies by design",
        "pattern": "Symmetrical geometric ornamental panels",
        "short": "Symmetrical ornamental panels",
        "clue": "The model compares texture and colour with its learned examples.",
        "sources": [{"title": "Indonesian Batik - UNESCO", "url": "https://ich.unesco.org/en/RL/indonesian-batik-00170"}],
    },
}


def get_motif(label: str):
    """Find the curated metadata for a predicted model label."""
    return MOTIFS.get(label.strip().lower())
