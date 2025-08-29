import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm

# --- Fonctions de pricing Black-Scholes ---
def call(S, K, r, sigma, T):
    d1 = (np.log(S/K)+(r+(sigma**2)/2)*T)/(sigma*np.sqrt(T))
    d2 = d1 - sigma*np.sqrt(T)
    return S * norm.cdf(d1) - K * np.exp(-r*T) * norm.cdf(d2)

def put(S, K, r, sigma, T):
    d1 = (np.log(S/K)+(r+(sigma**2)/2)*T)/(sigma*np.sqrt(T))
    d2 = d1 - sigma*np.sqrt(T)
    return K * np.exp(-r*T) * norm.cdf(-d2) - S * norm.cdf(-d1)

# --- Fonction de plot ---
def plot_prices():
    try:
        sigma = float(volatilite.get())/100
        S = float(sousjacent.get())
        K = float(strike.get())
        T = float(maturite.get())
        r = float(taux.get())

        sgrid = np.linspace(1, 100, 100)
        sigmagrid = np.linspace(0.01, 1, 100)
        kgrid = np.linspace(1, 100, 100)
        tgrid = np.linspace(1, 3, 720)

        prices_call_s = [call(s, K, r, sigma, T) for s in sgrid]
        prices_put_s = [put(s, K, r, sigma, T) for s in sgrid]
        prices_call_sigma = [call(S, K, r, sigma, T) for sigma in sigmagrid]
        prices_put_sigma = [put(S, K, r, m, T) for m in sigmagrid]
        prices_call_strike = [call(S,K,r,sigma,T) for K in kgrid]
        prices_put_strike = [put(S,K,r,sigma,T) for K in kgrid]
        prices_call_maturite = [call(S,K,r,sigma,T) for T in tgrid]
        prices_put_maturite = [put(S,K,r,sigma,T) for T in tgrid]

        fig, axs = plt.subplots(2, 2, figsize=(8, 4))
        axs[0,0].plot(sgrid, prices_call_s, label="Call")
        axs[0,0].plot(sgrid, prices_put_s, label="Put")
        axs[0,0].set_title("Prix en fonction du sous-jacent")
        axs[0,0].set_xlabel("Sous-jacent")
        axs[0,0].set_ylabel("Prix")
        axs[0,0].grid()
        axs[0,0].legend()

        axs[0,1].plot(sigmagrid, prices_call_sigma, label="Call")
        axs[0,1].plot(sigmagrid, prices_put_sigma, label="Put")
        axs[0,1].set_title("Prix en fonction de la volatilité")
        axs[0,1].set_xlabel("Volatilité")
        axs[0,1].set_ylabel("Prix")
        axs[0,1].grid()
        axs[0,1].legend()

        axs[1,0].plot(kgrid, prices_call_strike, label="Call")
        axs[1,0].plot(kgrid, prices_put_strike, label="Put")
        axs[1,0].set_title("Prix en fonction du prix strike")
        axs[1,0].set_xlabel("prix strike")
        axs[1,0].set_ylabel("Prix")
        axs[1,0].grid()
        axs[1,0].legend()

        axs[1,1].plot(tgrid, prices_call_maturite, label="Call")
        axs[1,1].plot(tgrid, prices_put_maturite, label="Put")
        axs[1,1].set_title("Prix en fonction de la volatilité")
        axs[1,1].set_xlabel("Volatilité")
        axs[1,1].set_ylabel("Prix")
        axs[1,1].grid()
        axs[1,1].legend()
        
        fig.subplots_adjust(hspace=1, wspace=0.3)

        

        # Affichage dans tk
        # 
        # inter
        canvas = FigureCanvasTkAgg(fig, master=root)
        canvas.draw()
        canvas.get_tk_widget().grid(row=7, column=0, columnspan=5, pady=20)

    except ValueError:
        print("Erreur : merci de vérifier les entrées numériques.")

# --- Interface Tkinter ---
root = tk.Tk()
root.geometry("1000x600")
root.title("Pricer Black-Scholes")
#on va faire une boucle itérative
entries = []
labels = ["volatilité en %","Sous-jacent : $","Strike : $","Maturité (années)","Taux_sans_risque en %"]
for i, param in enumerate(labels):
    tk.Label(root, text = param).grid(row = i,column = 0,padx = 10,pady = 5)
    entry = tk.Entry(root,width = 10)
    entry.grid(row=i, column=1, padx=10, pady=5)
    entries.append(entry)
volatilite, sousjacent, strike, maturite, taux = entries

"""# Champs d'entrée
tk.Label(root, text="Volatilité (%)").grid(row=0, column=0, padx=10, pady=5)



vol_entry = tk.Entry(root, width=10)
vol_entry.grid(row=0, column=1)

tk.Label(root, text="Sous-jacent ($)").grid(row=1, column=0, padx=10, pady=5)
s_entry = tk.Entry(root, width=10)
s_entry.grid(row=1, column=1)

tk.Label(root, text="Strike ($)").grid(row=2, column=0, padx=10, pady=5)
k_entry = tk.Entry(root, width=10)
k_entry.grid(row=2, column=1)

tk.Label(root, text="Maturité (années)").grid(row=3, column=0, padx=10, pady=5)
t_entry = tk.Entry(root, width=10)
t_entry.grid(row=3, column=1)

tk.Label(root, text="Taux sans risque (%)").grid(row=4, column=0, padx=10, pady=5)
r_entry = tk.Entry(root, width=10)
r_entry.grid(row=4, column=1)"""

# Bouton pour afficher le graphique
tk.Button(root, text="Plot", command=plot_prices, bg="lightblue").grid(row=6, column=0, columnspan=2, pady=10)

root.mainloop()
