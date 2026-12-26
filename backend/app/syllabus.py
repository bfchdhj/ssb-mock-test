"""Official exam syllabuses, used to show which part of the syllabus each question tests.

A question is matched by keywords. "!" marks a keyword that decides the unit almost by
itself (it counts three times); a final "*" also matches longer words ("cleav*" = cleavage).
"""
import re
from types import SimpleNamespace

from .classifier import classify
from .config import LAB_ASSISTANT_ZOOLOGY, MARK_CORRECT

OTHER_UNIT = "Other Zoology"

# unit -> (syllabus text, names that identify a whole paper by its title, topic -> keywords)
ZOOLOGY: dict[str, tuple[str, list[str], dict[str, list[str]]]] = {
    "Protozoa": ("Paramecium", ["paramecium"], {
        "Paramecium: general characters": ["!parameci*", "!protozoa*", "ciliate*", "protist*", "unicellular",
            "single-celled", "slipper", "microscope", "slide", "magnification", "stain", "wet mount", "pond"],
        "Paramecium: pellicle, cilia and movement": ["pellicle", "cilia", "ciliary", "cilium", "ectoplasm",
            "endoplasm", "trichocyst*", "locomotion", "moves", "movement", "axoneme", "basal bod*", "metachronal",
            "stimulus", "obstacle", "beat"],
        "Paramecium: nutrition": ["oral", "food vacuole*", "cytostome", "cytopharynx", "cytopyge", "cell mouth",
            "gullet", "feeding", "food", "digesti*", "undigested", "cyclosis"],
        "Paramecium: osmoregulation, respiration and excretion": ["!contractile vacuole*", "osmoregulat*",
            "radiating canal*", "osmosis", "selectively permeable", "gain water", "gas exchange", "nitrogenous", "excret*"],
        "Paramecium: nuclei and reproduction": ["!macronucle*", "!micronucle*", "!conjuga*", "!ex-conjugant",
            "!binary fission", "pronucle*", "reproduct*", "cyst", "polyploid", "amitosis", "autogamy"],
    }),
    "Porifera": ("Sycon", ["sycon"], {
        "Sycon": ["!sycon", "!porifera*", "!sponge*", "!oscul*", "!choanocyt*", "!spongocoel", "!spicule*",
                  "archaeocyt*", "!ostia", "canal system", "amphiblastula"],
    }),
    "Coelenterata": ("Aurelia", ["aurelia"], {
        "Aurelia": ["!aurelia", "!coelenterat*", "!cnidaria*", "!jelly fish", "!jellyfish", "!medusa*", "!ephyra",
                    "!scyphistoma", "!planula", "!nematocyst*", "!cnidoblast*", "strobil*", "semaeostom*", "rhopali*"],
    }),
    "Platyhelminthes": ("Fasciola", ["fasciola", "liver fluke"], {
        "Fasciola": ["!fasciola", "!platyhelminth*", "!fluke*", "!redia*", "!cercaria*", "!metacercaria*",
                     "!miracidi*", "!sporocyst*", "flame cell*", "tapeworm", "flatworm*"],
    }),
    "Nemathelminthes": ("Ascaris", ["ascaris"], {
        "Ascaris": ["!ascari*", "!nemathelminth*", "!nematod*", "!roundworm*", "rhabditiform", "pseudocoel*"],
    }),
    "Annelida": ("Leech", ["leech", "hirudinaria"], {
        "Leech": ["!leech*", "!hirudin*", "!annelid*", "annule*", "botryoidal", "nephridi*", "clitell*", "earthworm*"],
    }),
    "Arthropoda": ("Prawn", ["palaemon"], {
        "Prawn": ["!palaemon", "!arthropod*", "!antennule*", "!statocyst*", "!cephalothorax", "!hastate plate",
                  "!green gland*", "exoskeleton*", "chitin", "appendage*", "mandible*", "crustace*", "prawn", "insect"],
    }),
    "Mollusca": ("Pila", ["pila"], {
        "Pila": ["!pila", "!mollusc*", "!radula*", "!ctenidi*", "!osphradi*", "!operculum", "mantle", "snail", "torsion"],
    }),
    "Echinodermata": ("Starfish", ["starfish", "asterias"], {
        "Starfish": ["!starfish", "!asterias", "!echinoderm*", "!pedicellari*", "!tube feet", "!water vascular",
                     "!madreporite", "!bipinnaria", "!brachiolaria", "!dipleurula", "ambulacral"],
    }),
    "Chordata": ("Outline classification, protochordates, cyclostomes, fishes, Amphibia, Reptilia, Aves and Mammalia",
                 ["chordata", "chordates"], {
        "Protochordates and cyclostomes": ["!chordat*", "!protochordat*", "!herdmania", "!balanoglossus", "!acorn worm*",
            "!branchiostoma", "!amphioxus", "!petromyzon", "!cyclostom*", "!lamprey*", "!sea squirt", "!hemichordat*",
            "!notochord", "myxine"],
        "Fishes": ["!lung fish", "!lungfish", "!lepidosiren", "!coelacanth*", "!elasmobranch*", "!actinopterygii",
            "!sarcopterygii", "!holocephali", "!placoid", "swim bladder", "scoliodon"],
        "Amphibia and Reptilia": ["!amphibia", "!reptil*", "!snake*", "!lizard*", "!cobra", "!krait", "!viper",
            "!diapsid", "!sphenodon", "!heloderma", "!dicondylic", "crocodile*", "turtle*", "poisonous", "skull"],
        "Aves and Mammalia": ["!aves", "!feather*", "!pigeon*", "!bird*", "!ungulate*", "!mammalia", "!monotrem*",
            "!marsupial*", "!artiodactyla", "!perissodactyla", "!retrices", "pneumatic bone*", "egg-laying"],
    }),
    "Cytology": ("Prokaryotic and eukaryotic cells, ultrastructure of cell organelles, mitosis and meiosis",
                 ["cytology", "cell biology"], {
        "Cell types and organelles": ["!prokaryot*", "!eukaryot*", "!mitochondri*", "!golgi", "!lysosom*",
            "!endoplasmic reticulum", "!ribosome*", "!cell membrane", "!plasma membrane", "!organelle*", "!nucleolus",
            "!glycosylation", "centriole*", "cytoskeleton", "microscope*", "microtubule*", "living cells", "symporter",
            "active transport", "peroxisome*"],
        "Cell division": ["!mitosis", "!meiosis", "!cell cycle", "!cyclin", "!cdk*", "!prophase", "!metaphase",
            "!anaphase", "!telophase", "!crossing over", "!chiasma*", "!synap*", "s-phase", "g1", "spindle", "cell division"],
    }),
    "Genetics": ("Mendel's laws of inheritance", ["genetics", "mendel"], {
        "Mendel's laws of inheritance": ["!mendel*", "!inheritance", "!genotyp*", "!phenotyp*", "!monohybrid", "!dihybrid",
            "!test cross", "!allele*", "!heterozyg*", "!homozyg*", "!segregation", "!independent assortment", "f1", "f2",
            "selfed", "dominan*", "recessive", "pea plant*"],
    }),
    "Ecology": ("Ecosystem and its components, pond, grass and forest ecosystems, food chain, food web, trophic levels, "
                "light and temperature as ecological factors", ["ecology", "ecosystem"], {
        "Ecosystem and its components": ["!ecosystem*", "!ecolog*", "!wetland*", "!wet land*", "!ramsar", "biotic",
            "abiotic", "grassland", "forest", "homeostasis", "community", "productivity", "niche", "habitat"],
        "Food chain, food web and trophic levels": ["!food chain*", "!food web*", "!trophic", "!producer*",
            "!decomposer*", "!ecological pyramid*", "pyramid of", "primary consumer*", "energy flow", "10% law"],
        "Light and temperature": ["!homiotherm*", "!homeotherm*", "!poikilotherm*", "!bergmann*", "!allen's rule",
            "!photoperiod*", "!visible light", "!thermocline", "wave-length*", "stealing heat", "regulate their own temperature",
            "cooler region", "light", "temperature"],
    }),
    "Biochemistry and Molecular Biology": ("Proteins, carbohydrates, lipids, enzymes, structure of DNA and RNA, types of RNA",
                                           ["biochemistry", "molecular biology"], {
        "Proteins": ["!amino acid*", "!peptide bond*", "!keratin", "!alpha-helix", "!beta-pleated", "protein*",
                     "denaturation", "tertiary structure"],
        "Carbohydrates": ["!carbohydrate*", "!starch", "!glycogen", "!cellulose", "!amylose", "!sucrose", "!invert sugar",
                          "!glycosidic", "!polysaccharide*", "!monosaccharide*", "!chiral", "lactose", "maltose", "glucose", "iodine"],
        "Lipids": ["!lipid*", "!cholesterol", "!triglyceride*", "!fatty acid*", "!phospholipid*", "steroid*"],
        "Enzymes": ["!enzyme*", "!km", "!vmax", "!michaelis", "!coenzyme*", "!cofactor*", "!substrate", "!kinase",
                    "!thiokinase", "!ligase*", "!chymotrypsin", "inhibition", "nobel prize", "zymase", "urease",
                    "thiamine", "vitamin*"],
        "DNA and RNA": ["!dna", "!rna", "!mrna", "!trna", "!rrna", "!nucleotide*", "!nitrogenous base*", "!double helix",
                        "!genetic material", "!chargaff*", "!anticodon*", "purine*", "pyrimidine*", "transcription", "translation"],
    }),
    "Embryology": ("Spermatogenesis, oogenesis, sperm and ovum, fertilization, cleavage and developmental stages of frog",
                   ["embryology"], {
        "Gametes and fertilization": ["!spermatogenesis", "!oogenesis", "!sperm*", "!ovum", "!oocyte*", "!acrosom*",
            "!nebenkern", "!fertili?ation", "!zona pellucida", "!chemoattractant", "!polar bod*", "!capacitation", "egg"],
        "Cleavage and development of frog": ["!cleavage", "!blastul*", "!gastrul*", "!neurul*", "!yolk plug", "!blastopore",
            "!grey crescent", "!gray crescent", "!tadpole*", "!metamorphosis", "!morul*", "frog", "ectoderm", "mesoderm", "endoderm"],
    }),
    "Immunology": ("Types of antigens and antibody, antigen-antibody reaction", ["immunology"], {
        "Antigens and antibodies": ["!antigen*", "!antibod*", "!immunoglob*", "!hapten*", "!epitope*", "!paratope*",
            "!immun*", "!lymphocyte*", "!ig g", "!ig m", "!ig e", "!ig a", "!igg", "!igm", "!ige", "!iga", "hypersensitiv*",
            "adjuvant*", "mast cell*"],
        "Antigen-antibody reaction": ["!antigen-antibody", "!agglutinat*", "!precipitin", "!elisa", "!opsoni*",
            "!complement", "neutrali?ation", "precipitation"],
    }),
    "Economic Zoology": ("Fish and prawn culture in Odisha, sericulture, apiculture, honey bee, silk moth, economically important fishes",
                         ["economic zoology", "sericulture", "apiculture", "fisheries"], {
        "Fish and prawn culture": ["!fisher*", "!fish farming", "!fish culture", "!prawn culture", "!macrobrachium", "!penaeus",
            "!catla", "!labeo", "!rohu", "!mrigal", "!cat fish", "!catfish", "!tilapia*", "!surface feeder", "!aquacultur*",
            "!carp*", "!wallago", "salinity", "hatchery"],
        "Apiculture": ["!honey", "!honeybee*", "!apis", "!apicultur*", "!bee", "!bees", "!drone*", "!queen bee", "!royal jelly",
                       "!bee wax", "pollinat*"],
        "Sericulture": ["!silk*", "!sericultur*", "!bombyx", "!eri", "!tasar", "!muga", "!cocoon*", "!mulberry", "!philosamia",
                        "!antheraea", "moulting*"],
    }),
    "Physiology": ("Digestion, respiration, and structure and function of human heart, kidney and brain", ["physiology"], {
        "Digestion": ["!saliva*", "!gastric", "!stomach*", "!pancreatic juice", "!bile", "!parotid", "!intestin*", "!enterogastrone",
                      "!villi", "digesti*", "pepsin", "trypsin"],
        "Respiration": ["!lung", "!lungs", "!vital capacity", "!tidal volume", "!inhalation", "!exhalation", "!intercostal*",
                        "!oxygen dissociation", "!haemoglobin", "!hemoglobin", "!alveol*", "!bohr effect", "respirat*", "diaphragm"],
        "Heart and blood": ["!heart", "!cardiac", "!arrhythmia", "!ecg", "!ventricle*", "!auricle*", "!atrium", "!pacemaker",
                            "!erythrocyte*", "!leucocyte*", "!monocyte*", "bean shaped", "blood"],
        "Kidney": ["!kidney*", "!nephron*", "!glomerular", "!bowman*", "!henle*", "!urine", "!ultrafiltration", "filtered"],
        "Brain": ["!brain", "!cerebr*", "!cerebell*", "!hypothalam*", "!medulla oblongata", "!occipital", "!frontal lobe",
                  "!temporal lobe", "!parietal lobe", "neuron*"],
    }),
    "Endocrinology": ("Structure and function of mammalian pituitary, adrenal, thyroid and pancreas", ["endocrinology"], {
        "Pituitary": ["!pituitary", "!tsh", "!fsh", "!lh", "!acth", "!oxytocin", "!vasopressin", "!prolactin", "!growth hormone",
                      "!adh"],
        "Adrenal": ["!adrenal*", "!aldosterone", "!cortisol", "!corticosterone", "!cushing*", "!addison*", "!epinephrine",
                    "!norepinephrine", "!medullary hormone*", "catecholamine*"],
        "Thyroid": ["!thyroid*", "!thyroxin*", "!goitre", "!goiter", "!myxoedema", "!cretinism", "!gull's disease", "calcitonin"],
        "Pancreas": ["!insulin", "!glucagon", "!islets", "!langerhans", "!diabetes", "pancreas"],
        "Hormones: general": ["!hormone*", "!endocrin*"],
    }),
}

