INFLAM = ['NLRP3', 'PYCARD', 'CASP1', 'IL1B', 'IL18', 'GSDMD', 'NEK7', 'P2RX7', 'TXNIP', 'NLRP1', 'NLRC4', 'AIM2', 'CASP4', 'IL1RN', 'GSDME']
CORE = ['NLRP3', 'PYCARD', 'CASP1', 'IL1B', 'GSDMD']   # the sensor, adaptor, protease, cytokine, pore
MARKERS = {'Cardiomyocyte': ['TTN', 'MYH6', 'NPPA', 'RYR2'], 'Fibroblast': ['DCN', 'PDGFRA', 'LUM', 'ABCA8'], 'Macrophage': ['CD163', 'F13A1', 'MRC1', 'LYVE1'],
           'Monocyte': ['FCN1', 'S100A8', 'CD14'], 'Lymphoid': ['PTPRC', 'CD3E', 'NKG7'], 'Endothelial': ['VWF', 'PECAM1', 'CDH5'], 'Pericyte': ['RGS5', 'KCNJ8'],
           'Smooth muscle': ['MYH11'], 'Adipocyte': ['ADIPOQ'], 'Neural': ['NRXN1', 'PLP1']}
# genes found only in immune cells; their level in cardiomyocyte nuclei estimates ambient (soup) contamination
AMBIENT_IMMUNE = ['CD163', 'F13A1', 'MRC1', 'PTPRC', 'CD74', 'TYROBP', 'FCER1G']
GENES = sorted(set(INFLAM) | {g for v in MARKERS.values() for g in v} | set(AMBIENT_IMMUNE) | {'ATRNL1', 'SPP1', 'TREM2'})
