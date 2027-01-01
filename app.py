import streamlit as st
from PIL import Image,ImageOps
import io,hashlib,requests
from guide import signs,cases,soil,answer
from disease_guide import all_care as care
from vision import embedding, disease, second_opinion, supported_conditions, PV_LABELS, PV_ALIASES
from visual_screen import rank, candidates
from disease_guide import plant_aliases, condition_name

st.set_page_config(page_title="AgroCare • Plant health",page_icon="🌿")
coverage=supported_conditions()
pv_coverage={}
for raw in PV_LABELS:
    group,c=raw.split("__")
    for plant in PV_ALIASES.get(group,[]):pv_coverage.setdefault(plant,[]).append(condition_name(c))

def show_coverage():
    with st.expander("See supported plants and diseases"):
        st.write("37 selectable plant names across 35 crop groups with a trained disease model (173 usable crop/condition classes). Citrus and pepper names share crop groups. The second classifier covers 38 PlantVillage classes.")
        st.write("95 plant names for general visual identification and care. Houseplants and most ornamentals use experimental zero-shot visual sign matching, with user confirmation.")
        st.dataframe([{"Plant":p,"Trained conditions":", ".join(sorted(set(cs+pv_coverage.get(p,[]))))} for p,cs in sorted(coverage.items())],hide_index=True,width="stretch")
        st.caption("AI may confuse unrelated plants or conditions. A low model score or unsupported crop falls back to guided assessment. Some crop groups lack a healthy class. No photo can confirm a pathogen, soil chemistry or absence of disease.")
s=st.session_state
st.caption("🌿   AGROCARE     /     INDIA                                     •     SDG 2 & 15")
zones={
"Hot and dry":"Check moisture early in the morning. Mulch exposed soil and shelter sensitive pots from harsh afternoon sun.",
"Warm and humid":"Give leaves room to dry and inspect their undersides after humid nights.",
"Monsoon or heavy rain":"Clear blocked drains and check soil before irrigating again after rain.",
"Cool or hilly":"Check local frost forecasts and shelter tender pots on cold nights.",
"Mild or mixed":"Adjust watering to soil moisture and recent rainfall. Inspect new growth weekly."}
if 'profile' not in s:
    st.title("How’s your plant growing?")
    st.write("Check a leaf, explore possible causes and make a care plan for your field or garden.")
    with st.form('start'):
        name=st.text_input('First name or nickname',max_chars=30)
        region=st.text_input('State or region in India',placeholder='e.g. Tamil Nadu',max_chars=45)
        zone=st.selectbox('Current local conditions',zones,index=4)
        go=st.form_submit_button('Start a plant check →',type='primary',width='stretch')
        if go:
            if name.strip() and region.strip():
                s.profile=(name.strip(),region.strip(),zone)
                st.rerun()
            else:st.warning('Add a nickname and region to continue.')
    st.caption("Use a nickname and broad region. Photos are processed on the app server. The app does not save profiles, photos or chats to a database.")
    show_coverage()
    st.stop()
name,region,zone=s.profile
local=zones[zone]
with st.sidebar:
    st.header('Your garden')
    st.text(name+' · '+region)
    st.write(zone)
    st.info(local)
    if st.button('Reset session'):
        s.clear()
        st.rerun()
    st.caption("School project • SDG 2 Zero Hunger and SDG 15 Life on Land. Check symptoms before intervening to reduce unnecessary spraying.")
st.title('Plant health check')
st.text(f'{name}  /  {region}  ·  {zone}')
st.subheader('Identify your plant')
show_coverage()
mode=st.radio('Source',['Upload','Camera','By hand','Example'],horizontal=True,label_visibility='collapsed')
demo='https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/color/Tomato___Early_blight/0012b9d2-2130-4a06-a834-b1f3af34f57e___RS_Erly.B%208389.JPG'
DEMO_OPTIONS={
    'Tomato · Early blight':('Tomato',None,None,None),
    'Maize · Northern leaf blight':('Maize','cqin/unified_plant_disease','val',1700),
    'Apple · Scab':('Apple','cqin/unified_plant_disease','val',0),
    'Potato · Early blight':('Potato','cqin/unified_plant_disease','val',5100),
    'Rice · Brown spot':('Rice (paddy)','Project-AgML/rice_leaf_disease_classification_india','train',0)
}
@st.cache_data(show_spinner=False,ttl=3600)
def example(choice):
    plant,dataset,split,offset=DEMO_OPTIONS[choice]
    if dataset is None:
        res=requests.get(demo,timeout=30)
    else:
        rows=requests.get('https://datasets-server.huggingface.co/rows',params={
            'dataset':dataset,'config':'default','split':split,'offset':offset,'length':1},timeout=30)
        rows.raise_for_status()
        row=rows.json()['rows'][0]['row']
        expected={'Maize':('corn','northern_leaf_blight'),'Apple':('apple','scab'),'Potato':('potato','early_blight')}
        if plant in expected and (row.get('plant'),row.get('state'))!=expected[plant]:raise ValueError('Example label changed')
        if plant=='Rice (paddy)' and row.get('label')!=2:raise ValueError('Example label changed')
        res=requests.get(row['image']['src'],timeout=30)
    res.raise_for_status()
    return res.content

