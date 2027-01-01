"""Optional regeneration: tokenizers==0.21.4 and Xenova CLIP text model."""
from pathlib import Path
from tokenizers import Tokenizer
import numpy as np, onnxruntime as ort, base64, sys
from visual_screen import prompts, norm, all_care, reject
root=Path(sys.argv[1] if len(sys.argv)>1 else 'models')
t=Tokenizer.from_file(str(root/'tokenizer.json'))
t.enable_padding(pad_id=49407)
opt=ort.SessionOptions();opt.intra_op_num_threads=2
m=ort.InferenceSession(str(root/'text.onnx'),opt,providers=['CPUExecutionProvider'])
def encode(lines):
    out=[]
    for i in range(0,len(lines),8):
        ids=np.array([x.ids for x in t.encode_batch(lines[i:i+8])])
        out.extend(m.run(None,{'input_ids':ids})[0])
    return norm(np.array(out))
a=norm(sum(encode([template.format(p) for p in all_care]) for template in ['a photo of a {} plant','a closeup of leaves of {}','{} growing in India']))
b=encode(['a photo of '+p for p in reject])
c=norm(sum(encode([v[i] for v in prompts.values()]) for i in range(3)))
Path('visual_vectors.txt').write_text(base64.b64encode(np.vstack([a,b,c]).astype('float16')).decode())