SYLLABUSES = {LAB_ASSISTANT_ZOOLOGY: ZOOLOGY}


def _pattern(keyword: str) -> tuple[re.Pattern, int]:
    weight = 3 if keyword.startswith("!") else 1
    word = keyword.lstrip("!")
    tail = "" if word.endswith("*") else r"(?![a-z0-9])"
    body = re.escape(word.rstrip("*")).replace(r"\?", "[sz]")
    return re.compile(r"(?<![a-z0-9])" + body + tail), weight


_COMPILED = {
    exam: {unit: {topic: [_pattern(k) for k in keys] for topic, keys in topics.items()}
           for unit, (_, _, topics) in units.items()}
    for exam, units in SYLLABUSES.items()
}


def has_syllabus(exam: str) -> bool:
    return exam in SYLLABUSES


def subjects_for(exam: str) -> list[str]:
    return [*SYLLABUSES[exam], OTHER_UNIT] if exam in SYLLABUSES else []


def _clean(text: str) -> str:
    return text.lower().replace("_", " ").replace("’", "'")


def _unit_of_title(exam: str, title: str) -> str | None:
    """A paper called "Paramecium practice test" is about that unit only."""
    title = _clean(title)
    found = [u for u, (_, names, _) in SYLLABUSES[exam].items() if any(re.search(rf"\b{re.escape(n)}\b", title) for n in names)]
    return found[0] if len(found) == 1 else None