def photo(data):
    if len(data)>12*1024**2:raise ValueError()
    im=Image.open(io.BytesIO(data))
    if im.width*im.height>26000000 or min(im.size)<100:raise ValueError()
    im=ImageOps.exif_transpose(im).convert('RGB')
    im.thumbnail((1200,1200))
    return im

def run(key,data,fn):
    digest=hashlib.sha256(data).hexdigest()
    if s.get(key,(None,))[0]!=digest:
        with st.spinner('Reading the photo… First use downloads model weights and may take a few minutes.'):
            s[key]=(digest,fn(photo(data)))
    return s[key][1]

data=None
example_plant=None
if mode in ['Upload','Camera']:
    st.caption('Centre one plant in daylight. Include distinctive leaves, flowers or fruit. Avoid faces and identifying details.')
    f=st.camera_input('Take a photo') if mode=='Camera' else st.file_uploader('Plant photo',type=['jpg','jpeg','png','webp'])
    if f:data=f.getvalue()
    else:st.stop()
elif mode=='Example':
    demo_choice=st.selectbox('Choose a labelled example',list(DEMO_OPTIONS))
    example_plant=DEMO_OPTIONS[demo_choice][0]
    st.caption('Labelled public dataset example. The known plant is preselected. Samples may overlap model training data.')
    try:data=example(demo_choice)
    except Exception:
        st.warning('Example unavailable. Try your own photo or choose By hand.')
        st.stop()
suggestions=[]
visual=[]
leaf=None
key=mode
primary=None
photo_features=None
if data:
    key+=hashlib.sha256(data).hexdigest()
    try:im=photo(data)
    except Exception:
        st.error('Use a clear JPG, PNG or WebP from 100 px per side up to 26 megapixels and 12 MB.')
        st.stop()
    a,b=st.columns([2,3])
    a.image(im,width='stretch')
    try:
        photo_features=run('species',data,embedding)
        suggestions,visual=rank(photo_features)
        if suggestions:
            b.caption('General AI plant matches')
            b.write(' · '.join(suggestions))
        else:b.warning('No clear plant match. Try a different view or select the plant yourself.')
    except Exception:b.warning('General plant model unavailable. Select your plant below.')
    if st.checkbox('Use a separate close-up of the affected leaf',key='close'+key):
        leaf=st.camera_input('Leaf photo') if mode=='Camera' else st.file_uploader('Leaf close-up',type=['jpg','jpeg','png','webp'])
        if not leaf:st.stop()
        key+=hashlib.sha256(leaf.getvalue()).hexdigest()
        try:photo_features=run('detail',leaf.getvalue(),embedding)
        except Exception:photo_features=None
    scan_data=leaf.getvalue() if leaf else data
    try:
        primary=run('agri_v2',scan_data,disease)
        if primary['accepted']:
            suggestions=primary['plant_options']+suggestions
            b.caption('Crop model match')
            b.write(' / '.join(primary['plant_options']))
    except Exception:
        b.warning('Primary crop classifier unavailable. The secondary classifier or visual signs may still work.')
