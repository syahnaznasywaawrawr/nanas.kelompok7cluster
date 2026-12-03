from cluster_model import load_data,predict
import numpy as np
cities,model=load_data()
labels=np.array([predict(row,model)[0] for row in cities.to_dict('records')])
assert len(cities)==7173
assert (labels==cities.Cluster.to_numpy()).all()
assert np.bincount(labels).tolist()==[332,1477,5364]
print('PASS: 7173/7173 labels match saved deployment dataset; counts 332/1477/5364.')
for f,v in [('Census_Population',0),('Larceny_Theft_Rate',-1),('Population_Growth_Rate',-101),('Median_Household_Income',float('nan'))]:
    row=cities.iloc[0].to_dict();row[f]=v
    try: predict(row,model)
    except ValueError: continue
    raise AssertionError(f)
print('PASS: 4 invalid input cases rejected.')
