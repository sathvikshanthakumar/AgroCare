"""Condition-specific screening advice, with uncertainty for visual lookalikes."""
from guide import cases, care, add

# Add cultivated garden crops missing from v1, without changing the original
# 83-entry ordering used by the existing CLIP text embeddings.
extra_care = {
    'Bean':'Provide support for climbing varieties, sun and even moisture; avoid wet foliage.',
    'Blueberry':'Use acidic, well-draining soil, mulch and consistent moisture.',
    'Broccoli':'Grow in cool weather, full sun and fertile soil; check leaf undersides.',
    'Cassava':'Grow in warm, sunny, drained soil; use healthy planting stems.',
    'Celery':'Provide fertile soil and even moisture during cool weather.',
    'Cherry':'Give air circulation, sunlight and well-drained soil; check local chill requirements.',
    'Lettuce':'Use cool conditions, even moisture and afternoon shade in heat.',
    'Peach':'Give full sun, air circulation and a well-drained orchard site.',
    'Plum':'Give full sun and air circulation; choose locally adapted cultivars.',
    'Raspberry':'Support canes, mulch and maintain good drainage.',
    'Strawberry':'Keep fruit off wet soil, water at root level and allow airflow.',
    'Zucchini':'Provide sun, space for leaves, steady moisture and pollination.'
}
plant_aliases = {
    'apple':['Apple'], 'banana':['Banana'], 'bean':['Bean'], 'bitter_gourd':['Bitter gourd'],
    'blueberry':['Blueberry'], 'bottle_gourd':['Bottle gourd'], 'broccoli':['Broccoli'],
    'cabbage':['Cabbage'], 'carrot':['Carrot'], 'cassava':['Cassava'], 'cauliflower':['Cauliflower'],
    'celery':['Celery'], 'cherry':['Cherry'], 'citrus':['Lemon','Orange'], 'coffee':['Coffee'],
    'corn':['Maize'], 'cucumber':['Cucumber'], 'eggplant':['Brinjal'], 'garlic':['Garlic'],
    'ginger':['Ginger'], 'grape':['Grape'], 'guava':['Guava'], 'lettuce':['Lettuce'],
    'mango':['Mango'], 'peach':['Peach'], 'pepper':['Capsicum','Chilli'], 'plum':['Plum'],
    'potato':['Potato'], 'raspberry':['Raspberry'], 'rice':['Rice (paddy)'],
    'soybean':['Soybean'], 'strawberry':['Strawberry'], 'tomato':['Tomato'],
    'wheat':['Wheat'], 'zucchini':['Zucchini']
}
all_care = {**care, **extra_care}
# Keep the exact existing guide entries and extend them. Every condition has
# a distinct name; related conditions may share first-response guidance.
def record(keys,cause,spread,tip):
    for key in keys.split('|'):
        name=key.replace('_',' ').capitalize()
        if name not in cases:
            add(name,cause,spread,tip)

