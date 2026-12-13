"""Regenerate the slide 8 panel from the archived per-donor analysis."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import sem, t
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = json.loads((root.parent / 'data/analysis/af_ellinor.json').read_text())
tests = {r['ct']: r for r in data['af_tests'] if r['gene'] == 'NLRP3'}
ink = '#182638'
fig, axes = plt.subplots(1, 4, figsize=(12, 3.9))
fig.subplots_adjust(left=.053, right=.985, bottom=.24, top=.845, wspace=.42)
for i, (ax, (key, title)) in enumerate(zip(axes, [
    ('Macrophage','Macrophages'), ('Endothelial','Endothelial'),
    ('Fibroblast','Fibroblasts'), ('Cardiomyocyte','Heart muscle')])):
    result = tests[key]
    scale = 1.1 if i == 0 else .26
    ax.set_ylim(-.035*scale,scale)
    ax.set_xlim(-.5,1.5)
    ax.set_yticks(np.arange(6)*(.2 if i==0 else .05))
    ax.set_xticks([0,1],['AF','No AF'])
    ax.tick_params(length=0,labelsize=12,colors=ink,pad=5)
    ax.spines[:].set_visible(False)
    ax.grid(axis='y',color='#D9DFE3',lw=.8)
    ax.set_axisbelow(True)
    ax.set_title(title,fontsize=15,weight='bold',color=ink,pad=10)
    ax.text(.5,-.29,f"Adjusted p = {result['p_bh']:.2f}",transform=ax.transAxes,
            ha='center',fontsize=12,color=ink)
    for j,(group,field,color) in enumerate([('AF','af','#B33E24'),('No AF','ctrl','#22547B')]):
        v = np.sort([d['NLRP3|'+key] for d in data['donor_table'] if d['grp']==group])
        assert len(v)==result['n_'+field] and abs(v.mean()-result[field]) < .00051
        half = t.ppf(.975,len(v)-1)*sem(v)
        # Place close points side by side without changing their measured values.
        offsets = []
        for k,y in enumerate(v):
            choices = [0,.09,-.09,.18,-.18,.27,-.27,.36,-.36]
            offsets.append(next(x for x in choices if all(((x-z)/.089)**2+((y-v[l])/(.041*scale))**2>=1 for l,z in enumerate(offsets))))
        ax.scatter(j-.1+np.array(offsets),v,s=34,color=color,alpha=.78,edgecolors='white',lw=.5)
        ax.errorbar(j+.30,v.mean(),yerr=half,fmt='D',ms=6,color=ink,lw=1.7,capsize=4,zorder=4)
fig.savefig(root/'assets/af-donors.png',dpi=220)
