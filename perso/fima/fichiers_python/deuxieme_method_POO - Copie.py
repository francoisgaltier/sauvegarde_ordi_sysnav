# qui te dit dans quelle ville habiter en fonction de ce que tu préfères 
import pandas as pd
import numpy as np

df_ville = pd.read_excel("POPULATION_MUNICIPALE_COMMUNES_FRANCE.xlsx", header=0)
df_meteo = pd.read_csv('Q_01_latest-2024-2025_RR-T-Vent.csv', sep=";")

# AJOUT: Debug pour voir les problèmes de données
print("Échantillon des noms de villes dans df_ville:")
print(df_ville['libgeo'].head(10).tolist())
print(f"\nNombre total de villes: {len(df_ville)}")

print("\nÉchantillon des stations météo:")
print(df_meteo['NOM_USUEL'].head(10).tolist())
print(f"Nombre total de stations météo: {len(df_meteo)}")

# Vérifier les colonnes météo
print(f"\nColonnes dans df_meteo: {df_meteo.columns.tolist()}")

class Ville:
    def __init__(self, nom, population, station_meteo):
        self.nom = nom
        self.population = population
        self.station_meteo = station_meteo
    
    def afficher_info(self):
        return [self.nom, self.population, self.station_meteo]

class StationMeteo:
    def __init__(self, Ville_associee, temperature_moyenne, pluviometrie, ensoleillement):
        self.Ville_associee = Ville_associee
        # CORRECTION: Gérer les valeurs NaN
        self.temperature_moyenne = temperature_moyenne if not pd.isna(temperature_moyenne) else None
        self.pluviometrie = pluviometrie if not pd.isna(pluviometrie) else None
        self.ensoleillement = ensoleillement if not pd.isna(ensoleillement) else None
    
    def afficher_donnees(self):
        return [self.Ville_associee, self.temperature_moyenne, self.pluviometrie, self.ensoleillement]

def demander_preferences():
    print("dis tes préférences")
    min_temp = float(input("Température minimale idéale: "))
    max_temp = float(input("Température maximale souhaitée (°C): "))
    population = int(input("Population cible de la ville: "))
    pluviometrie_pref = int(input("Pluviométrie idéale (en mm/an): "))
    ensoleillement_pref = int(input("Variation de températures max sur une journée: "))
    return {
        "min_temperature": min_temp,
        "max_temperature": max_temp,
        "population": population,
        "pluviometrie_pref": pluviometrie_pref,
        "ensoleillement_pref": ensoleillement_pref
    }

class Utilisateur:
    def __init__(self, nom, prefs):
        self.nom = nom
        self.prefs = prefs
    
    def calculer_score(self, ville):
        population_pref = self.prefs["population"]
        min_temp_pref = self.prefs["min_temperature"]
        max_temp_pref = self.prefs["max_temperature"]
        pluviometrie_pref = self.prefs["pluviometrie_pref"]
        ensoleillement_pref = self.prefs["ensoleillement_pref"]
        
        # Score population (entre 0 et 1)
        if population_pref > 0:
            score_population = max(0, 1 - abs((ville.population - population_pref) / population_pref))
        else:
            score_population = 0
        
        # Score température
        if (ville.station_meteo and 
            ville.station_meteo.temperature_moyenne is not None and
            min_temp_pref <= ville.station_meteo.temperature_moyenne <= max_temp_pref):
            score_temp = 1
        else:
            score_temp = 0
        
        # Score pluviométrie (CORRECTION: éviter division par zéro et normaliser)
        if (ville.station_meteo and 
            ville.station_meteo.pluviometrie is not None and 
            pluviometrie_pref > 0):
            # Plus la différence est petite, meilleur est le score
            diff_pluie = abs(ville.station_meteo.pluviometrie - pluviometrie_pref)
            score_pluviometrie = max(0, 1 - (diff_pluie / pluviometrie_pref))
        else:
            score_pluviometrie = 0
        
        # Score ensoleillement (CORRECTION: éviter division par zéro et normaliser)
        if (ville.station_meteo and 
            ville.station_meteo.ensoleillement is not None and 
            ensoleillement_pref > 0):
            diff_ensol = abs(ville.station_meteo.ensoleillement - ensoleillement_pref)
            score_ensoleillement = max(0, 1 - (diff_ensol / ensoleillement_pref))
        else:
            score_ensoleillement = 0
        
        # CORRECTION: Calcul du score total avec bonne pondération
        score_total = (score_population + 4*score_temp + 4*score_pluviometrie + 4*score_ensoleillement) / 13
        
        return score_total

