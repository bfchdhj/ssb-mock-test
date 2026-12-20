"""Lightweight keyword-based subject/topic tagging for SSB-style questions.

Runs instantly offline; tags can be corrected by the admin in the review screen.
"""
import re

TAXONOMY: dict[str, dict[str, list[str]]] = {
    "Mathematics": {
        "Arithmetic": ["percent", "percentage", "profit", "loss", "simple interest", "compound interest",
                       "ratio", "proportion", "average", "speed", "train", "time and work", "pipes", "discount"],
        "Algebra": ["equation", "polynomial", "quadratic", "roots", "factor", "logarithm", "log", "matrix",
                    "determinant", "sequence", "progression", "a.p", "g.p"],
        "Geometry & Mensuration": ["triangle", "circle", "angle", "area", "perimeter", "radius", "diameter",
                                   "volume", "cylinder", "cone", "sphere", "rectangle", "square", "polygon"],
        "Trigonometry": ["sin", "cos", "tan", "cot", "sec", "cosec", "trigonometric", "elevation", "depression"],
        "Calculus": ["derivative", "differentiate", "integral", "integrate", "limit", "maxima", "minima"],
        "Statistics & Probability": ["mean", "median", "mode", "probability", "variance", "standard deviation", "dice", "coin"],
    },
    "English": {
        "Vocabulary": ["synonym", "antonym", "meaning", "opposite", "one word", "idiom", "phrase", "spelling"],
        "Grammar": ["error", "grammatical", "tense", "preposition", "article", "fill in the blank", "voice",
                    "narration", "direct speech", "indirect speech", "verb", "noun", "adjective"],
        "Comprehension": ["passage", "comprehension", "author", "paragraph"],
        "Sentence Arrangement": ["rearrange", "jumbled", "sentence improvement", "ordering"],
    },
    "Reasoning": {
        "Series": ["series", "next number", "next term", "missing number", "sequence"],
        "Coding-Decoding": ["coded", "code language", "coding"],
        "Analogy & Classification": ["analogy", "odd one out", "related to", "classification"],
        "Directions": ["north", "south", "east", "west", "direction", "facing"],
        "Blood Relations": ["father", "mother", "brother", "sister", "son", "daughter", "uncle", "relation"],
    },
    "Physics": {
        "Mechanics": ["force", "velocity", "acceleration", "newton", "momentum", "friction", "gravity",
                      "gravitational", "mass", "weight", "pressure", "work done"],
        "Energy & Heat": ["energy", "heat", "temperature", "thermal", "calorie", "joule", "power"],
        "Electricity & Magnetism": ["current", "voltage", "resistance", "ohm", "circuit", "magnet", "magnetic", "electric"],
        "Optics & Waves": ["lens", "mirror", "light", "refraction", "reflection", "wave", "sound", "frequency", "echo"],
    },
    "Chemistry": {
        "General Chemistry": ["atom", "molecule", "element", "compound", "periodic", "valency", "isotope", "atomic"],
        "Acids, Bases & Salts": ["acid", "base", "salt", "ph", "alkali", "neutralisation", "neutralization"],
        "Metals & Reactions": ["metal", "oxide", "reaction", "oxidation", "reduction", "alloy", "corrosion", "rust"],
        "Everyday Chemistry": ["soap", "detergent", "fertiliser", "fertilizer", "cement", "glass", "plastic", "fuel"],
    },
    "Biology": {
        "Human Body & Health": ["blood", "heart", "kidney", "liver", "organ", "vitamin", "disease", "deficiency",
                                "hormone", "gland", "bone", "nutrition"],
        "Cell & Genetics": ["cell", "gene", "dna", "chromosome", "protein", "enzyme"],
        "Plants & Ecology": ["plant", "photosynthesis", "ecosystem", "food chain", "species", "forest"],
        "Microorganisms": ["bacteria", "virus", "fungi", "vaccine", "infection"],
    },
    "History": {
        "Ancient India": ["harappa", "indus", "vedic", "maurya", "ashoka", "gupta", "buddha", "mahavira"],
        "Medieval India": ["mughal", "akbar", "sultanate", "babur", "shivaji", "maratha", "vijayanagara"],
        "Modern India & Freedom Struggle": ["british", "revolt", "1857", "gandhi", "congress", "freedom",
                                            "independence", "movement", "viceroy", "governor-general", "nehru"],
        "World History": ["world war", "french revolution", "renaissance", "napoleon"],
    },
    "Geography": {
        "Physical Geography": ["mountain", "plateau", "volcano", "earthquake", "ocean", "latitude", "longitude",
                               "atmosphere", "climate", "monsoon", "soil", "desert"],
        "Indian Geography": ["river", "himalaya", "ganga", "state of india", "dam", "national park", "tribe"],
        "World Geography": ["continent", "capital", "strait", "country", "largest", "longest"],
    },
    "Polity": {
        "Constitution": ["constitution", "article", "amendment", "fundamental rights", "preamble",
                         "directive principles", "fundamental duties", "schedule"],
        "Governance": ["parliament", "lok sabha", "rajya sabha", "president", "prime minister", "governor",
                       "supreme court", "high court", "election", "speaker", "panchayat"],
    },
    "Economy": {
        "Indian Economy": ["gdp", "inflation", "bank", "rbi", "budget", "tax", "gst", "fiscal", "monetary",
                           "economy", "niti", "poverty", "five year plan", "repo"],
    },
    "Defence & Current Affairs": {
        "Armed Forces": ["army", "navy", "air force", "regiment", "rank", "commission", "missile", "aircraft",
                         "submarine", "tank", "warship", "exercise", "operation", "defence", "defense", "nda", "ima"],
        "Current Affairs": ["summit", "award", "isro", "satellite", "olympic", "championship", "2024", "2025", "2026",
                            "appointed", "launched", "scheme"],
    },
}

DEFAULT_SUBJECT = "General Knowledge"
DEFAULT_TOPIC = "General"

_COMPILED = {
    subject: {
        topic: [re.compile(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])") for k in kws]
        for topic, kws in topics.items()
    }
    for subject, topics in TAXONOMY.items()
}

SUBJECTS = list(TAXONOMY) + [DEFAULT_SUBJECT]


def classify(text: str, options: list[str] | None = None) -> tuple[str, str]:
    haystack = (text + " " + " ".join(options or [])).lower()
    best = (0, DEFAULT_SUBJECT, DEFAULT_TOPIC)
    for subject, topics in _COMPILED.items():
        for topic, patterns in topics.items():
            # question text counts double compared to option text
            hits = sum(2 if p.search(text.lower()) else (1 if p.search(haystack) else 0) for p in patterns)
            if hits > best[0]:
                best = (hits, subject, topic)
    return best[1], best[2]
