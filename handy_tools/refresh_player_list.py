"""
Script to update squadofsunrisers.xlsx with official Sunrisers franchises data:
- Sunrisers Hyderabad (IPL 2027 confirmed squad)
- Sunrisers Eastern Cape (SA20 Season 5 confirmed squad + temporary cover)
- Sunrisers Leeds Men (The Hundred 2026 squad; 2027 retentions not yet announced)
- Sunrisers Leeds Women (The Hundred 2026 squad; 2027 retentions not yet announced)
"""
import os
import pandas as pd

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCEL_PATH = os.path.join(REPO_ROOT, "squadofsunrisers.xlsx")

# 1. Read existing Leeds Women data to preserve the 2026 squad
df_existing = pd.read_excel(EXCEL_PATH)
womens_data = df_existing[df_existing["Team"].astype(str).str.contains("Women")].copy()
# The Hundred 2027 retentions were not announced as of 31 Dec 2026; keep the
# 2026 squad and label its season explicitly.
womens_data["Team"] = "Sunrisers Leeds Women 2026"

# 2. Define Updated Men's Squads
leeds_men = [
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Dan Vettori", "Role": "Head Coach", "Country": "New Zealand", "Notes": "Head Coach; Overseas"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Zak Crawley", "Role": "Captain / Batter", "Country": "England", "Notes": "Captain"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Mitch Marsh", "Role": "All-rounder", "Country": "Australia", "Notes": "Overseas"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Ryan Rickelton", "Role": "Wicket-keeper batter", "Country": "South Africa", "Notes": "Overseas"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Harry Brook", "Role": "Batter", "Country": "England", "Notes": ""},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Dan Lawrence", "Role": "Batter", "Country": "England", "Notes": ""},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Matty Revis", "Role": "All-rounder", "Country": "England", "Notes": "Wildcard"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Liam Patterson-White", "Role": "Spin bowler / All-rounder", "Country": "England", "Notes": ""},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Brydon Carse", "Role": "Pace bowler / All-rounder", "Country": "England", "Notes": ""},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Matthew Potts", "Role": "Pace bowler", "Country": "England", "Notes": ""},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Nathan Ellis", "Role": "Pace bowler", "Country": "Australia", "Notes": "Overseas"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Abrar Ahmed", "Role": "Spin bowler", "Country": "Pakistan", "Notes": "Overseas"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Benny Howell", "Role": "All-rounder", "Country": "England", "Notes": ""},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Tom Lawes", "Role": "Pace bowler", "Country": "England", "Notes": ""},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Ed Barnard", "Role": "All-rounder", "Country": "England", "Notes": ""},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Tom Alsop", "Role": "Wicket-keeper batter", "Country": "England", "Notes": "Ruled out (injury)"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Reece Topley", "Role": "Pace bowler", "Country": "England", "Notes": "Ruled out (injury)"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Charlie Allison", "Role": "Batter", "Country": "England", "Notes": "Wildcard"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "Graham Clark", "Role": "Batter", "Country": "England", "Notes": "Replacement"},
    {"Team": "Sunrisers Leeds Men 2026", "Player": "James Fuller", "Role": "All-rounder", "Country": "England", "Notes": "Replacement"},
]

