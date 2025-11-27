import pandas as pd

# Load CSV, skip broken header row
df = pd.read_csv("leads.csv", header=0)

# Drop rows that are fully empty
df.dropna(how='all', inplace=True)

# Rename important columns
df = df.rename(columns={
    df.columns[13]: "Name",
    df.columns[19]: "Location",
    df.columns[22]: "Phone"
})

# Filter only necessary columns
cleaned_df = df[["Name", "Phone", "Location"]]

# Drop rows without a name or phone number
cleaned_df = cleaned_df.dropna(subset=["Name", "Phone"])

# Save to CSV
cleaned_df.to_csv("cleaned_leads.csv", index=False)
print(f"✅ Cleaned leads saved to 'cleaned_leads.csv' with {len(cleaned_df)} valid entries.")