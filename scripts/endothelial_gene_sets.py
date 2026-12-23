SETS = {
 'KLF2/4 protective program': ['KLF2', 'KLF4', 'NOS3', 'THBD', 'ASS1', 'PI16', 'TEK'],
 'Inflammatory activation': ['ICAM1', 'VCAM1', 'SELE', 'SELP', 'CCL2', 'CXCL2', 'IL6', 'NFKBIA'],
 'Interferon response': ['ISG15', 'IFI6', 'IFIT1', 'IFIT3', 'MX1', 'IFI44L', 'STAT1', 'CXCL10', 'IFITM3'],
 'Antigen presentation (MHC II)': ['HLA-DRA', 'HLA-DRB1', 'HLA-DPA1', 'HLA-DPB1', 'CD74', 'CIITA'],
 'Pro-thrombotic': ['VWF', 'F3', 'SERPINE1', 'PLAT', 'F8'],
}
EXTRA = ['ACE2', 'PLCG2', 'PECAM1', 'CDH5', 'ERG', 'HIF1A', 'VEGFA', 'ANGPT2', 'ESM1', 'CA4', 'RGCC', 'APLN', 'ACKR1', 'GJA5', 'HEY1', 'SOX17', 'FOS', 'JUN', 'EGR1', 'HSPA1A', 'ATF3',
         'ID1', 'ID3', 'KANK3', 'SORBS2', 'SMAD6', 'SMAD7', 'BMPR2', 'ACVRL1', 'ENG', 'GDF2', 'EGFL7', 'IFI27', 'FABP4', 'FABP5', 'NFKBIA', 'TXNIP']
GENES = sorted({g for v in SETS.values() for g in v} | set(EXTRA))

QUIESCENCE = ['KLF2', 'ID1', 'ID3', 'KANK3', 'RGCC']

CAP2 = ['Car4', 'Apln', 'Ednrb', 'Tbx2', 'Sirpa', 'Fibin', 'Chst1']
CAP1 = ['Gpihbp1', 'Aplnr', 'Plvap', 'Kit', 'Il7r', 'Hpgd', 'Sema3c']
P53 = ['Cdkn1a', 'Mdm2', 'Bax', 'Eda2r', 'Phlda3', 'Ccng1', 'Zmat3', 'Trp53inp1', 'Aen', 'Sesn2', 'Bbc3', 'Gtse1', 'Ei24']
