import streamlit as st
from PIL import Image,ImageOps
import io,hashlib,requests
from guide import care,signs,cases,soil,answer
from vision import identify,disease

st.set_page_config(page_title="AgroCare • Plant health",page_icon="🌿")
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
st.subheader('01   Identify your plant')
mode=st.radio('Source',['Upload','Camera','By hand','Example'],horizontal=True,label_visibility='collapsed')
demo='https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/color/Tomato___Early_blight/0012b9d2-2130-4a06-a834-b1f3af34f57e___RS_Erly.B%208389.JPG'
@st.cache_data(show_spinner=False)
def example():
    res=requests.get(demo,timeout=20)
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
if mode in ['Upload','Camera']:
    st.caption('Centre one plant in daylight. Include distinctive leaves, flowers or fruit. Avoid faces and identifying details.')
    f=st.camera_input('Take a photo') if mode=='Camera' else st.file_uploader('Plant photo',type=['jpg','jpeg','png','webp'])
    if f:data=f.getvalue()
    else:st.stop()
elif mode=='Example':
    st.caption('Labelled PlantVillage example • Tomato with early blight. The known plant is preselected. Compare the model predictions below.')
    try:data=example()
    except Exception:
        st.warning('Example unavailable. Try your own photo or choose By hand.')
        st.stop()
suggestions=[]
visual=None
leaf=None
key=mode
if data:
    key+=hashlib.sha256(data).hexdigest()
    try:im=photo(data)
    except Exception:
        st.error('Use a clear JPG, PNG or WebP from 100 px per side up to 26 megapixels and 12 MB.')
        st.stop()
    a,b=st.columns([2,3])
    a.image(im,width='stretch')
    try:
        suggestions,visual=run('species',data,identify)
        if suggestions:
            b.caption('VISUAL MATCHES • CHECK BEFORE USE')
            b.write(' · '.join(suggestions))
            b.write('Possible sign — '+visual)
        else:b.warning('No clear plant match. Try a different view or select the plant yourself.')
    except Exception: b.warning('Plant model unavailable. Select your plant below.')
    if st.checkbox('Use a separate close-up of the affected leaf',key='close'+key):
        leaf=st.camera_input('Leaf photo') if mode=='Camera' else st.file_uploader('Leaf close-up',type=['jpg','jpeg','png','webp'])
        if not leaf:st.stop()
        key+=hashlib.sha256(leaf.getvalue()).hexdigest()
        try:
            _,visual=run('detail',leaf.getvalue(),identify)
        except Exception:visual=None
    st.caption('The specialist model only knows tomato, potato and capsicum. Ignore its guess if you have another plant.')
    try:
        crop,label,score=run('specialist',leaf.getvalue() if leaf else data,disease)
        if score>=.65:
            st.info(f'Specialist match · {crop} — {label}  /  Model score {score:.0%}')
            st.caption('A score ranks known classes. Even a high score can be wrong on a different crop or a field photo.')
        else:crop=None
    except Exception:
        crop=None
        st.warning('Leaf classifier unavailable. Use the visible symptoms below.')
else:crop=None
options=list(dict.fromkeys(suggestions+sorted(care)))
plant=st.selectbox('Confirm the plant or search by name',options,index=options.index('Tomato') if mode=='Example' else None,key='plant'+key)
if not plant:st.stop()
key+=plant
st.subheader('02   Check the symptoms')
match=label if crop==plant else visual
choices=list(dict.fromkeys(([match] if match else [])+signs))
case=st.selectbox('Which sign or suggested condition fits best?',choices,index=0 if match else None,key='sign'+key)
if not case:st.stop()
title,cause,spread,tip=cases[case]
with st.container(border=True):
    st.caption(plant.upper()+'   /   SCREENING RESULT')
    st.subheader(title)
    for heading,value in [('Possible cause',cause),('Can it spread?',spread),('What to do now',tip),('Routine care',care[plant]),('Local conditions',local)]:
        st.markdown('**'+heading+'**  \n'+value)
    st.caption('This is an educational estimate. If damage spreads rapidly, ask your nearest Krishi Vigyan Kendra to confirm the cause before treatment.')
st.subheader('03   Estimate soil texture')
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
report='\n\n'.join(['AgroCare | '+plant,region+' / '+zone,'Observation: '+case,title,'Cause: '+cause,'Spread: '+spread,'Prevention: '+tip,care[plant],local,texture,'Educational screening only. Confirm with a local crop adviser.'])
st.download_button('Download care plan',report,'AgroCare.txt','text/plain')
st.subheader('04   Ask about your plant')
st.caption('Rule-based chat • Describe one symptom or ask about spread, prevention, soil or watering.')
context=(key,case,texture)
if s.get('context')!=context:s.context=context;s.history=[]
if q:=st.chat_input('e.g. My leaves have fine webs',max_chars=350):
    s.history=(s.history+[(q,answer(q,case,plant,texture,local))])[-12:]
for question,reply in reversed(s.history):
    st.chat_message('user').text(question)
    st.chat_message('assistant').write(reply)
