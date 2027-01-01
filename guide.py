groups = {
"Rice (paddy)": "Use a level field and match irrigation to your rice system and growth stage. Check bunds after rain.",
"Wheat|Barley|Mustard|Chickpea|Peas": "Choose a sunny, well-drained plot. Check root-zone moisture during flowering and avoid standing water.",
"Maize|Sugarcane|Cotton|Soybean|Groundnut|Sunflower|Pigeon pea|Green gram|Black gram|Sesame": "Give full sun and leave space between rows. Check drainage after heavy rain and inspect new growth weekly.",
"Pearl millet|Finger millet|Sorghum": "Use a sunny open plot. Control weeds early and conserve moisture with surface residue.",
"Tomato|Capsicum|Chilli|Brinjal|Okra": "Give at least six hours of sunlight. Keep moisture steady during fruiting, mulch away from stems and support heavy branches.",
"Potato|Carrot|Radish|Onion|Garlic|Beetroot": "Keep soil loose and well drained. Check below the surface before watering and avoid compacting beds.",
"Cucumber|Pumpkin|Bottle gourd|Bitter gourd|Watermelon|Ridge gourd": "Allow room for vines. Water the root zone in the morning and protect pollinators during flowering.",
"Cabbage|Cauliflower|Spinach|Coriander|Mint|Fenugreek": "Keep roots evenly moist with good drainage. Check the undersides of leaves for pests and provide afternoon shade in extreme heat.",
"Mango|Guava|Lemon|Orange|Papaya|Pomegranate|Grape|Coconut|Sapota|Drumstick tree|Neem|Apple|Curry leaf": "Choose a sunny spot. Water the root zone deeply when needed and keep mulch clear of the trunk.",
"Banana|Ginger|Turmeric|Cardamom|Black pepper|Tea|Coffee": "Conserve moisture with organic mulch and keep drainage channels clear. Check local shade requirements for your variety.",
"Tulsi|Rose|Hibiscus|Jasmine|Marigold|Sunflower ornamental|Bougainvillea|Chrysanthemum": "Give morning sun and space for airflow. Water at the base when the surface begins to dry and remove faded flowers.",
"Money plant (pothos)|Peace lily|Monstera|Areca palm|Spider plant|Rubber plant|Philodendron|Boston fern": "Choose bright indirect light and a pot with drainage. Check moisture often and empty standing water from the saucer.",
"Aloe vera|Snake plant|Jade plant|Cactus|ZZ plant": "Use a gritty, fast-draining potting mix. Let it dry between waterings and keep rain out of the pot.",
}
care={p:v for k,v in groups.items() for p in k.split('|')}
signs=['No obvious damage','Brown spots','Yellow leaves','White powder','Curled or mottled leaves','Wilting','Orange pustules','Fine webs','Holes']
reject=['a person or selfie','a room or household object','bare soil without plants','a vehicle or street','a pet animal','a screenshot or text document']

# Each record gives a possible cause, spread and first response.
cases={
'No obvious damage':('No obvious damage','Subtle or early problems may be invisible.','Unknown from a photo.','Look underneath leaves each week and compare new growth.'),
'Brown spots':('Possible leaf spot or scorch','Fungi, bacteria and sun injury can look similar. Check whether spots grow after rain.','Infectious spots can spread through splashes. Scorch cannot.','Water at soil level, separate affected pots and photograph the same leaf again in two days.'),
'Yellow leaves':('Possible root or nutrient stress','Check drainage, older leaves and recent watering. Nutrient imbalance and infection can also yellow leaves.','Water and nutrient problems do not spread. Check nearby plants for pests.','Check soil moisture and drainage before irrigating or adding fertiliser.'),
'White powder':('Possible powdery mildew','A white coating on leaves can indicate fungal growth, particularly where airflow is limited.','Airborne spores can reach susceptible plants.','Space plants, improve light where suitable and keep affected pots apart.'),
'Curled or mottled leaves':('Possible pest or virus damage','Inspect young leaves for aphids and whiteflies. Heat stress can also cause curling.','Some viruses spread via insects. Heat stress does not spread.','Separate affected pots and check leaf undersides. Ask a local adviser to confirm persistent mosaic patterns.'),
'Wilting':('Possible water or root stress','Dry soil, saturated roots and vascular disease can all cause drooping.','Water stress does not spread. Some root diseases can move in soil.','Check moisture at root depth. Improve drainage if soggy. Seek advice if plants wilt in moist soil.'),
'Orange pustules':('Possible rust','Rust fungi may produce raised orange or brown patches.','Spores may travel on wind or clothing.','Avoid handling affected foliage. Check neighbouring leaves and seek local crop advice.'),
'Fine webs':('Possible spider mites','Fine webbing with tiny pale specks suggests mites, often in hot dry weather.','Mites can move between plants.','Keep pots apart and inspect leaf undersides with a magnifier. Rinse affected houseplant leaves gently.'),
'Holes':('Possible chewing pests','Look for caterpillars, beetles or slugs. Tears can also follow strong wind.','Pests can move to nearby plants. Physical damage cannot spread.','Inspect at dusk and use suitable netting where it will not prevent pollination.')}
def add(name,cause,spread,tip):
    cases[name]=('Possible '+name.lower(),cause,spread,tip)
