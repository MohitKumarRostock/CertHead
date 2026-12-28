"""Ranking uses only task text and procedure titles."""
from encoder import encode
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
def lexical(tasks,headings):
    scores=np.zeros((len(tasks),len(headings)))
    for mode,grams in [('word',(1,2)),('char_wb',(3,5))]:
        arr=TfidfVectorizer(analyzer=mode,ngram_range=grams,sublinear_tf=True).fit_transform(tasks+headings)
        scores+=.5*(arr[:len(tasks)]@arr[len(tasks):].T).toarray()
    return np.argsort(-scores,axis=1,kind='stable')
def neural(tasks,headings,embedding):
    scores=np.stack([embedding[x] for x in tasks])@np.stack([embedding[x] for x in headings]).T
    return np.argsort(-scores,axis=1,kind='stable')
