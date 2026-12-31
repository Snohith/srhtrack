# 📊 Our player lists

This folder holds our player lists in plain Excel — the heart of the news hub.

---

## 📁 Datasets Overview

### 1. `squadofsunrisers.xlsx`
Our 4 Sunrisers family teams:

| Team | League | Players | Captain & coach | Home ground |
| :--- | :--- | :---: | :--- | :--- |
| **Sunrisers Hyderabad** | Indian Premier League (IPL 2027) | 25 | Pat Cummins (C), Daniel Vettori (Coach) | Rajiv Gandhi Int'l Stadium, Hyderabad |
| **Sunrisers Eastern Cape** | SA20 2027 | 20 | Tristan Stubbs (C), Adrian Birrell (Coach) | St George's Park, Gqeberha |
| **Sunrisers Leeds Men** | The Hundred Men (2026 squad) | 19 | Zak Crawley (C), Dan Vettori (Coach) | Headingley Cricket Ground, Leeds |
| **Sunrisers Leeds Women** | The Hundred Women (2026 squad) | 20 | Dani Gibson (C) | Headingley Cricket Ground, Leeds |

SEC includes Ben Duckett as temporary cover for Mitchell Marsh (delayed arrival); Beuran Hendricks replaced the injured Nandre Burger. Leeds squads remain the 2026 lists because 2027 retentions had not been announced as of 31 Dec 2026.

#### Schema Definition

| Column | Type | Description |
| :--- | :--- | :--- |
| `Team` | `words` | Team name (like `Sunrisers Hyderabad IPL 2027`) |
| `Player` | `words` | Player's full name (we match whole names only) |
| `Role` | `words` | What they do (`Batter`, `Bowler`, `All-rounder`, `Head Coach`, `Wicket-keeper`) |
| `Country` | `words` | Which country they play for |
| `Notes` | `words` | Extra notes (`Captain`, `Overseas`, and so on) |

---

## 🔄 Updating Data

To refresh the player list, run:

```bash
python handy_tools/refresh_player_list.py
```

This updates both `data/squadofsunrisers.xlsx` and the root fallback mirror.
