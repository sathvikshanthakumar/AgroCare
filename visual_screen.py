"""CLIP zero-shot ranking of visible signs. No trained ornamental diagnosis."""
import numpy as np
from pathlib import Path
import base64
from disease_guide import all_care
from guide import reject

# Descriptions emphasise observable signs, rather than prompting CLIP with a
# pathogen name alone. These are candidate signs, not lab confirmations.
prompts = {
 'No obvious damage':['healthy green leaf without blemishes','undamaged living plant leaf','normal fresh green foliage'],
 'Brown spots':['leaf with dark brown circular lesions','plant leaf with brown necrotic spots','brown spots surrounded by yellow leaf tissue'],
 'Yellow leaves':['yellowing leaves on a plant','pale chlorotic leaf','yellow discoloured foliage'],
 'White powder':['leaf covered by white powdery fungal coating','powdery mildew white patches on green leaf','white dusty coating across plant foliage'],
 'Curled or mottled leaves':['distorted curled plant leaf','mottled yellow and green mosaic pattern on leaf','curled yellow deformed foliage'],
 'Wilting':['drooping wilted leaves on a plant','limp plant wilting','leaves hanging down from damaged plant'],
 'Orange pustules':['orange rusty raised spots on underside of leaf','plant leaf covered in rust fungal pustules','small red orange powdery bumps on leaves'],
 'Fine webs':['fine spider mite webs covering plant leaves','tiny mites webbing between stems and leaves','fine webbing with pale stippling on leaves'],
 'Holes':['chewed holes in a leaf','ragged leaf with insect feeding holes','leaf with missing pieces and holes'],
 'Black spot':['rose leaf with round black fringed spots and yellow margins','black spot disease on rose leaf','dark black circular lesions on rose leaves'],
 'Mealybugs':['white fluffy cotton-like insects clustered on leaf stems','white cottony mealybugs on a houseplant','white oval waxy insects in leaf axils'],
 'Scale insects':['small raised brown oval scale insects attached to leaf stems','raised hard brown bumps on plant leaves','scale insect clusters on foliage'],
 'Whiteflies':['tiny white winged insects under green leaves','small whitefly insects resting on leaf underside','white flying insects clustered under leaf'],
 'Aphids':['cluster of green or black aphid insects on fresh shoot','aphids covering plant stem and buds','tiny pear shaped sap sucking insects on foliage'],
 'Thrips':['silvery scratches on leaf with tiny narrow insects','silver scraped patches from thrips on leaf','small slender insects and silver scars on foliage'],
 'Sunburn':['dry white bleached patch on leaf exposed to sunlight','brown crispy patch on leaf from sun scorch','pale bleached leaf with dry edges'],
 'Nutrient stress':['yellow leaf with green veins interveinal chlorosis','pale yellow leaf tissue between green veins','plant leaf with chlorosis but no visible spots'],
 'Rose slug':['rose leaf skeletonised by green sawfly larvae','tiny green sawfly larva on rose leaf with translucent feeding patches','rose slug damaged rose foliage']
}
def candidates(plant):
    keys=list(prompts)
    if plant!='Rose':keys=[k for k in keys if k not in ('Black spot','Rose slug')]
    return keys

def norm(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)

def weights():
    f=Path(__file__).with_name('visual_vectors.txt')
    return np.frombuffer(base64.b64decode(f.read_text()),dtype='float16').reshape(-1,512).astype('float32')

def rank(v,plant=None):
    w=weights()
    sims=w@norm(v)
    n=len(all_care)
    best=sims[:n]
    if best.max()<=sims[n:n+len(reject)].max():
        return [],[]
    plants=[list(all_care)[i] for i in best.argsort()[-3:][::-1]]
    signs=sims[n+len(reject):]
    options=candidates(plant)
    ranked=sorted(options,key=lambda x:signs[list(prompts).index(x)],reverse=True)
    return plants,ranked[:3]