options=list(dict.fromkeys(suggestions+sorted(care)))
plant=st.selectbox('Confirm the plant or search by name',options,index=options.index(example_plant) if example_plant else None,key='plant'+key)
if not plant:st.stop()
key+=plant
st.subheader('Check the symptoms')
match=None
method='Manual symptom assessment'
if data:
    if photo_features is not None:
        _,visual=rank(photo_features,plant)
    if plant in coverage:
        if 'No obvious damage' not in coverage[plant]:
            st.caption('Primary model has no healthy class for this crop. It can overcall disease on healthy foliage.')
        if primary and primary['accepted'] and plant in primary['plant_options']:
            match=primary['condition'];method=primary['model']
            st.info(f"Crop model suggestion · {match}  /  Model score {primary['score']:.0%}")
            st.caption('Score from the calibrated model. Review the photo and visible signs. A high score does not guarantee a diagnosis.')
        else:
            st.warning('Primary crop model is unsure or suggests a different plant.')
        if plant in pv_coverage:
            with st.expander('Check a second pretrained model',expanded=match is None):
                if st.checkbox('Run PlantVillage DINOv2',value=match is None,key='second'+key):
                    try:
                        other=run('pv_v2',scan_data,second_opinion)
                        if other['accepted'] and plant in other['plant_options']:
                            st.write(f"{other['condition']} · Model score {other['score']:.0%}")
                            if match is None:
                                match=other['condition'];method=other['model']
                            elif match!=other['condition']:
                                st.warning('The models disagree. Compare the visible symptoms and seek confirmation.')
                                match=None;method='Manual assessment after conflicting model outputs'
                        else:st.caption('Second model is unsure or predicts a different crop.')
                    except Exception:st.warning('Second classifier unavailable.')
    else:st.info('No disease-trained classifier for this plant. The pretrained visual model can suggest signs to inspect.')
    if visual:
        st.caption('Experimental visual matches (CLIP) · '+ ' · '.join(visual))
        if match is None and method=='Manual symptom assessment':
            method='Experimental visual suggestions + manual assessment'
if plant in coverage:
    trained=coverage[plant]+pv_coverage.get(plant,[])
else:trained=['Root rot','Powdery mildew','Rust','Downy mildew','Anthracnose','Leaf spot','Nutrient stress']
condition_options=list(dict.fromkeys(([match] if match else [])+visual+signs+list(candidates(plant))+trained))
case=st.selectbox('Which sign or suggested condition fits best?',condition_options,index=0 if match else None,key='sign'+key+str(match))
if not case:st.stop()
if match!=case:
    method='User-confirmed symptom or condition; '+('visual screening available' if data else 'manual entry')
title,cause,spread,tip=cases[case]
with st.container(border=True):
    st.caption(plant.upper()+'   /   '+method)
    st.subheader(title)
    for heading,value in [('Possible cause',cause),('Can it spread?',spread),('What to do now',tip),('Routine care',care[plant]),('Local conditions',local)]:
        st.markdown('**'+heading+'**  \n'+value)
    st.caption('This is an educational estimate. If damage spreads rapidly, ask your nearest Krishi Vigyan Kendra to confirm the cause before treatment.')
st.subheader('Estimate soil texture')
texture='Texture unknown. Use the ribbon test on mineral soil. A leaf photo cannot establish soil texture, pH or nutrient levels.'
st.caption('For mineral soil only. Skip for cocopeat and commercial potting mixes. Moisten a small sample until putty-like, form a ball and press it between thumb and finger into a thin ribbon.')
ribbons=['Cannot form a ball','Ball only, no ribbon','Under 2.5 cm','2.5 to 5 cm','Over 5 cm']
feel=['Gritty','Neither dominates','Smooth']
r=st.selectbox('How long is the ribbon before it breaks?',ribbons,index=None,placeholder='Optional • choose an observation')
if r:
    i=ribbons.index(r)
    f=st.radio('Rub a wet pinch. How does it feel?',feel,horizontal=True,index=None) if i>=2 else feel[0]
    if f:
        kind=soil(i,feel.index(f))
        advice='Check frequently for drying and use mulch.' if i<2 or kind=='Sandy loam' else 'Check for slow drainage and avoid compacting wet soil.' if i>=3 else 'Maintain organic matter and check moisture below the surface.'
        texture='Estimated texture — '+kind+'. '+advice
        st.success(texture)
report='\n\n'.join(['AgroCare | '+plant,region+' / '+zone,'Observation: '+case,'Assessment method: '+method,title,'Cause: '+cause,'Spread: '+spread,'Prevention: '+tip,care[plant],local,texture,'Educational screening only. Confirm with a local crop adviser.'])
st.download_button('Download care plan',report,'AgroCare.txt','text/plain')
st.subheader('Ask about your plant')
st.caption('Rule-based chat • Describe one symptom or ask about spread, prevention, soil or watering.')
context=(key,case,texture)
if s.get('context')!=context:s.context=context;s.history=[]
if q:=st.chat_input('e.g. My leaves have fine webs',max_chars=350):
    reply=answer(q,case,plant,texture,local,care)
    s.history=(s.history+[(q,reply)])[-12:]
for question,reply in reversed(s.history):
    st.chat_message('user').text(question)
    st.chat_message('assistant').write(reply)

