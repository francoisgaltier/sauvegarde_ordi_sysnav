# Code optimisé pour maximiser le matching des données météo
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt
import unicodedata
import re

df_ville = pd.read_excel("POPULATION_MUNICIPALE_COMMUNES_FRANCE.xlsx", header=0)
df_meteo = pd.read_csv('Q_01_latest-2024-2025_RR-T-Vent.csv', sep=";")

def normaliser_nom(nom):
    """Normalise un nom de ville pour améliorer le matching"""
    if pd.isna(nom):
        return ""
    # Supprimer les accents
    nom = unicodedata.normalize('NFD', str(nom)).encode('ascii', 'ignore').decode('ascii')
    # Mettre en minuscules et supprimer la ponctuation
    nom = re.sub(r'[^a-zA-Z0-9\s]', '', nom.lower())
    # Supprimer les espaces multiples
    nom = re.sub(r'\s+', ' ', nom).strip()
    return nom

def haversine(lon1, lat1, lon2, lat2):
    """Calcule la distance entre deux points en km"""
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371  # Rayon de la Terre en km
    return c * r

# Preprocessing des données météo
print("Preprocessing des données météo...")
df_meteo_clean = df_meteo.copy()

# Supprimer les lignes avec des coordonnées manquantes
df_meteo_clean = df_meteo_clean.dropna(subset=['LAT', 'LON'])

# Normaliser les noms des stations
df_meteo_clean['NOM_NORMALISE'] = df_meteo_clean['NOM_USUEL'].apply(normaliser_nom)

# Calculer les moyennes par station météo (pour éviter les doublons)
print("Calcul des moyennes par station météo...")
meteo_stats = df_meteo_clean.groupby(['NOM_USUEL', 'LAT', 'LON']).agg({
    'TM': 'mean',
    'RR': 'sum',
    'TAMPLI': 'mean',
    'NOM_NORMALISE': 'first'
}).reset_index()

print(f"Nombre de stations météo uniques: {len(meteo_stats)}")
print(f"Stations avec température valide: {meteo_stats['TM'].notna().sum()}")

class Ville:
    def __init__(self, nom, population, station_meteo, lat=None, lon=None):
        self.nom = nom
        self.population = population
        self.station_meteo = station_meteo
        self.lat = lat
        self.lon = lon
    
    def afficher_info(self):
        return [self.nom, self.population, self.station_meteo]

class StationMeteo:
    def __init__(self, nom_station, ville_associee, temperature_moyenne, pluviometrie, ensoleillement, distance_km=None):
        self.nom_station = nom_station
        self.ville_associee = ville_associee
        self.temperature_moyenne = temperature_moyenne if not pd.isna(temperature_moyenne) else None
        self.pluviometrie = pluviometrie if not pd.isna(pluviometrie) else None
        self.ensoleillement = ensoleillement if not pd.isna(ensoleillement) else None
        self.distance_km = distance_km
    
    def afficher_donnees(self):
        return [self.nom_station, self.ville_associee, self.temperature_moyenne, 
                self.pluviometrie, self.ensoleillement, f"{self.distance_km:.1f}km" if self.distance_km else "N/A"]

def demander_preferences():
    print("Définissez vos préférences:")
    min_temp = float(input("Température minimale idéale (°C): "))
    max_temp = float(input("Température maximale souhaitée (°C): "))
    population = int(input("Population cible de la ville: "))
    pluviometrie_pref = float(input("Pluviométrie idéale (mm/an): "))
    ensoleillement_pref = float(input("Amplitude thermique idéale (°C/jour): "))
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
        if not ville.station_meteo:
            return 0
        
        population_pref = self.prefs["population"]
        min_temp_pref = self.prefs["min_temperature"]
        max_temp_pref = self.prefs["max_temperature"]
        pluviometrie_pref = self.prefs["pluviometrie_pref"]
        ensoleillement_pref = self.prefs["ensoleillement_pref"]
        
        # Score population (0-1)
        if population_pref > 0:
            score_population = max(0, 1 - min(1, abs(ville.population - population_pref) / population_pref))
        else:
            score_population = 0.5
        
        # Score température (0-1)
        if (ville.station_meteo.temperature_moyenne is not None and
            min_temp_pref <= ville.station_meteo.temperature_moyenne <= max_temp_pref):
            # Température idéale = moyenne entre min et max
            temp_ideale = (min_temp_pref + max_temp_pref) / 2
            ecart_temp = abs(ville.station_meteo.temperature_moyenne - temp_ideale)
            score_temp = max(0, 1 - (ecart_temp / ((max_temp_pref - min_temp_pref) / 2)))
        else:
            score_temp = 0
        
        # Score pluviométrie (0-1)
        if ville.station_meteo.pluviometrie is not None:
            ecart_pluie = abs(ville.station_meteo.pluviometrie - pluviometrie_pref)
            score_pluviometrie = max(0, 1 - min(1, ecart_pluie / max(pluviometrie_pref, 500)))
        else:
            score_pluviometrie = 0
        
        # Score ensoleillement (0-1)
        if ville.station_meteo.ensoleillement is not None:
            ecart_ensol = abs(ville.station_meteo.ensoleillement - ensoleillement_pref)
            score_ensoleillement = max(0, 1 - min(1, ecart_ensol / max(ensoleillement_pref, 5)))
        else:
            score_ensoleillement = 0
        
        # Bonus/malus pour la distance de la station météo
        bonus_distance = 1
        if ville.station_meteo.distance_km is not None:
            if ville.station_meteo.distance_km <= 10:
                bonus_distance = 1
            elif ville.station_meteo.distance_km <= 50:
                bonus_distance = 0.9
            else:
                bonus_distance = 0.8
        
        # Score total pondéré
        score_total = (
            0.2 * score_population + 
            0.3 * score_temp + 
            0.25 * score_pluviometrie + 
            0.25 * score_ensoleillement
        ) * bonus_distance
        
        return score_total

