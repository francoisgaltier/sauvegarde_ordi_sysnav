import gzip
import shutil

"""with gzip.open('Q_01_latest-2024-2025_RR-T-Vent.csv.gz', 'rb') as f_in:
    with open('Q_01_latest-2024-2025_RR-T-Vent.csv', 'wb') as f_out:
        shutil.copyfileobj(f_in, f_out)"""
import pandas as pd

df = pd.read_csv('Q_01_latest-2024-2025_RR-T-Vent.csv', sep=";")
print(df.columns.tolist())
