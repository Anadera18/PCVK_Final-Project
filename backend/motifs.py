"""Curated motif reference data returned alongside model predictions.

Descriptions summarize the project report and cited cultural references. The
Ceplok entry describes a pattern family, so it intentionally avoids claiming a
single regional origin.
"""

MOTIFS = {
    "parang": {
        "slug": "parang",
        "name": "Parang",
        "origin": "Yogyakarta, Java",
        "description": (
            "A repeating diagonal design built from connected S-like forms. "
            "Parang is part of the Yogyakarta batik tradition; individual "
            "variants can carry their own meanings and customary uses."
        ),
        "colours": "Varies by design",
        "pattern": "Repeating diagonal lines",
        "short": "Repeating diagonal lines",
        "clue": "The model compares the image's texture and colour with its learned examples.",
        "sources": [
            {
                "title": "Batik Patterns of Indonesia — EU–Indonesia Cooperation",
                "url": "https://eeas.europa.eu/sites/default/files/documents/2024/EU-Indonesia%20Cooperation%202024-2025%20LR.pdf",
            },
            {
                "title": "The Philosophical Values of Parang Rusak Gurdo",
                "url": "https://download.garuda.kemdikbud.go.id/article.php?article=1510815&title=NILAI+FILOSOFI+MOTIF+PARANG+RUSAK+GURDO+DALAM+TARI+BEDHAYA+HARJUNA+WIWAHA&val=488",
            },
        ],
    },
    "kawung": {
        "slug": "kawung",
        "name": "Kawung",
        "origin": "Yogyakarta, Java",
        "description": (
            "Four oval forms are arranged symmetrically around a centre. "
            "The design is associated with the sugar-palm fruit; interpretations "
            "in Javanese communities include purity and perfection."
        ),
        "colours": "Varies by design",
        "pattern": "Symmetrical oval forms",
        "short": "Symmetric oval forms",
        "clue": "The model compares the image's texture and colour with its learned examples.",
        "sources": [
            {
                "title": "The Kawung Motif in Traditional Yogyakarta Batik",
                "url": "https://ojs.badanbahasa.kemendikdasmen.go.id/jurnal/index.php/jurnal_ranah/article/view/5219",
            }
        ],
    },
    "megamendung": {
        "slug": "megamendung",
        "name": "Megamendung",
        "origin": "Cirebon, West Java",
        "description": (
            "A well-known Cirebon batik design with layered, flowing cloud shapes. "
            "It belongs to the Wadasan group associated with Cirebon's royal batik tradition."
        ),
        "colours": "Often blue; colour varies by design",
        "pattern": "Layered, curved cloud bands",
        "short": "Curved cloud bands",
        "clue": "The model compares the image's texture and colour with its learned examples.",
        "sources": [
            {
                "title": "Cirebon Batik — Indonesian Ministry of Foreign Affairs",
                "url": "https://kemlu.go.id/files/repositori/72970/ICC%20Newsletter%20West%20Java.pdf",
            }
        ],
    },
    "cendrawasih": {
        "slug": "cendrawasih",
        "name": "Cendrawasih",
        "origin": "Papua, Indonesia",
        "description": (
            "This motif depicts the cendrawasih, or bird of paradise, associated "
            "with Papua. It is used to express the region's natural and cultural identity."
        ),
        "colours": "Often colourful; varies by design",
        "pattern": "Bird and other organic forms",
        "short": "Floral and fauna shapes",
        "clue": "The model compares the image's texture and colour with its learned examples.",
        "sources": [
            {
                "title": "Bird of Paradise (Cendrawasih) Motif — iWareBatik",
                "url": "https://www.iwarebatik.org/burung-cendrawasih-eng/",
            }
        ],
    },
    "ceplok": {
        "slug": "ceplok",
        "name": "Ceplok",
        "origin": "Javanese batik tradition; regional designs vary",
        "description": (
            "Ceplok is a family of repeating geometric designs, often arranged "
            "symmetrically around a centre. Specific Ceplok designs may have "
            "different regional origins and meanings."
        ),
        "colours": "Varies by design",
        "pattern": "Repeating geometric rosettes",
        "short": "Geometric rosette",
        "clue": "The model compares the image's texture and colour with its learned examples.",
        "sources": [
            {
                "title": "The Philosophical Values of Parang Rusak Gurdo",
                "url": "https://download.garuda.kemdikbud.go.id/article.php?article=1510815&title=NILAI+FILOSOFI+MOTIF+PARANG+RUSAK+GURDO+DALAM+TARI+BEDHAYA+HARJUNA+WIWAHA&val=488",
            }
        ],
    },
}


def get_motif(label: str):
    """Find curated metadata for a model class label, if one exists."""
    return MOTIFS.get(label.strip().lower())
