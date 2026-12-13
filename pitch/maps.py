import json, sys, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import RegularPolyCollection
W=sys.argv[1]; d=json.load(open(f'{W}/data/analysis/spatial_nlrp3.json'))['maps']
ramp=['#E4DFD4','#C9BFAE','#8F8676','#4A453E','#171717']  # light paper -> ink
for key,out in [('Right atrium · HCAHeartST10238251','ed_map_healthy.png'),('Remodeled right atrium · 9A','ed_map_remodeled.png')]:
    a=np.array(d[key]); x,y,mz,n=a[:,0],a[:,1],a[:,2],a[:,3]
    bins=np.digitize(mz,[-0.25,0.5,1.25,2.0]); cols=[ramp[b] for b in bins]
    span=max(x.max()-x.min(), y.max()-y.min())
    fig,ax=plt.subplots(figsize=(6,6*(y.max()-y.min())/(x.max()-x.min())),dpi=220)
    # spot pitch ~ nearest-neighbour distance
    from scipy.spatial import cKDTree
    dd,_=cKDTree(np.c_[x,y]).query(np.c_[x,y],k=2); pitch=np.median(dd[:,1])
    ax.set_xlim(x.min()-pitch,x.max()+pitch); ax.set_ylim(y.max()+pitch,y.min()-pitch); ax.set_aspect('equal'); ax.axis('off')
    fig.canvas.draw(); ppd=ax.transData.transform((pitch,0))[0]-ax.transData.transform((0,0))[0]
    r_pt=ppd*72/fig.dpi*0.55
    ax.scatter(x,y,s=(2*r_pt)**2*0.75,c=cols,marker='h',linewidths=0)
    m=n>0; ax.scatter(x[m],y[m],s=(2*r_pt)**2*0.95,c='#C8350F',marker='h',linewidths=0,zorder=3)
    fig.subplots_adjust(0,0,1,1); fig.savefig(f'{W}/pitch/img/{out}',transparent=True); print(out, len(a), int(m.sum()))
