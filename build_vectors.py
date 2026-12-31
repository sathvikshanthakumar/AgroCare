from guide import *
from tokenizers import Tokenizer
import numpy as np,onnxruntime as ort,base64
tok=Tokenizer.from_file('models/tokenizer.json')
tok.enable_padding(pad_id=49407)
opt=ort.SessionOptions()
opt.intra_op_num_threads=3
m=ort.InferenceSession('models/text_model_quantized.onnx',opt)
def norm(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def encode(lines):
 out=[]
 for i in range(0,len(lines),8):
  ids=np.array([e.ids for e in tok.encode_batch(lines[i:i+8])])
  out.extend(m.run(None,{'input_ids':ids})[0])
 return norm(np.array(out))
a=norm(sum(encode([template.format(p) for p in care]) for template in ['a photo of a {} plant','a closeup of the leaves of {}','{} growing in India']))
b=encode(['a photo of '+p for p in reject])
c=encode(['a healthy green plant leaf','a diseased leaf with dark brown spots','yellowing plant leaves','white powdery mildew on a leaf','curled mottled leaves','a wilted drooping plant','orange rust pustules on leaf','tiny spider mite webs on leaves','insect holes in a leaf'])
open('vectors.txt','w').write(base64.b64encode(np.vstack([a,b,c]).astype('float16')).decode())
