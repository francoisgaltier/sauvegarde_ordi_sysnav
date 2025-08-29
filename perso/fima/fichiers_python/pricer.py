import numpy as np
from scipy.stats import norm
import matplotlib.pyplot as plt
import tkinter as tk

'''class derivatives:
    def __init__(self,sub,price,maturity,payoff):
        self.sub = sub 
        self.price = self.solve_bs_edp
        self.maturity = maturity
        self.payoff = payoff'''

# on a défini le produit dérivée en fonction en lui donnant comme attribut:
# un sous jacent , une maturité et un payoff(la valeur qu'il rapporte)
#il faut à  présent etre capable davoir comme données le cours du sous jacent,
#la manière dont son prix réagit aux variations de celles de son sous jacent 
#le  but étant de calculer le prix du produit dérivé jusqu'à son échéance 
#il sera intéressant d'imaginer plusieurs scénarios de variations de pirx 
#du sous jacent jusqua la maturité et de voir comment le prix du dérivé varie .
#on définit le prix du dérivé comme la solution de l'équation différentielle 
#et on va mettre la solution de l'équa diff dans la partie fauche du égal à la ligne self.price = price 
#peut on simplement en définissant l'attribut price dans un paragraphe différent , 
#associer une fonction qui est elle meme solution de l'EDP que je solve d'une manière qui reste à déterminer
#est-il possible de faire la formulation variationnelle pour black scholes?
#dans quel espace de sobolev travailler , et avec quelle norme?
#quel maillage aurait du sens et pourquoi ?
#sans la théorie des distributions ,
# existe-t-il une manière plus simple de résoudre numériquement une EDP de conduction de type black-Scholes 
#je commence avec un mini calculateur du prix du put et et du call d'après le modèle de BS 
#je vais juste entrer les variables et le programme ressortira la valeur du put et du call
"""volatilite =input("volatilité?")
sousjacent = input("prix du sous jacent")
strike = input("prix strike")
maturite = input("maturité( en années)")
taux = input("taux demprunt a risque nul")"""
#interface tkinter
#fenetre principale
root = tk.Tk()
root.geometry("1000x500") 
root.title("plotons le prix du stock")
#entree des variables 
volatilite =tk.Entry(root,width = 10)
volatilite.grid(row = 0, column = 1,padx = 10,pady = 5)
tk.Label(root, text="Volatilité (%)").grid(row=0, column=2, padx=10, pady=5)
sousjacent = tk.Entry(root,width = 10)
sousjacent.grid(row = 1,column = 1,padx = 10 ,pady = 5)
tk.Label(root, text="prix du sous jacent ($)").grid(row=1, column=2, padx=10, pady=5)
strike = tk.Entry(root,width = 10)
strike.grid(row = 2,column = 1,padx = 10 ,pady = 5)
tk.Label(root, text="prix strike ($)").grid(row=2, column=2, padx=10, pady=5)
maturite = tk.Entry(root,width = 10)
maturite.grid(row = 3,column = 1,padx = 10 ,pady = 5)
tk.Label(root, text="maturite (années)").grid(row=3, column=2, padx=10, pady=5)
taux = tk.Entry(root,width = 10)
taux.grid(row = 4,column = 1,padx = 10 ,pady = 5)
tk.Label(root, text="taux sans risque (%)").grid(row=4, column=2, padx=10, pady=5)
#on convertit les str en float
mu = float(volatilite)
S = float(sousjacent)
K = float(strike)
T = float(maturite)
r = float(taux)
#d1 = (np.log(S/K)+(r+(mu**2)/2)*T)/(mu*np.sqrt(T))
#d2 = (np.log(S/K)+(r-(mu**2)/2)*T)/(mu*np.sqrt(T))
def call(S,K,r,mu):
    return S*norm.cdf((np.log(S/K)+(r+(mu**2)/2)*T)/(mu*np.sqrt(T)))-K*np.exp(-r*T)*norm.cdf((np.log(S/K)+(r-(mu**2)/2)*T)/(mu*np.sqrt(T)))
#call = S*norm.cdf(d1)-K*np.exp(-r*T)*norm.cdf(d2)
def put(S,K,r,mu):
    return K*np.exp(-r*T)*norm.cdf((-(np.log(S/K)+(r-(mu**2)/2)*T)/(mu*np.sqrt(T))))-S*norm.cdf((-(np.log(S/K)+(r+(mu**2)/2)*T)/(mu*np.sqrt(T))))
#put = K*np.exp(-r*T)*norm.cdf(-d2)-S*norm.cdf(-d1)
#print("le prix du put est",put() )
#print ('le prix du call',call)
#maillage
sgrid = np.linspace(1,100,100)
mugrid = np.linspace(0,1,100)
#on fait un tableau avec l'évaluation de la fonction pour chaque valeur de prix 
prices_call_sgrid = call(sgrid,K,r,mu)
prices_put_sgrid = put(sgrid,K,r,mu)
prices_put_mugrid = put(S,K,r,mugrid)
prices_call_mugrid = call(S,K,r,mugrid)


# on va plot le bordel et ensuite on va faire une interface tkinter 
plt.figure()
plt.plot(sgrid,prices_call_sgrid)
plt.plot(sgrid,prices_put_sgrid)
plt.title("plot du prix du call en fct du prix du sous jacent")
plt.grid()
plt.xlabel("prix du sous jacent")
plt.ylabel("prix du call")
plt.show()
 #on fait varier la vol a prix ocnstant du sousjac
plt.figure()
plt.plot(mugrid,prices_call_mugrid)
plt.plot(mugrid,prices_put_mugrid)
plt.title("plot du prix du call en fct de la volatilité")
plt.grid()
plt.xlabel("volatilité")
plt.ylabel("prix du stock")
plt.show()