def matcher_ville_meteo(nom_ville, lat_ville=None, lon_ville=None, meteo_stats=None, max_distance=100):
    """Trouve la meilleure station météo pour une ville"""
    nom_ville_norm = normaliser_nom(nom_ville)
    
    # 1. Essayer un matching exact par nom
    match_exact = meteo_stats[meteo_stats['NOM_NORMALISE'] == nom_ville_norm]
    if not match_exact.empty:
        station = match_exact.iloc[0]
        return station, 0  # Distance 0 pour match exact
    
    # 2. Essayer un matching partiel
    matches_partiels = meteo_stats[meteo_stats['NOM_NORMALISE'].str.contains(nom_ville_norm, na=False)]
    if not matches_partiels.empty and lat_ville is not None and lon_ville is not None:
        # Prendre le plus proche géographiquement parmi les matches partiels
        distances = []
        for _, station in matches_partiels.iterrows():
            dist = haversine(lon_ville, lat_ville, station['LON'], station['LAT'])
            distances.append(dist)
        
        if distances:
            idx_min = np.argmin(distances)
            return matches_partiels.iloc[idx_min], distances[idx_min]
    
    # 3. Si on a les coordonnées, prendre la station la plus proche géographiquement
    if lat_ville is not None and lon_ville is not None:
        distances = []
        for _, station in meteo_stats.iterrows():
            dist = haversine(lon_ville, lat_ville, station['LON'], station['LAT'])
            distances.append(dist)
        
        if distances:
            idx_min = np.argmin(distances)
            min_distance = distances[idx_min]
            if min_distance <= max_distance:
                return meteo_stats.iloc[idx_min], min_distance
    
    return None, None

# Normaliser les noms de villes
df_ville['nom_normalise'] = df_ville['libgeo'].apply(normaliser_nom)

print("Chargement des préférences utilisateur...")
prefs_utilisateur = demander_preferences()
user = Utilisateur(str(input("Écris ton prénom: ")), prefs_utilisateur)

print("\nMatching des villes avec les stations météo...")
villes = []
villes_avec_meteo = 0
villes_sans_meteo = 0

# Traiter un échantillon pour les tests (modifiez selon vos besoins)
echantillon_villes = df_ville.head(1000) if len(df_ville) > 5000 else df_ville

for idx, row in echantillon_villes.iterrows():
    nom_ville = row['libgeo']
    population = row['p21_pop']
    
    # Essayer le matching avec coordonnées si disponibles
    lat_ville = row.get('LAT') if 'LAT' in df_ville.columns else None
    lon_ville = row.get('LON') if 'LON' in df_ville.columns else None
    
    station_data, distance = matcher_ville_meteo(
        nom_ville, lat_ville, lon_ville, meteo_stats, max_distance=50
    )
    
    if station_data is not None:
        station = StationMeteo(
            nom_station=station_data['NOM_USUEL'],
            ville_associee=nom_ville,
            temperature_moyenne=station_data['TM'],
            pluviometrie=station_data['RR'],
            ensoleillement=station_data['TAMPLI'],
            distance_km=distance
        )
        villes_avec_meteo += 1
    else:
        station = None
        villes_sans_meteo += 1
    
    ville = Ville(
        nom=nom_ville,
        population=population,
        station_meteo=station,
        lat=lat_ville,
        lon=lon_ville
    )
    villes.append(ville)

print(f"\nRésultats du matching amélioré:")
print(f"Villes traitées: {len(villes)}")
print(f"Villes avec données météo: {villes_avec_meteo} ({villes_avec_meteo/len(villes)*100:.1f}%)")
print(f"Villes sans données météo: {villes_sans_meteo}")

# Calculer les scores uniquement pour les villes avec météo
villes_avec_donnees = [v for v in villes if v.station_meteo is not None]
if villes_avec_donnees:
    scores = [(ville, user.calculer_score(ville)) for ville in villes_avec_donnees]
    scores_tries = sorted(scores, key=lambda x: x[1], reverse=True)
    
    print(f"\nTop 10 des villes pour {user.nom}:")
    for i, (ville, score) in enumerate(scores_tries[:10]):
        meteo = ville.station_meteo
        print(f"{i+1:2d}. {ville.nom:<20} - Score: {score:.3f}")
        print(f"     Pop: {ville.population:>8,} | Station: {meteo.nom_station} ({meteo.distance_km:.1f}km)")
        print(f"     T: {meteo.temperature_moyenne:.1f}°C | Pluie: {meteo.pluviometrie:.0f}mm | Ampli: {meteo.ensoleillement:.1f}°C")
        print()
    
    # Meilleure ville
    if scores_tries:
        meilleure_ville, meilleur_score = scores_tries[0]
        print(f"🏆 Ville recommandée pour {user.nom}: {meilleure_ville.nom}")
        print(f"📊 Score de qualité de vie: {meilleur_score:.3f}")
        print(f"👥 Population: {meilleure_ville.population:,}")
        if meilleure_ville.station_meteo:
            meteo = meilleure_ville.station_meteo
            print(f"🌡️  Température moyenne: {meteo.temperature_moyenne:.1f}°C")
            print(f"🌧️  Pluviométrie: {meteo.pluviometrie:.0f}mm/an")
            print(f"🌡️  Amplitude thermique: {meteo.ensoleillement:.1f}°C/jour")
            print(f"📍 Station météo: {meteo.nom_station} (à {meteo.distance_km:.1f}km)")
else:
    print("❌ Aucune ville avec données météo trouvée!")