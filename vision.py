from pathlib import Path
from functools import lru_cache
import tempfile, hashlib, json, threading
import requests
import numpy as np
from PIL import Image, ImageOps
from disease_guide import plant_aliases, condition_name
from visual_screen import rank

ROOT=Path(tempfile.gettempdir())/'agrocare-v2'
ROOT.mkdir(exist_ok=True)
BASE='https://huggingface.co/'
ARTIFACTS={
'clip':('Xenova/clip-vit-base-patch32/resolve/main/onnx/vision_model_quantized.onnx','583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299'),
'agri':('hojayfa-sir/agrivision-plant-disease/resolve/7deb7d3424a7e52fd40b5d366faddf47438364a7/agrivision_int8.onnx','ee2239c3e679b98a224a19944e6eddefd900841acee112bf745b6558c8e4759b'),
'pv':('rodynaemad/plant-disease-dinov2-small/resolve/06ebf5e308e100fd000d738c42b059ebb5f58a16/onnx/model_with_features_quantized.onnx','907fe4ed9d5f3fa6f6f6a9321a4564766e5136a2f316a2b23c930c3bfa13d72b')}
# Serialize model loading and evict least-recently-used sessions to limit RAM.
lock=threading.RLock()
def fetch(name):
    url,expected=ARTIFACTS[name]
    path=ROOT/(name+'.onnx')
    if path.is_file():
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()==expected:return path
    tmp=None
    try:
        with requests.get(BASE+url,stream=True,timeout=(15,120)) as r:
            r.raise_for_status()
            h=hashlib.sha256()
            with tempfile.NamedTemporaryFile(dir=ROOT,delete=False) as out:
                tmp=Path(out.name)
                for block in r.iter_content(262144):
                    out.write(block);h.update(block)
        if h.hexdigest()!=expected:raise ValueError('Unexpected model checksum')
        tmp.replace(path)
        return path
    finally:
        if tmp and tmp.exists():tmp.unlink()

@lru_cache(maxsize=2)
def model(name):
    import onnxruntime as ort
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    opt.inter_op_num_threads=1
    return ort.InferenceSession(str(fetch(name)),opt,providers=['CPUExecutionProvider'])

def preprocess(img,size,mean,std,method):
    img=img.convert('RGB')
    if method=='fit':
        img=ImageOps.fit(img,(size,size),method=Image.Resampling.BICUBIC)
    elif method=='centre':
        w,h=img.size
        scale=256/min(w,h)
        img=img.resize((round(w*scale),round(h*scale)),Image.Resampling.BICUBIC)
        w,h=img.size; i=(w-size)//2;j=(h-size)//2
        img=img.crop((i,j,i+size,j+size))
    else:img=img.resize((size,size),Image.Resampling.BILINEAR)
    x=np.asarray(img,dtype='float32')/255
    x=((x-np.array(mean,dtype='float32'))/np.array(std,dtype='float32')).transpose(2,0,1)[None]
    return np.ascontiguousarray(x,dtype='float32')

def inference(name,x):
    with lock:
        m=model(name)
        return m.run(None,{m.get_inputs()[0].name:x})[0][0]

def embedding(img):
    return inference('clip',preprocess(img,224,[.48145466,.4578275,.40821073],[.26862954,.26130258,.27577711],'fit'))

def identify(img):
    return rank(embedding(img))

def softmax(v,temperature=1.):
    val=np.asarray(v,dtype='float64')/temperature
    p=np.exp(val-val.max())
    return p/p.sum()

CONFIG=json.loads(Path(__file__).with_name('model_config.json').read_text())
labels=CONFIG['classes']
# Exact PlantVillage DINOv2 output order from its pinned config.json.
PV_LABELS=[
'apple__scab','apple__black_rot','apple__rust','apple__healthy','blueberry__healthy','cherry__powdery_mildew','cherry__healthy',
'corn__gray_leaf_spot','corn__rust','corn__northern_leaf_blight','corn__healthy',
'grape__black_rot','grape__esca','grape__leaf_spot','grape__healthy','citrus__citrus_greening',
'peach__bacterial_spot','peach__healthy','pepper__bacterial_spot','pepper__healthy',
'potato__early_blight','potato__late_blight','potato__healthy','raspberry__healthy','soybean__healthy',
'zucchini__powdery_mildew','strawberry__leaf_scorch','strawberry__healthy',
'tomato__bacterial_spot','tomato__early_blight','tomato__late_blight','tomato__leaf_mold',
'tomato__septoria_leaf_spot','tomato__spider_mites','tomato__target_spot','tomato__yellow_leaf_curl_virus','tomato__mosaic_virus','tomato__healthy']

def result(v,classes,temp,threshold,name,aliases=plant_aliases):
    if len(v)!=len(classes) or not np.isfinite(v).all():raise ValueError('Invalid classifier output')
    p=softmax(v,temp);i=int(p.argmax());group,condition=classes[i].split('__')
    return {'plant_options':aliases.get(group,[]),'group':group,'condition':condition_name(condition),
            'score':float(p[i]),'accepted':bool(group in aliases and p[i]>=threshold),
            'model':name}

def disease(img):
    return result(inference('agri',preprocess(img,224,CONFIG['mean'],CONFIG['std'],'direct')),
                  labels,CONFIG['temperature'],CONFIG['abstain_threshold'],'AgriVision (177 classes)')

PV_ALIASES={**plant_aliases,'citrus':['Orange'],'pepper':['Capsicum']}

def second_opinion(img):
    return result(inference('pv',preprocess(img,224,[.485,.456,.406],[.229,.224,.225],'centre')),
                  PV_LABELS,1.,.85,'PlantVillage DINOv2 (38 classes)',PV_ALIASES)

def supported_conditions():
    out={}
    for x in labels:
        group,condition=x.split('__')
        for plant in plant_aliases.get(group,[]):
            out.setdefault(plant,[]).append(condition_name(condition))
    return out
