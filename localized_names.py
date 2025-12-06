import pandas as pd

df = pd.read_csv("common.csv")

def fetch(name):
    name_lower = name.lower()
    matches = df[df.iloc[:, 1].str.lower() == name_lower]
    return '_'.join(matches.iloc[0, 0].split('_')[1:]).upper()
