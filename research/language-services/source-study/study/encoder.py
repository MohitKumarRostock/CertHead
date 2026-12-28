"""Pinned local MiniLM encoder. Inputs are processed separately."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[key]='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import sys,csv,gzip,hashlib,time
from pathlib import Path
import numpy as np
import onnxruntime as rt
from tokenizers import Tokenizer
from sklearn.feature_extraction.text import TfidfVectorizer
ROOT=Path(__file__).resolve().parent
SHA={
'tokenizer.json':'be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037',
'onnx/model.onnx':'6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452'}
def get(base,name):
    p=base/name
    if hashlib.sha256(p.read_bytes()).hexdigest()!=SHA[name]:raise ValueError(name)
    return p

def encode(model,texts,measure=None):
    t0=time.process_time_ns()
    opts=rt.SessionOptions()
    opts.intra_op_num_threads=2
    opts.inter_op_num_threads=1
    opts.execution_mode=rt.ExecutionMode.ORT_SEQUENTIAL
    opts.use_deterministic_compute=True
    session=rt.InferenceSession(str(get(model,'onnx/model.onnx')),sess_options=opts,providers=['CPUExecutionProvider'])
    tok=Tokenizer.from_file(str(get(model,'tokenizer.json')))
    tok.enable_truncation(max_length=256);tok.no_padding()
    t1=time.process_time_ns()
    tokens=[q.ids for q in tok.encode_batch(texts)]
    # Single-record inference keeps co-batch inputs from affecting any other prediction.
    ans=np.empty((len(tokens),384),dtype=np.float64);s=time.monotonic()
    for i,row in enumerate(tokens):
        x=np.array([row],dtype=np.int64)
        v=session.run(['last_hidden_state'],dict(input_ids=x,attention_mask=np.ones_like(x),token_type_ids=np.zeros_like(x)))[0]
        ans[i]=v[0].mean(axis=0,dtype=np.float64)
        if (i+1)%1000==0:print('local embeddings',i+1,round(time.monotonic()-s,1),flush=True)
    if measure is not None:measure.update(load=t1-t0,encode=time.process_time_ns()-t1)
    return ans/np.linalg.norm(ans,axis=1,keepdims=True)

