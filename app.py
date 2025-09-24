import pandas as pd

df = pd.read_excel("WMS-04-02.xlsx", sheet_name="Combos skus")
print(df.head())