record('anthracnose','Colletotrichum fungi may cause dark, sometimes sunken lesions on leaves or fruit; wet conditions favour infection.','Spores can spread in rain splash and on infected material.','Keep foliage dry, improve airflow, collect affected fallen debris and use healthy planting stock.')
record('bacterial_blight|bacterial_leaf_blight|bacterial_leaf_streak|bacterial_canker|canker','A bacterial infection can cause water-soaked lesions, streaks or cankers; other causes can look similar.','Rain, irrigation splash and contaminated tools can move bacteria.','Avoid handling wet plants, clean tools and seek identification from a local crop adviser.')
record('begomovirus|leaf_curl_virus|tungro|maize_streak|bunchy_top|brown_streak|green_mottle|leafroll_disease|pox_virus|spotted_wilt','A viral disease is possible when colour patterns, curling or stunting occur; the specific virus requires confirmation.','Some viruses are spread by insect vectors or infected planting material.','Use healthy planting material, avoid taking cuttings from affected plants, inspect for insect vectors and ask a local adviser.')
record('black_leaf_streak','Black Sigatoka fungi can produce elongated dark streaks on banana leaves, especially in humid conditions.','Spores disperse by wind and rain.','Improve airflow, manage water at the root zone and seek region-specific advice for affected banana stands.')
record('black_rot','Several crop-specific pathogens cause black rot; dark lesions or yellow V-shaped cabbage lesions warrant closer inspection.','Depending on the crop, pathogens may move in splash, seeds or infected debris.','Avoid working among wet crops, use healthy seed and remove affected debris after local confirmation.')
record('blast','Blast fungi can produce spindle-shaped leaf lesions and damage grain heads; humid conditions may favour infection.','Spores can move in wind and splash.','Avoid excessive nitrogen, inspect nearby crops and consult a local crop specialist promptly.')
record('blight|leaf_blight|northern_leaf_blight','Pathogens can kill areas of leaf tissue, but weather and nutrient stress may mimic blight.','Infectious blights can spread through spores, splash or infected debris.','Water at soil level, improve air circulation and monitor new lesions.')
record('brown_eye_spot|brown_spot|cercospora_leaf_spot|gray_leaf_spot|frog_eye_leaf_spot|eyespot|narrow_brown_leaf_spot|ring_spot|leaf_spot','A leaf-spot pathogen is possible when spots enlarge or develop borders; similar marks can occur after injury.','Many leaf-spot fungi spread by wind, rain or infected debris.','Avoid overhead watering, clean up old infected foliage and rotate annual crops where suitable.')
record('cavity_spot','Cavity spot of carrot may involve soilborne oomycetes and poor drainage; inspect roots for sunken lesions.','Infected soil and water may carry the pathogen.','Improve drainage, avoid prolonged saturation and rotate with suitable non-host crops.')
record('citrus_greening','Citrus greening can cause uneven blotchy yellowing and abnormal fruit. Nutrient problems can resemble it.','The Asian citrus psyllid and infected budwood can transmit the disease.','Do not propagate suspect trees. Seek local horticultural confirmation promptly.')
record('cutting_weevil|gall_midge|hispa|insect_infestation','Insect feeding may produce cut leaves, mines, galls or scraping marks.','Mobile insects may move to nearby plants.','Inspect both sides of leaves, document insects and consult local pest advisers.')
record('die_back','Shoot tips may die from fungal infection, root problems or drought; inspect the transition to healthy tissue.','Infectious causes can spread on tools, rain or planting stock; abiotic causes do not.','Check soil and roots, clean pruning tools and seek confirmation before removing branches.')
record('downy_mildew','Oomycetes can cause yellow angular patches and fuzzy growth beneath leaves in humid weather.','Spores may move through air and water.','Improve airflow, avoid wet foliage and inspect nearby plants after humid nights.')
record('esca','Grapevine trunk disease can cause interveinal discoloration and dieback; several fungi may be involved.','Infection may enter through pruning wounds or infected wood.','Avoid propagating suspect vines, clean pruning tools and consult a vineyard specialist.')
record('fusarium_wilt|panama_disease|verticillium_wilt|wilt','Soilborne vascular pathogens may cause progressive wilting; drought and root injury can look similar.','Infected soil, tools, water and planting stock may spread some wilt pathogens.','Avoid moving soil or cuttings, check root-zone moisture and seek expert confirmation.')
record('gray_mold|mummy_berry|berry_blotch','Fungal fruit or flower disease is possible; persistent humidity can favour several rots and blotches.','Spores can spread in wind and wet conditions.','Improve airflow, keep fruit dry and remove affected fallen debris.')
record('dried|senescence|leaf_scorch|scorch|leaf_scald','Dry or ageing tissue may reflect normal ageing, heat, salts, moisture stress or a crop-specific disease.','Abiotic stress does not spread; some infectious lookalikes do.','Check weather, irrigation and new growth. Avoid treating solely because a leaf is brown.')
record('leaf_curl','Curling can follow fungal infection, insects or heat; inspect new leaves and the underside.','Infectious causes may spread through spores or insect vectors; abiotic curling does not.','Check pests and moisture; ask for crop-specific identification if symptoms persist.')
record('loose_smut|smut','A smut fungus may replace or distort grain or seed tissues.','Spores can disperse in the air; some infections are seedborne.','Use healthy certified seed and seek crop-specific advice before saving seed.')
record('pocket_disease','A fungal disease may distort plum fruit into enlarged pockets; insect or weather damage may resemble it.','Fungal spores may disperse in wet weather.','Inspect fruit and branches, improve airflow and consult an orchard adviser.')
record('powdery_mildew','Fungal growth may appear as a pale powder on the leaf surface, particularly in sheltered or crowded foliage.','Airborne spores can reach susceptible plants.','Provide appropriate light and airflow, separate affected pots and inspect new growth.')
record('rot','Fungal or bacterial decay is possible in soft, dark or wet tissue; excessive moisture can contribute.','Infectious rot may travel via soil, water, tools or planting material.','Improve drainage and avoid moving affected tissue; seek confirmation if rot progresses.')
record('rust','Rust fungi may produce orange, brown or yellow pustules; other damage can look similar.','Spores can move in wind or on contaminated material.','Check leaf undersides and nearby plants, reduce prolonged leaf wetness and seek crop-specific advice.')
record('scab','Crop-specific fungal or bacterial scab can create rough or dark lesions.','Some scab pathogens disperse through rain, soil or infected material.','Use healthy stock, improve airflow and confirm the crop-specific condition.')
record('sheath_blight','Rice sheath blight fungi can cause oval lesions on leaf sheaths, particularly in dense humid stands.','Infected residue, water and plant contact may spread the fungus.','Check lower sheaths, avoid excessive nitrogen and consult local rice specialists.')
record('sooty_mold','Dark surface mould can grow on honeydew left by sap-feeding insects.','Mould does not usually invade healthy tissue; the underlying insects may move.','Inspect for aphids, scale or whiteflies and gently rinse compatible foliage.')
record('black_spot','Black spot on rose may create dark fringed spots and yellow leaves; other leaf spots can look similar.','Spores move through splashing water and infected debris.','Water at soil level, space plants and clear fallen affected leaves.')
record('mealybugs|scale_insects|whiteflies|aphids|thrips','Sap-feeding insects can cause stippling, curling, sticky leaves or visible insects.','Insects can move between nearby plants; some transmit viruses.','Separate affected pots, inspect leaf undersides and new growth, and ask for confirmation before treating.')
record('root_rot','Root damage from persistent moisture or pathogens may cause wilting and yellowing despite wet soil.','Some pathogens travel in contaminated soil, pots or water.','Check drainage and root-zone moisture. Keep affected pots separate and avoid sharing potting mix.')
record('sunburn','Dry bleached patches can develop after sudden strong sunlight or excessive heat.','Sunburn itself does not spread.','Move sensitive plants to suitable filtered light and acclimatise gradually.')
record('nutrient_stress','Yellowing or poor growth may reflect nutrient imbalance, pH or root damage.','Nutrient problems themselves do not spread.','Check moisture and drainage, and use a soil or potting-medium test before adding fertiliser.')
record('rose_slug','Sawfly larvae may skeletonise rose leaves. Small caterpillar-like larvae can be visible beneath leaves.','Mobile adults may reach other roses.','Inspect the undersides of leaves and seek local identification.')
# The first model calls leaf mould/spider mite etc. by different spellings.
condition_aliases = {'healthy':'No obvious damage','leaf_mold':'Leaf mould','spider_mites':'Fine webs',
                    'early_blight':'Early blight','late_blight':'Late blight',
                    'yellow_leaf_curl_virus':'Yellow leaf curl virus','mosaic_virus':'Mosaic virus',
                    'target_spot':'Target spot','septoria_leaf_spot':'Septoria leaf spot','bacterial_spot':'Bacterial spot'}
def condition_name(x):
    return condition_aliases.get(x,x.replace('_',' ').capitalize())