add('Early blight','Alternaria fungi can cause target-like rings on older leaves.','Spores move in splashes and wind.','Mulch below plants, avoid wetting leaves and rotate away from tomato and potato.')
add('Late blight','A water mould can cause rapidly expanding dark patches in cool, wet weather.','It can spread rapidly through airborne spores.','Avoid moving plant material. Contact a Krishi Vigyan Kendra promptly for confirmation.')
add('Bacterial spot','Bacteria can produce small dark spots, especially after wet weather.','Splashing water and contaminated tools may spread bacteria.','Avoid working among wet plants. Clean tools and use healthy transplants.')
add('Leaf mould','A fungal infection may produce yellow patches with olive growth underneath.','Spores can move in air and on tools.','Improve ventilation and reduce crowding under cover.')
add('Septoria leaf spot','A fungus can cause small pale-centred spots with dark margins.','Rain can splash spores onto lower leaves.','Mulch, stake plants and avoid overhead watering.')
add('Target spot','A fungus can cause expanding rings that resemble early blight.','Spores may move with air and water.','Space plants and avoid prolonged moisture on leaves.')
add('Yellow leaf curl virus','A viral infection may cause upward curling and yellow margins.','Whiteflies can transmit this virus.','Check young leaves for whiteflies and use screened nursery plants.')
add('Mosaic virus','A viral infection may cause mottled leaves and distorted growth.','Some mosaic viruses spread on hands and tools.','Clean tools between plants and avoid taking cuttings from affected plants.')

def soil(r,f):
    if r<2:return ['Sand','Loamy sand'][r]
    return [['Sandy loam','Loam','Silt loam'],['Sandy clay loam','Clay loam','Silty clay loam'],['Sandy clay','Clay','Silty clay']][r-2][f]

def answer(q,case,plant,texture,local,care_guide=care):
    q=q.lower()
    for words,i in [('web|mites',7),('powder|mildew',3),('rust|orange',6),('curl|mosaic',4),('holes|chew',8),('wilt|droop',5),('brown|spots',1),('yellow',2)]:
        if any(w in q for w in words.split('|')):
            return 'Based on your description, '+ ' '.join([cases[signs[i]][0].lower()+'.',*cases[signs[i]][1:]])
    title,cause,spread,tip=cases[case]
    if any(w in q for w in ('spread','contagious','infect')):return spread+' '+tip
    if any(w in q for w in ('soil','drain','mix')):return texture
    if any(w in q for w in ('rain','region','weather','heat')):return local
    if any(w in q for w in ('water','sun','light','care','grow','daily')):return care_guide[plant]+' '+local
    if any(w in q for w in ('cause','why','reason','disease')):return title+'. '+cause
    if any(w in q for w in ('prevent','stop','treat','help','do','fix')):return tip
    return 'I can check one symptom at a time. Try “leaves are curling”, “can it spread?”, “soil”, “watering” or “how do I prevent it?”'