srh_men = [
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Daniel Vettori", "Role": "Head Coach", "Country": "New Zealand", "Notes": "Head Coach; Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Pat Cummins", "Role": "Captain / Pace bowler", "Country": "Australia", "Notes": "Captain; Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Abhishek Sharma", "Role": "All-rounder", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Ishan Kishan", "Role": "Wicket-keeper batter", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Heinrich Klaasen", "Role": "Wicket-keeper batter", "Country": "South Africa", "Notes": "Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Nitish Kumar Reddy", "Role": "All-rounder", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Aniket Verma", "Role": "Batter", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Salil Arora", "Role": "Wicket-keeper batter", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Shivang Kumar", "Role": "All-rounder", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Sakib Hussain", "Role": "Bowler", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Eshan Malinga", "Role": "Bowler", "Country": "Sri Lanka", "Notes": "Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Praful Hinge", "Role": "Bowler", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "T Natarajan", "Role": "Bowler", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Harsh Dubey", "Role": "All-rounder", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "R Smaran", "Role": "Batter", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Krains Fuletra", "Role": "All-rounder", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Khaleel Ahmed", "Role": "Bowler", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Nathan Ellis", "Role": "Bowler", "Country": "Australia", "Notes": "Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Brydon Carse", "Role": "All-rounder", "Country": "England", "Notes": "Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Bailapudi Yeswanth", "Role": "Bowler", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Shai Hope", "Role": "Wicket-keeper batter", "Country": "West Indies", "Notes": "Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Ravi Singh", "Role": "Wicket-keeper batter", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Abishek Porel", "Role": "Wicket-keeper batter", "Country": "India", "Notes": ""},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Shimron Hetmyer", "Role": "Batter", "Country": "West Indies", "Notes": "Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Rachin Ravindra", "Role": "All-rounder", "Country": "New Zealand", "Notes": "Overseas"},
    {"Team": "Sunrisers Hyderabad IPL 2027", "Player": "Abhilash Shetty", "Role": "Bowler", "Country": "India", "Notes": ""},
]

sec_men = [
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Adrian Birrell", "Role": "Head Coach", "Country": "South Africa", "Notes": "Head Coach"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Tristan Stubbs", "Role": "Captain / Wicket-keeper batter", "Country": "South Africa", "Notes": "Captain"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Quinton De Kock", "Role": "Wicket-keeper batter", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Mitch Marsh", "Role": "All-rounder", "Country": "Australia", "Notes": "Overseas"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Matthew Breetzke", "Role": "Batter / Wicket-keeper", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Jordan Hermann", "Role": "Batter", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "James Coles", "Role": "All-rounder", "Country": "England", "Notes": "Overseas"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Marco Jansen", "Role": "All-rounder", "Country": "South Africa", "Notes": "Wildcard"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Senuran Muthusamy", "Role": "All-rounder", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Rishad Hossain", "Role": "Bowler / All-rounder", "Country": "Bangladesh", "Notes": "Overseas"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Anrich Nortje", "Role": "Bowler", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Adam Milne", "Role": "Bowler", "Country": "New Zealand", "Notes": "Overseas"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Lutho Sipamla", "Role": "Bowler", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Patrick Kruger", "Role": "All-rounder", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Mitch Van Buuren", "Role": "Batter", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "CJ King", "Role": "All-rounder (U23)", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "JP King", "Role": "All-rounder (U23)", "Country": "South Africa", "Notes": ""},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Lewis Gregory", "Role": "All-rounder", "Country": "England", "Notes": "Overseas"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Beuran Hendricks", "Role": "Bowler", "Country": "South Africa", "Notes": "Injury replacement for Nandre Burger"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Craig Overton", "Role": "All-rounder", "Country": "England", "Notes": "Overseas"},
    {"Team": "Sunrisers Eastern Cape SA20 2027", "Player": "Ben Duckett", "Role": "Batter", "Country": "England", "Notes": "Overseas; Temporary cover for Mitchell Marsh (delayed arrival)"},
]

df_leeds_men = pd.DataFrame(leeds_men)
df_srh = pd.DataFrame(srh_men)
df_sec = pd.DataFrame(sec_men)

# Combine: Leeds Men, Leeds Women, SRH, SEC
combined_df = pd.concat([df_leeds_men, womens_data, df_srh, df_sec], ignore_index=True)

# Write to both data/squadofsunrisers.xlsx and root squadofsunrisers.xlsx
data_dir = os.path.join(REPO_ROOT, "data")
os.makedirs(data_dir, exist_ok=True)
data_excel_path = os.path.join(data_dir, "squadofsunrisers.xlsx")

combined_df.to_excel(data_excel_path, index=False)
combined_df.to_excel(EXCEL_PATH, index=False)
print(f"Successfully updated {data_excel_path} and {EXCEL_PATH} with {len(combined_df)} total squad entries.")
