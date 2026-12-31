from pathlib import Path
from functools import lru_cache
import tempfile, hashlib, base64
import requests
import numpy as np
from PIL import Image, ImageOps
from guide import care, signs, reject

V='vision_model_quantized.onnx'
D='model.onnx'
files={V:'583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299',
       D:'c6a962f699ddc820108231b23454b6a4e242407044c2c2514a0f6294d35428fc',
       D+'.data':'c03d114add89db13d850e5bbe0a7c09040cf6caf1acfbbd489c21234fa6dcb5e'}
root=Path(tempfile.gettempdir())/'agrocare-v1'
def fetch(name):
    root.mkdir(exist_ok=True)
    path=root/name
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==files[name]:
        return path
    repo='Xenova/clip-vit-base-patch32/resolve/main/onnx/' if name==V else 'imaflower/plantvillage-mobilenetv3/resolve/main/'
    with requests.get('https://huggingface.co/'+repo+name,stream=True,timeout=(10,90)) as res:
        res.raise_for_status()
        h=hashlib.sha256()
        with tempfile.NamedTemporaryFile(dir=root,delete=False) as out:
            for block in res.iter_content(262144):
                out.write(block)
                h.update(block)
        tmp=Path(out.name)
        if h.hexdigest()!=files[name]:
            tmp.unlink()
            raise ValueError('Unexpected weights')
        tmp.replace(path)
    return path

@lru_cache(maxsize=2)
def model(name):
    import onnxruntime as ort
    if name==D:
        fetch(D+'.data')
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    return ort.InferenceSession(str(fetch(name)),opt,providers=['CPUExecutionProvider'])

def predict(img,name,mean,std):
    x=np.asarray(ImageOps.fit(img,(224,224),method=Image.Resampling.BICUBIC))/255
    x=((x-mean)/std).transpose(2,0,1)[None].astype('float32')
    return model(name).run(None,{'pixel_values' if name==V else 'input':x})[0][0]

def identify(img):
    v=predict(img,V,[.48145466,.4578275,.40821073],[.26862954,.26130258,.27577711])
    weights=Path(__file__).with_name('vectors.txt').read_text()
    scores=np.frombuffer(base64.b64decode(weights),dtype='float16').reshape(-1,512)@(v/np.linalg.norm(v))
    p=len(care)
    if scores[:p].max() <= scores[p:p+len(reject)].max():
        return [],None
    return [list(care)[i] for i in scores[:p].argsort()[-3:][::-1]],signs[scores[-len(signs):].argmax()]

labels=['Bacterial spot','No obvious damage','Early blight','Late blight','No obvious damage',
        'Bacterial spot','Early blight','Late blight','Leaf mould','Septoria leaf spot','Fine webs',
        'Target spot','Yellow leaf curl virus','Mosaic virus','No obvious damage']
crops=['Capsicum']*2+['Potato']*3+['Tomato']*10
def disease(img):
    v=predict(img,D,[.485,.456,.406],[.229,.224,.225])
    i=v.argmax()
    score=1/np.exp(v-v.max()).sum()
    return crops[i],labels[i],float(score)