def tag(exam: str, text: str, options: list[str] | None = None, title: str = "") -> tuple[str, str]:
    """(syllabus unit, topic) of a question; the general subject if it is not zoology."""
    if exam not in SYLLABUSES:
        return classify(text, options)
    question, choices = _clean(text), _clean(" | ".join(options or []))
    only = _unit_of_title(exam, title)
    best_score, best = 0, None
    for unit, topics in _COMPILED[exam].items():
        if only and unit != only:
            continue
        for topic, patterns in topics.items():
            score = 0
            for pattern, weight in patterns:
                if pattern.search(question):
                    score += 8 if weight == 3 else 2  # the question matters more than its options
                elif pattern.search(choices):
                    score += weight
            if score > best_score:
                best_score, best = score, (unit, topic)
    if only:
        return best or (only, next(iter(_COMPILED[exam][only])))
    if best_score >= 2:
        return best
    if "zoology" in _clean(title):
        return OTHER_UNIT, "General"
    return classify(text, options)


def with_syllabus_tags(paper) -> list:
    """The paper's questions, matched to the syllabus of its exam.

    Papers tagged before the syllabus existed are matched here, without changing the stored
    paper, so earlier results are analysed the same way. A unit set by the admin is kept.
    """
    if paper.exam not in SYLLABUSES:
        return list(paper.questions)
    known = subjects_for(paper.exam)
    rows = []
    for q in paper.questions:
        subject, topic = (q.subject, q.topic) if q.subject in known else tag(paper.exam, q.text, q.options, paper.title)
        rows.append(SimpleNamespace(id=q.id, number=q.number, text=q.text, options=q.options,
                                    correct_option=q.correct_option, subject=subject, topic=topic,
                                    explanation=getattr(q, "explanation", ""), explained_by=getattr(q, "explained_by", ""),
                                    difficulty=getattr(q, "difficulty", "")))
    return rows


