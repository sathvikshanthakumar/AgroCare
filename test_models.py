"""Reproducible smoke tests with labelled public examples, not benchmark accuracy."""
from io import BytesIO
from PIL import Image
import requests
from vision import disease, second_opinion, embedding, rank, supported_conditions

ROOT='https://datasets-server.huggingface.co/rows'
SAMPLES=[
('cqin/unified_plant_disease','val',0,'Apple','Scab'),
('cqin/unified_plant_disease','val',1700,'Maize','Northern leaf blight'),
('cqin/unified_plant_disease','val',5100,'Potato','Early blight'),
('cqin/unified_plant_disease','val',8500,'Tomato','Septoria leaf spot'),
('Project-AgML/rice_leaf_disease_classification_india','train',0,'Rice (paddy)','Brown spot')
]
for ds,split,offset,plant,condition in SAMPLES:
    r=requests.get(ROOT,params={'dataset':ds,'config':'default','split':split,'offset':offset,'length':1},timeout=40)
    r.raise_for_status()
    row=r.json()['rows'][0]['row']
    image=requests.get(row['image']['src'],timeout=40);image.raise_for_status()
    img=Image.open(BytesIO(image.content)).convert('RGB')
    img.thumbnail((1200,1200))
    p=disease(img)
    assert p['accepted'] and plant in p['plant_options'] and p['condition']==condition,(plant,p)
    if plant!='Rice (paddy)':
        q=second_opinion(img)
        assert q['accepted'] and plant in q['plant_options'] and q['condition']==condition,(plant,q)
    else:
        assert plant not in second_opinion(img)['plant_options']
    _,signs=rank(embedding(img),'Rose')
    assert all(isinstance(x,str) for x in signs)
    print(plant,condition,f'{p["score"]:.1%}')
print('Labelled model checks passed')
