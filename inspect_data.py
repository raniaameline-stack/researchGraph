
import pandas as pd
import glob
import os

for file in glob.glob("data/raw/*.csv"):

    df = pd.read_csv(file)

    print("\n" + "=" * 50)
    print("FILE:", os.path.basename(file))
    print("=" * 50)

    print("Columns:", list(df.columns))
    print("\nFirst 3 rows:")
    print(df.head(3).to_string(index=False))