FOCUS_BELOW = 50.0
STRONG_FROM = 70.0


def coverage(exam: str, result: dict) -> dict | None:
    """How the result compares with the syllabus: what to focus on, improve, keep up or still test."""
    if exam not in SYLLABUSES:
        return None
    stats = {s["subject"]: s for s in result["subjects"]}
    units = []
    for unit, (covers, _, _) in SYLLABUSES[exam].items():
        s = stats.get(unit)
        row = {"unit": unit, "covers": covers, "total": 0, "correct": 0, "wrong": 0, "unanswered": 0,
               "mastery": 0.0, "marks_lost": 0.0, "status": "not_tested", "topics": []}
        if s:
            row.update({k: s[k] for k in ("total", "correct", "wrong", "unanswered", "mastery")})
            row["marks_lost"] = round(s["total"] * MARK_CORRECT - s["score"], 2)
            row["status"] = ("focus" if s["mastery"] < FOCUS_BELOW else
                             "improve" if s["mastery"] < STRONG_FROM else "strong")
            row["topics"] = sorted(
                ({k: t[k] for k in ("topic", "total", "correct", "wrong", "unanswered", "mastery")}
                 for t in result["topics"] if t["subject"] == unit),
                key=lambda t: (t["mastery"], -t["total"]))
        units.append(row)
    matched = sum(u["total"] for u in units)
    if matched * 2 < result["total_questions"]:
        return None  # mostly not a paper on this syllabus, for example a general practice paper
    return {"exam": exam, "matched": matched, "total_questions": result["total_questions"], "units": units}
