import pandas as pd
from cleaning import AICleaner

# Load your dataset
df = pd.read_csv("sample_data.csv")

# Initialize AI cleaner
cleaner = AICleaner(df)

# Perform cleaning
cleaned_df, cleaning_report = cleaner.clean()

# Save output
cleaned_df.to_csv("cleaned_data.csv", index=False)

# Generate cleaning report
print("\n===== DATA CLEANING REPORT =====")
for item in cleaning_report:
    print("- " + item)

print("\nCleaning Completed! ✔")
