"""General agronomic guidance for each condition.

This is a short summary for orientation, not a prescription. Product choice and
timing depend on local regulations and conditions.
"""

from .labels import is_healthy

# label: (cause, symptoms, management)
_INFO = {
    "Apple___Apple_scab": (
        "Fungus (Venturia inaequalis)",
        "Olive-green to black velvety spots on leaves and fruit; leaves may curl and drop.",
        ["Rake and destroy fallen leaves", "Prune to improve air flow", "Plant resistant cultivars",
         "Apply a registered fungicide from bud break during wet spring weather"]),
    "Apple___Black_rot": (
        "Fungus (Botryosphaeria obtusa)",
        "Leaf spots with purple margins ('frog-eye'), rotting fruit and bark cankers.",
        ["Remove mummified fruit and dead wood", "Cut out cankers", "Avoid wounding trees",
         "Use a registered fungicide where pressure is high"]),
    "Apple___Cedar_apple_rust": (
        "Fungus (Gymnosporangium juniperi-virginianae)",
        "Bright yellow-orange leaf spots, often with small black dots.",
        ["Remove nearby junipers/red cedars where practical", "Plant resistant cultivars",
         "Apply a registered fungicide from pink bud to a few weeks after petal fall"]),
    "Cherry_(including_sour)___Powdery_mildew": (
        "Fungus (Podosphaera clandestina)",
        "White powdery growth on leaves; young leaves curl and distort.",
        ["Prune for light and air flow", "Remove root suckers", "Avoid excess nitrogen",
         "Apply sulfur or another registered fungicide early"]),
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": (
        "Fungus (Cercospora zeae-maydis)",
        "Narrow rectangular grey-to-tan lesions running between leaf veins.",
        ["Rotate away from corn", "Manage infected residue", "Choose tolerant hybrids",
         "Consider foliar fungicide around tasseling if pressure is high"]),
    "Corn_(maize)___Common_rust_": (
        "Fungus (Puccinia sorghi)",
        "Small reddish-brown powdery pustules on both leaf surfaces.",
        ["Plant resistant hybrids", "Scout regularly in cool, humid weather",
         "Spray only if pustules spread early in the season"]),
    "Corn_(maize)___Northern_Leaf_Blight": (
        "Fungus (Exserohilum turcicum)",
        "Long cigar-shaped grey-green to tan lesions.",
        ["Plant resistant hybrids", "Rotate crops", "Manage residue",
         "Consider foliar fungicide around tasseling"]),
    "Grape___Black_rot": (
        "Fungus (Guignardia bidwellii)",
        "Tan leaf spots with dark borders; berries shrivel into black mummies.",
        ["Remove mummies and infected canes", "Open the canopy",
         "Apply a registered fungicide from early shoot growth through fruit set"]),
    "Grape___Esca_(Black_Measles)": (
        "Complex of wood-infecting fungi",
        "'Tiger stripe' discoloration between veins; dark spotting on berries.",
        ["Prune in dry weather", "Protect large pruning wounds", "Remove badly affected vines or trunks",
         "There is no reliable curative spray"]),
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": (
        "Fungus (Pseudocercospora vitis)",
        "Irregular dark brown spots that merge and cause early leaf drop.",
        ["Clear fallen leaves", "Improve canopy air flow", "Apply a registered fungicide if severe"]),
    "Orange___Haunglongbing_(Citrus_greening)": (
        "Bacterium (Candidatus Liberibacter), spread by citrus psyllids",
        "Blotchy asymmetric yellowing of leaves; small, lopsided, bitter fruit.",
        ["Contact your local plant health authority; it is often notifiable",
         "Control psyllids", "Remove confirmed infected trees", "Use certified disease-free stock",
         "There is no cure"]),
    "Peach___Bacterial_spot": (
        "Bacterium (Xanthomonas arboricola pv. pruni)",
        "Small angular dark spots that may fall out, leaving 'shot holes'; pitted fruit.",
        ["Plant resistant cultivars", "Avoid excess nitrogen",
         "Use registered copper-based sprays with care to avoid leaf injury"]),
    "Pepper,_bell___Bacterial_spot": (
        "Bacterium (Xanthomonas spp.)",
        "Small water-soaked spots turning dark; leaf drop and raised scabs on fruit.",
        ["Use clean seed and transplants", "Rotate crops", "Avoid overhead watering",
         "Copper-based sprays can slow spread"]),
    "Potato___Early_blight": (
        "Fungus (Alternaria solani)",
        "Brown spots with concentric rings, usually on older leaves first.",
        ["Rotate crops", "Keep plants well fed and watered", "Remove infected debris",
         "Apply a registered fungicide when spots appear"]),
    "Potato___Late_blight": (
        "Water mould (Phytophthora infestans)",
        "Large water-soaked patches turning brown, with white growth underneath in humid weather.",
        ["Act quickly; it spreads very fast", "Destroy infected plants and cull piles",
         "Use certified seed", "Apply a registered protectant fungicide in cool, wet weather"]),
    "Squash___Powdery_mildew": (
        "Fungi (Podosphaera xanthii and others)",
        "White powdery patches on leaves and stems.",
        ["Plant resistant varieties", "Space plants for air flow",
         "Apply sulfur, potassium bicarbonate or another registered fungicide early"]),
    "Strawberry___Leaf_scorch": (
        "Fungus (Diplocarpon earlianum)",
        "Many small purple blotches that merge until leaves look scorched.",
        ["Remove old infected leaves", "Water at soil level", "Renew beds periodically",
         "Use resistant cultivars"]),
    "Tomato___Bacterial_spot": (
        "Bacterium (Xanthomonas spp.)",
        "Small dark greasy-looking spots on leaves and fruit.",
        ["Use clean seed and transplants", "Avoid working with wet plants", "Rotate crops",
         "Copper-based sprays can slow spread"]),
    "Tomato___Early_blight": (
        "Fungus (Alternaria spp.)",
        "Target-like brown rings with yellow halos on lower leaves.",
        ["Mulch and stake plants", "Remove lower infected leaves", "Rotate crops",
         "Apply a registered fungicide if it keeps spreading"]),
    "Tomato___Late_blight": (
        "Water mould (Phytophthora infestans)",
        "Large dark water-soaked patches; firm brown fruit rot; white growth in humid weather.",
        ["Remove and bag infected plants immediately", "Keep foliage dry",
         "Apply a registered protectant fungicide", "Warn neighbouring growers"]),
    "Tomato___Leaf_Mold": (
        "Fungus (Passalora fulva)",
        "Pale yellow patches above, olive-brown mould below; common in greenhouses.",
        ["Lower humidity and ventilate", "Avoid wetting leaves", "Use resistant varieties"]),
    "Tomato___Septoria_leaf_spot": (
        "Fungus (Septoria lycopersici)",
        "Many small circular spots with grey centres and dark edges.",
        ["Remove infected lower leaves", "Mulch to stop soil splash", "Rotate crops",
         "Apply a registered fungicide if needed"]),
    "Tomato___Spider_mites Two-spotted_spider_mite": (
        "Pest (Tetranychus urticae)",
        "Fine yellow stippling, bronzing and webbing on leaf undersides.",
        ["Rinse undersides with water", "Encourage or release predatory mites",
         "Use insecticidal soap or horticultural oil", "Avoid broad-spectrum insecticides"]),
    "Tomato___Target_Spot": (
        "Fungus (Corynespora cassiicola)",
        "Brown lesions with concentric rings on leaves, stems and fruit.",
        ["Improve air flow", "Remove debris", "Rotate crops", "Apply a registered fungicide if needed"]),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": (
        "Virus spread by whiteflies",
        "Upward-curled yellow-edged leaves and stunted growth.",
        ["Control whiteflies", "Use insect netting and reflective mulch", "Remove infected plants",
         "Plant resistant varieties; there is no cure"]),
    "Tomato___Tomato_mosaic_virus": (
        "Virus (ToMV), spread by contact and seed",
        "Light/dark green mottling and distorted, fern-like leaves.",
        ["Remove infected plants", "Disinfect hands and tools", "Use clean seed and resistant varieties",
         "There is no cure"]),
}

_HEALTHY = (
    "No disease detected",
    "The leaf looks like the healthy examples for this crop.",
    ["Keep monitoring regularly", "Water at soil level", "Maintain balanced nutrition", "Rotate crops"],
)


def get_info(label: str) -> dict:
    cause, symptoms, management = _HEALTHY if is_healthy(label) else _INFO[label]
    return {"cause": cause, "symptoms": symptoms, "management": management}
