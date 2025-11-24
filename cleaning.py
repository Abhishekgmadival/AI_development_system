import pandas as pd
import numpy as np
from sklearn.impute import SimpleImputer

class AICleaner:
    def __init__(self, data):
        self.df = data.copy()
        self.report = []

    def standardize_column_names(self):
        old_cols = self.df.columns
        self.df.columns = (
            self.df.columns
            .str.lower()
            .str.strip()
            .str.replace(" ", "_")
        )
        self.report.append(
            f"Standardized column names: {list(old_cols)} → {list(self.df.columns)}"
        )

    def remove_duplicates(self):
        before = len(self.df)
        self.df.drop_duplicates(inplace=True)
        after = len(self.df)
        self.report.append(f"Removed {before - after} duplicate rows")

    def handle_missing_values(self):
        num_cols = self.df.select_dtypes(include=np.number).columns
        cat_cols = self.df.select_dtypes(exclude=np.number).columns

        if len(num_cols) > 0:
            num_imputer = SimpleImputer(strategy="mean")
            self.df[num_cols] = num_imputer.fit_transform(self.df[num_cols])
            self.report.append("Numeric columns imputed with MEAN")

        if len(cat_cols) > 0:
            cat_imputer = SimpleImputer(strategy="most_frequent")
            self.df[cat_cols] = cat_imputer.fit_transform(self.df[cat_cols])
            self.report.append("Categorical columns imputed with MODE")

    def clean(self):
        self.standardize_column_names()
        self.remove_duplicates()
        self.handle_missing_values()
        return self.df, self.report
