"""Miniatura legible en móvil con el fotograma de Sara de este mismo video."""
from prism_reel_art import *
im=base().copy()
pic=still("sara2.png")
camera(im,pic,(860,0,1060,1080),(470,354,1),0)
alpha=np.clip(np.arange(0,1060)/310,0,1)
mask=Image.fromarray(np.tile((255*(1-alpha**2*(3-2*alpha))).astype(np.uint8),(1080,1)))
im.paste(base().crop((860,0,1920,1080)),(860,0),mask)
prism(im,142,128,93)
txt(im,216,95,'PRISM AI',59,white,800)
txt(im,103,301,'45 demoras',159,white,800,fit=1010)
txt(im,106,496,'sin reclamo',159,mint,800,fit=1000)
line(im,[(116,752),(920,752)],purple,3)
txt(im,118,809,'¿Cómo las detectó la IA?',59,white,750,fit=869)
txt(im,121,974,'ESTEBAN CASTAÑEDA MORALES    ·    CASO FICTICIO',27,soft,690)
im.resize((1280,720),Image.Resampling.LANCZOS).save(VIDEO/'PRISM-Portada.jpg',quality=96,subsampling=0)
im.resize((550,310)).save(WORK/'cover.jpg')

