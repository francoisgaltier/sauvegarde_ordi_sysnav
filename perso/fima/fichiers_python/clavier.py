#on va faire un clavier pour calculer la distance entre chaque touche 
import math
from scipy.stats import chi2

class lettres:
    def __init__(self,lettre,abscisse,ordonnee,):
        self.lettre  = lettre
        self.abscisse = abscisse
        self.ordonnee = ordonnee

    def calcul_distance_entre_deux_lettres(lettre1,lettre2):
        return     ((lettre1.abscisse-lettre2.abscisse)**2+(lettre1.ordonnee-lettre2.ordonnee)**2)**0.5
    


a = lettres('a',1,3) 
b = lettres('b',6,1) 
c = lettres('c',3.5,1)
d = lettres('d',3.2,2) 
e = lettres('e',3,3) 
f = lettres('f',4.2,2)
g = lettres('g',5,2) 
h = lettres('h',6.2,2) 
i = lettres('i',8,3)
j = lettres('j',7.5,2) 
k = lettres('k',8.5,2) 
l = lettres('l',9.5,2)
m = lettres('m',10.5,2) 
n = lettres('n',6.7,1) 
o = lettres('o',9,3)
p = lettres('p',10,3) 
q = lettres('q',1.2,2) 
r = lettres('r',4,3)
s = lettres('s',2.2,2) 
t = lettres('t',5,3) 
u = lettres('u',7,3)
v = lettres('v',4.8,1) 
w = lettres('w',1.4,1) 
x = lettres('x',2.5,1)
y = lettres('y',6,3) 
z = lettres('z',2,3)

print(lettres.calcul_distance_entre_deux_lettres(a,b))
clavier = {
    'a': a, 'b': b, 'c': c, 'd': d, 'e': e, 'f': f, 'g': g, 'h': h,
    'i': i, 'j': j, 'k': k, 'l': l, 'm': m, 'n': n, 'o': o, 'p': p,
    'q': q, 'r': r, 's': s, 't': t, 'u': u, 'v': v, 'w': w, 'x': x,
    'y': y, 'z': z
}
def calcul_distance_mot(mot1,mot2):
    #la gaussienne théorique est centrée en chaque touche et son ecart type est sigma pour le test statistique
    sigma = 4
    distance = []
    score = []
    seuil = chi2.ppf(0.05, df=2)
    print(seuil)

    if len(mot1)!= len(mot2):
        return 'pas la meme taille enft'
    else : 
        for i in range (len(mot1)):
            l1 = mot1[i] 
            l2 =  mot2[i]
            if l1  == l2 : pass
            elif l1 !=l2 :
                distance.append(lettres.calcul_distance_entre_deux_lettres(clavier[l1],clavier[l2]))
    for d in distance:
        score.append((d -sigma*math.sqrt(math.pi/2 ))**2/(sigma*math.sqrt(math.pi/2)))
    ki2 = sum(score)
    if ki2> seuil:
        print("il y a moins de 95% de chance que lhyothese soit juste")
    else:pass
        
    return sum(distance), ki2


               

            
print(calcul_distance_mot('chien','pawmz'))
#partie statistique
#on va se faire un tit test du Chi2
#hypothese le doigt tape selon une gaussienne centrée sur la touche , la distance est prècise à 1près 
#donc on va comparer la ditance entre les lettres de mot1 et mot2 a
#  une distance quelles pourraient avoir dans lhypothese ou lintention etait de taper le meme mot
# mais comment savoir quelle distance , je fais la somme des (1-distance mot1[i]mot2[i])**2/1 et je somme otut ça ?
#donc le but cest de faire un test du ki2
#on dit que la position ou atterrit le doigt cest la touche plus une haussienne centrée dessus dont la variance est connue et la positio, darrivee du doigt esyt dapres lhypothese de depart une gaussienn ecenrree sur la touche , et on soustrait la vraie position darrivée  