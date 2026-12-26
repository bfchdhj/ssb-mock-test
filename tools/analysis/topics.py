"""Topic of every question of the five past papers, read and set by hand.

A = Lab Assistant 2024, P = PGT 2023, L = Lecturer 2021, E = Lecturer 2018, S = Lecturer 2016
Each row: chapter | topic | named in the syllabus? | questions
"""
ROWS = """
Protozoa | Paramecium and other protozoans | y | A1 P9 L1 L5 E1 E2 S31 S32 S55
Porifera | Sycon and other sponges | y | A2 P4
Coelenterata | Aurelia and other coelenterates | y | A3 P2 E23 E24 E27
Platyhelminthes | Fasciola and other flatworms | y | A85 P10 E3 E4 E5 E9
Nemathelminthes | Ascaris and other roundworms | y | A5 L2 L3 E6 E33
Annelida | Leech and other annelids | y | A4 P3
Arthropoda | Prawn and other arthropods | y | A6 P7 P8 L16 E7 E8 S75 S76 S80 S81
Mollusca | Pila and other molluscs | y | A86 P6 L7
Echinodermata | Starfish and other echinoderms | y | A87 P1 L6 E13 E14
Chordata | Protochordates and the dipleurula larva | y | A7 A8 A16 A99 P14 P18 L8 L17 L19 E10
Chordata | Cyclostomes | y |
Chordata | Fishes | y | A10 A12 P11 P13 P65 E11 E20 E28 E30
Chordata | Amphibia | y | A11 L9 L18 E21
Chordata | Reptilia | y | A13 A14 A73 P15 L12
Chordata | Aves (birds) | y | A91 P19 L10 E16 E17 E18 E31
Chordata | Mammalia | y | A9 P12 P16 P17 L11 L13 L14 E15
Chordata | General chordate characters | y | L15 E12 E19 E22
Cytology | Prokaryotic and eukaryotic cells | y | A70 P44 L39 E41 E53 S11
Cytology | Cell organelles and membrane | y | A18 A19 A20 P51 P54 P71 L21 L22 L23 E42 E43 E61 E62 E63 E64 E65 S1 S2 S3 S26 S46 S72
Cytology | Mitosis, meiosis and cell cycle | y | A17 A22 P52 P60 L24 L25 L26 E44 E45 E46 E66 S12 S48 S66
Cytology | Microscopes | n | A21 P91
Genetics | Mendel's laws and ratios | y | A23 A92 P38 P57 E34 E35 S19 S21
Genetics | Linkage, sex-linked genes and blood groups | n | P59 S16 S20 S37 S38 S39 S88 S91
Ecology | Ecosystem, its parts and types | y | A26 A28 A29 S44 S50 S53
Ecology | Food chain, food web and trophic levels | y | S45
Ecology | Light and temperature | y | A24 A25 A30 E25 E26
Ecology | Populations, species and conservation | n | A27 P21 P22 E117 E118 E132 S9 S25 S99
Biochemistry and Molecular Biology | Proteins and amino acids | y | A32 A33 A41 A74 P75 L46 L47 L48 E59 E68 E85 E89 E94 E140 E141 E156 S7 S17 S41 S82
Biochemistry and Molecular Biology | Carbohydrates | y | A34 A35 A71 A88 A100 L49 L50 L51 E60 E88 S71
Biochemistry and Molecular Biology | Lipids | y | A40 A95 P76 S84
Biochemistry and Molecular Biology | Enzymes and coenzymes | y | A37 A38 A39 A68 A90 A94 P74 P79 E91 S83
Biochemistry and Molecular Biology | DNA structure | y | A89 A93 P73 L31 L32 L52 E92 E96 S27 S93
Biochemistry and Molecular Biology | RNA and protein synthesis | y | A36 P72 P77 P78 L34 L35 E36 E50 E51 E57 E77 E82 S86
Embryology | Sperm, egg and fertilization | y | A42 A44 A45 A46 P56 L71 L72 E75 E105 E106 E108
Embryology | Cleavage and development of frog | y | A43 A47 A48 P20 P85 L74
Embryology | Stem cells, regeneration and germ layers | n | P83 P87 L73 L75 L76 E107 E111 E112 E113 E114 E115 S58
Immunology | Antibodies | y | A49 A50 A54 A55 A56 P81 P89 L55 L56 L58 E78 E86
Immunology | Antigens and haptens | y | A51 E79 E95
Immunology | Antigen-antibody reaction | y | A53
Immunology | Immune cells, vaccines and transplants | n | A52 P82 P84 P88 L57 L59 E69 E70 E80 E81 E84 E98 S59 S70 S73 S78 S79
Economic Zoology | Fish and prawn culture | y | A57 A58 A59 A64 A65 P48 L69 E126
Economic Zoology | Honey bee and honey | y | A61 A62 A66 A67 P42 L100
Economic Zoology | Silk moth and sericulture | y | A60 A63 P41 L97
Economic Zoology | Pearl oyster | n | P43 L70 E127 E128
Physiology | Digestion | y | A15 A31 A72 A97 S15 S23
Physiology | Respiration and gas transport | y | A69 A78 A79 P62 L41 E29 E72 E73 E74
Physiology | Heart and blood | y | A75 A96 P61 L20 L42 S18 S85 S87 S89 S90 S94 S98
Physiology | Kidney | y | A80 P64 L43 E32 E99
Physiology | Brain and nerves | y | A76 P33 P63 L44 L45 E71 E83 E93 E97 E155
Endocrinology | Pituitary and hypothalamus | y | A81 A84 P66 E87 E109 S56
Endocrinology | Adrenal | y | A77 A82 P70 E67 E90
Endocrinology | Thyroid and parathyroid | y | L53 S22 S65
Endocrinology | Pancreas hormones | y |
Endocrinology | How hormones work, other hormones | y | A83 A98 P67 P68 P69 L54 E76 S57
"""
OUTSIDE = {
    "Genetic engineering and laboratory methods": "P46 P50 P58 P80 P92 P93 P94 P95 P96 P97 P98 P99 P100 L60 L81 L82 L83 L84 L85 L86 L88 L89 L90 L91 L92 L93 L94 E133 E134 E135 E136 E137 E138 E139 E142 E146 E147 E148 E151 E152 E153 E154 E157 E158 E160 E161 E163 E164 E165 S74 S77",
    "Gene control, mutation, microbes and viruses": "P5 P45 P47 P49 P53 P55 P86 L27 L28 L29 L30 L33 L36 L37 L38 L40 L87 E37 E38 E39 E40 E47 E48 E49 E52 E54 E55 E56 E58 E159 E162 S5 S10 S40 S42 S61 S92",
    "Evolution and taxonomy": "P28 P29 P31 P32 P35 P36 P37 P40 L61 L62 L63 L77 L78 L79 L80 E100 E101 E102 E103 E104 S6 S24 S30 S34 S43 S54 S60 S67 S95",
    "Pollution, conservation and wider ecology": "P23 P24 P30 L64 L65 L66 L67 L68 E116 E119 E120 E121 E122 E123 E124 E125 E129 E130 E131 S28 S29 S51 S52 S68 S96 S97 S100",
    "Animal behaviour": "P34 P39 L98 L99 E149 E150 S4 S14 S35 S36 S47 S49 S62 S63 S69",
    "Statistics and research method": "P25 P26 P27 L95 L96 E143 E144 E145",
    "Other": "P90 L4 E110 S8 S13 S33 S64",
}
