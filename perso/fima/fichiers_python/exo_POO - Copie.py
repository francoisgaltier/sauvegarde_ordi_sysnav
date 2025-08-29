'''#salaires de lentreprise 
class employes:
    def __init__(self,nom,performance):
        self.nom = nom
        self.performance = performance
class developpeurs(employes):
    def __init__(self,nom,performance):
        super().__init__(nom, performance)
        self.salaire_base = 3000
    def calculer_salaire(self):
        bonus = self.salaire_base*0.10*self.performance
        return self.salaire_base + bonus
class manager(employes):
    def __init__(self,nom,performance):
        super().__init__(nom,performance)
        self.salaire_base = 4000
    def calculer_salaire(self):
        prime = 500 if self.performance > 0.8 else 0
        return self.salaire_base + prime
    
'''
'''
class employes:
    def __init__(self,nom,performance,absenteisme):
        self.nom = nom
        self.performance = performance
        self.absenteisme = absenteisme
class developpeurs(employes):
    def __init__(self,nom,performance,absenteisme):
        super().__init__(nom,performance,absenteisme)
        self.salaire_base = 2000
    def calculer_salaire(self):
        malus = 50*self.absenteisme
        bonus = self.performance*1000*self.salaire_base
        return self.salaire_base - malus + bonus
class manager(employes):
    def __init__(self,nom,performance,absenteisme):
        super().__init__(nom,performance,absenteisme)
        self.salaire_base = 3000
    def calculer_salaire(self):
        malus = 50*self.absenteisme
        bonus = self.performance*100*self.salaire_base
        return self.salaire_base - malus + bonus
class commercial(employes):
    def __init__(self,nom,performance):
        super().__init__(nom,performance,absenteisme = 0)
        self.salaire_base = 1400
    def calculer_salaire(self):
        bonus = self.performance*10000*self.salaire_base
        return self.salaire_base  + bonus
    
employes = [
    developpeurs("Alice", 0.9,14),
    commercial("Bob", 0.6),
    manager("Clara", 0.85,15)
]

for e in employes:
    print(f"{e.nom} a un salaire de {e.calculer_salaire():.2f} €")'''
#maintenant on va se régaler on va faire une appli 
# qui te dit dans quelle ville habiter en fonction de ce que tu préfères 
import pandas as pd
df_ville = pd.read_excel("POPULATION_MUNICIPALE_COMMUNES_FRANCE.xlsx",header=0)
df_meteo = pd.read_csv('Q_01_latest-2024-2025_RR-T-Vent.csv', sep=";")
class Ville:
    def __init__(
        self,nom,population,station_meteo
        ):
        self.nom = nom
        self.population = population
        self.station_meteo = station_meteo
    def afficher_info(self):
        return  [self.nom,
                 self.population,
                 self.station_meteo]
    def score_qualite_vie(prefs):
        return
class StationMeteo:
    def __init__(self,
                 Ville_associee,
                 temperature_moyenne,
                 pluviometrie,
                 ensoleillement):
        self.Ville_associee = Ville_associee
        self.temperature_moyenne = temperature_moyenne
        self.pluviometrie = pluviometrie
        self.ensoleillement = ensoleillement
    def actualiser_donnees(self):
        return
    def afficher_donnees(self):
        return [self,
                self.Ville_associee,
                 self.temperature_moyenne,
                 self.pluviometrie,
                 self.ensoleillement]
def demander_preferences():
    print("dis tes prefrences")
    min_temp = float(input("Temperature minimale idéale"))
    max_temp = float(input("Température maximale souhaitée (°C) : "))
    population = int(input("Population cible de la ville : "))
    pluviometrie_pref = int(input("pluviometrie idéale(en mm/an) : "))
    ensoleillement_pref = int(input("variation de temperatures max sur une journee( c'est pointu ici)"))
    return {
         "min_temperature": min_temp,
        "max_temperature": max_temp,
        "population": population,
        "pluviometrie_pref":pluviometrie_pref,
        "ensoleillement_pref":ensoleillement_pref
    }
class Utilisateur:
    def __init__(self,nom,prefs):
        self.nom = nom
        self.prefs = prefs
    def calculer_score(self, ville):
        population_pref = self.prefs["population"]
        min_temp_pref = self.prefs["min_temperature"]
        max_temp_pref = self.prefs["max_temperature"]
        pluviometrie_pref = self.prefs["pluviometrie_pref"]
        ensoleillement_pref = self.prefs["ensoleillement_pref"]
        score_population = max(0,1-abs((ville.population-population_pref)/population_pref))

        if ville.station_meteo and min_temp_pref <= ville.station_meteo.temperature_moyenne <= max_temp_pref:
            score_temp = 1
        else:
            score_temp = 0
        if ville.station_meteo:
            score_pluviometrie = (pluviometrie_pref - ville.station_meteo.pluviometrie)/pluviometrie_pref
        else:
            score_pluviometrie = 0
    
        if ville.station_meteo:
            score_ensoleillement = (ensoleillement_pref - ville.station_meteo.ensoleillement)/ensoleillement_pref
        else:
            score_ensoleillement = 0
        score_total = (  score_population + 4*score_temp +4*score_pluviometrie+4*score_ensoleillement) / 4
        return score_total
#user est un utilisateur donc on le défnit avec un nom et des prefs
prefs_utilisateur = demander_preferences()
user = Utilisateur(str(input("Écris ton prénom : ")), prefs_utilisateur)
villes = []


for nom_ville in df_ville['libgeo']:
    donnees_ville = df_meteo[df_meteo['NOM_USUEL'].str.lower() == nom_ville.lower()]
    if donnees_ville.empty():
        #je vais essayer d faire un meilleur matching 
#on va mettre le nom de la ville en string et on va comparer lettr par lettre en conservant lordre et etablir un score de ressemblance relative
        score2 = 0
        for i in range len(nom_ville.str()):
            a = (nom_ville).str()[i]
            b = df_meteo['NOM_USUEL'].str.lower()[i]
            if a == b:score2= score2+1
        score_final_ville = score2/len(nom_ville.str())
        if score_final_ville >= 0.5:# je veux qu on considere que les villes sont les memes il faut le rajouter 
            
    if not donnees_ville.empty:
        station = StationMeteo(Ville_associee=nom_ville,
                                temperature_moyenne=donnees_ville['TM'].mean(),
                                pluviometrie=donnees_ville['RR'].sum(),
                                ensoleillement=donnees_ville['TAMPLI'].mean())
    else: station = None
    ville = Ville(
        nom=nom_ville,
        population=df_ville.loc[df_ville['libgeo'] == nom_ville, 'p21_pop'].values[0],
        station_meteo=station
    )
    villes.append(ville)


# Calculer le score pour chaque ville
scores = [(ville, user.calculer_score(ville)) for ville in villes]

# Trier par score décroissant
scores_tries = sorted(scores, key=lambda x: x[1], reverse=True)

# Récupérer la meilleure ville
meilleure_ville, meilleur_score = scores_tries[0]

print(f"\nVille favorite pour {user.nom} : {meilleure_ville.nom}")
print(f"Score qualité de vie : {meilleur_score:.2f}")
print("Infos ville :", meilleure_ville.afficher_info())

if meilleure_ville.station_meteo:
    print("Données météo :", meilleure_ville.station_meteo.afficher_donnees())
else:
    print("Pas de données météo disponibles pour cette ville.")
