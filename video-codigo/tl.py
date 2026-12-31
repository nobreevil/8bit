"""Linha do tempo: u = segundo do video, t = tempo da historia. 160 BPM."""
import numpy as np
BT=.375; END=36.75
K=[(0,0),(3,3.2),(5.25,5.5),(7.5,7.98),(9,9.55),(11.25,12.4),(17.25,16.75),(18.75,18.95),(19.5,19.6),(22.5,22.4),(26.25,26.2),(31.5,30.65),(33,33.9),(33.75,35.75),(36.75,38.75)]
A_,B_=zip(*K)
warp=lambda u:float(np.interp(u,A_,B_)); inv=lambda t:float(np.interp(t,B_,A_))
# fichas: inicio, fim, retrato, nome, explicacao
FICHAS=[(.3,2.3,'halter','VOLTA AO TREINO','O músculo perdeu o costume'),
 (3.3,5.1,'fibra','FIBRAS MUSCULARES','Encurtam e puxam o braço'),
 (5.55,7.4,'sarc','SARCÔMERO','Peça da fibra que estica e encolhe'),
 (7.65,8.95,'snap','MICROLESÃO','Esforço demais: ela se rompe'),
 (9.35,11.15,'frag','RESTOS DA FIBRA','Avisam o corpo do estrago'),
 (11.5,14.1,'neu','NEUTRÓFILO','Defesa: chega primeiro e limpa'),
 (14.3,15.65,'drop','INCHAÇO','Líquido vaza e aperta tudo'),
 (15.8,17.2,'nervo','NERVO','Inflamado, fica bem sensível'),
 (17.6,19.4,'triste','DOR MUSCULAR TARDIA','Pior entre 1 e 3 dias depois'),
 (19.75,22.4,'bolt','ESTICOU, DOEU','O nervo avisa o cérebro'),
 (22.7,26.1,'mac','MACRÓFAGO','Come os restos e pede conserto'),
 (26.4,29.1,'sat','CÉLULA-SATÉLITE','Se funde à fibra e conserta'),
 (29.4,31.3,'forte','FIBRA MAIS FORTE','Pronta para o próximo treino'),
 (31.85,33.6,'feliz','SEM DOR','Agora dá para esticar o braço'),
 (34.0,36.55,'halter','DICA','Volte leve e aumente aos poucos')]
MORDIDA=[23.25+.375*k for k in range(7)]          # macrofago morde na batida
CHEGA=[11.45+.1875*k for k in range(8)]           # neutrofilos saltam do vaso
GRUDA=[26.625+.25*k for k in range(6)]            # celulas-satelite encaixam
