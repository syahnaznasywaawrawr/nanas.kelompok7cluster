"""Fixed K-Means inference from the Group 7 deployment model."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parent

def load_data():
    model = json.loads((ROOT/'data/model.json').read_text())
    cities = pd.read_csv(ROOT/'data/cities.csv', dtype={'Place_FIPS':str})
    return cities, model

def predict(values, model):
    x = np.asarray([values[f] for f in model['features']], dtype=float)
    mask = np.array([f in model['log_features'] for f in model['features']])
    if not np.isfinite(x).all() or (x[mask]<0).any() or values['Census_Population']<=0 or values['Population_Growth_Rate'] < -100:
        raise ValueError('Masukkan nilai numerik valid, populasi positif, dan pertumbuhan minimal -100%.')
    x[mask] = np.log1p(x[mask])
    x = (x-np.asarray(model['center']))/np.asarray(model['scale'])*np.sqrt(model['weights'])
    distances = np.linalg.norm(np.asarray(model['centroids'])-x, axis=1)
    if not np.isfinite(distances).all(): raise ValueError('Input di luar rentang numerik.')
    return int(np.argmin(distances)), distances

def relative_scores(values, cities, model):
    # Empirical midrank percentile for an additional observation, relative to fixed reference.
    ps=[]
    for f in model['features']:
        a=cities[f].to_numpy(); v=values[f]
        ps.append(100*((a<v).sum()+0.5*(a==v).sum())/len(a))
    return float(np.mean(ps[:5])),float(np.mean(ps[5:]))