# Demander les préférences utilisateur
prefs_utilisateur = demander_preferences()
user = Utilisateur(str(input("Écris ton prénom: ")), prefs_utilisateur)

villes = []
villes_avec_meteo = 0
villes_sans_meteo = 0

# AMÉLIORATION: Meilleur matching des noms de villes
for nom_ville in df_ville['libgeo']:
    # Essayer plusieurs variantes de matching
    donnees_ville = df_meteo[df_meteo['NOM_USUEL'].str.lower() == nom_ville.lower()]
    
    if donnees_ville.empty:
        # Essayer un matching plus flexible (contient le nom)
        donnees_ville = df_meteo[df_meteo['NOM_USUEL'].str.lower().str.contains(nom_ville.lower(), na=False)]
    
    if not donnees_ville.empty:
        # CORRECTION: Vérifier que les calculs ne donnent pas NaN
        temp_moy = donnees_ville['TM'].mean()
        pluie_sum = donnees_ville['RR'].sum()
        ensol_moy = donnees_ville['TAMPLI'].mean()
        
        station = StationMeteo(
            Ville_associee=nom_ville,
            temperature_moyenne=temp_moy,
            pluviometrie=pluie_sum,
            ensoleillement=ensol_moy
        )
        villes_avec_meteo += 1
        
        # AJOUT: Debug pour les premières villes avec météo
        if villes_avec_meteo <= 3:
            print(f"\nVille avec météo: {nom_ville}")
            print(f"  Temp moyenne: {temp_moy}")
            print(f"  Pluviométrie: {pluie_sum}")
            print(f"  Ensoleillement: {ensol_moy}")
    else:
        station = None
        villes_sans_meteo += 1
    
    ville = Ville(
        nom=nom_ville,
        population=df_ville.loc[df_ville['libgeo'] == nom_ville, 'p21_pop'].values[0],
        station_meteo=station
    )
    villes.append(ville)

print(f"\nRésumé du matching:")
print(f"Villes avec données météo: {villes_avec_meteo}")
print(f"Villes sans données météo: {villes_sans_meteo}")
print(f"Total: {len(villes)}")

# Calculer le score pour chaque ville
scores = [(ville, user.calculer_score(ville)) for ville in villes]

# Trier par score décroissant
scores_tries = sorted(scores, key=lambda x: x[1], reverse=True)

# Afficher les 5 meilleures villes pour debug
print(f"\nTop 5 des villes pour {user.nom}:")
for i, (ville, score) in enumerate(scores_tries[:5]):
    print(f"{i+1}. {ville.nom} - Score: {score:.4f}")
    if ville.station_meteo:
        print(f"   Météo: T={ville.station_meteo.temperature_moyenne:.1f}°C, "
              f"Pluie={ville.station_meteo.pluviometrie:.0f}mm, "
              f"Ensol={ville.station_meteo.ensoleillement:.1f}")
    else:
        print("   Pas de données météo")

# Récupérer la meilleure ville
meilleure_ville, meilleur_score = scores_tries[0]

print(f"\nVille favorite pour {user.nom}: {meilleure_ville.nom}")
print(f"Score qualité de vie: {meilleur_score:.2f}")
print("Infos ville:", meilleure_ville.afficher_info())

if meilleure_ville.station_meteo:
    print("Données météo:", meilleure_ville.station_meteo.afficher_donnees())
else:
    print("Pas de données météo disponibles pour cette ville.")