# 🏙️ Berlin Rental Intelligence System

### *Data-driven neighbourhood recommendations for students and young professionals moving to Berlin*

![alt text](01_price_overview.png)

---

## 🤔 Why I Built This

When I moved to Germany as an international student, finding the right neighbourhood in Berlin felt impossible. Every platform showed me listings — but none of them answered the real question:

> *"Where should I actually live, given my budget, the quality I expect, and the lifestyle I want?"*

So I built the answer myself.

This project analyzes over 15,000 real Berlin listings to score every neighbourhood on a custom **Value Index** — combining affordability, guest ratings, location quality, and availability. The result is a live web app where anyone moving to Berlin can enter their budget and instantly get their top neighbourhood recommendations.

---

## 🗺️ The Headline Visual — Interactive Berlin Map

*Click any marker to see full neighbourhood profile including avg price, rating, value score and monthly estimate*

> 📌 Open `outputs/charts/berlin_interactive_map.html` in your browser after running the notebooks

![Berlin Map Screenshot](outputs/charts/berlin_map_screenshot.png)

---

## 📊 What This Project Does

- Cleans and engineers **15,000+ real Berlin listings** from Inside Airbnb (2024/2025)
- Builds a **multi-factor Neighbourhood Value Score** — not just price, but quality + location + choice
- Identifies **hidden gem neighbourhoods** — high quality, below average price, overlooked by most
- Trains **4 ML models** to predict rental prices and understand what actually drives them
- Delivers a **live Streamlit web app** — enter budget → get top 5 neighbourhood recommendations
- Runs **15+ SQL queries** including CTEs and Window Functions for business-level analysis

---

## 🚀 Run It Yourself

```bash
# 1. Clone the repository
git clone https://github.com/dharaparmar/berlin-rental-intelligence.git
cd berlin-rental-intelligence

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download the dataset
 Go to: http://insideairbnb.com/get-the-data/
 Find Berlin, Germany → download listings.csv
 Save it to: data/raw/listings.csv

# 4. Run notebooks in order
jupyter notebook
# Run: 01 → 02 → 03 → 04 → 05

# 5. Launch the web app
streamlit run streamlit/app.py
```

---

**Dashboard** : https://public.tableau.com/views/BerlinRentalIntelligence/BerlinDashboard?:language=en-US&publish=yes&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link

## 📁 Project Structure

```
berlin-rental-intelligence/
│
├── 📁 data/
│   ├── raw/                              # Original listings.csv (gitignored)
│   └── processed/                        # Cleaned & engineered data
│       ├── berlin_listings_clean.csv     # 15K+ cleaned listings
│       ├── neighbourhood_stats.csv       # Aggregated by neighbourhood
│       ├── recs_student_budget.csv       # Student scenario results
│       ├── recs_young_professional.csv   # Professional scenario results
│       └── recs_premium.csv             # Premium scenario results
│
├── 📁 notebooks/
│   ├── 01_data_cleaning.ipynb            # Loading, cleaning, feature engineering
│   ├── 02_eda_analysis.ipynb             # EDA — 7 charts with business insights
│   ├── 03_visualization.ipynb            # Interactive Plotly + Folium map
│   ├── 04_ml_recommendation.ipynb        # ML models + recommendation engine
│   └── 05_sql_analysis.ipynb             # SQL queries run via Python + SQLite
│
├── 📁 sql/
│   └── berlin_analysis_queries.sql       # 15+ SQL queries (CTEs, Window Functions)
│
├── 📁 streamlit/
│   └── app.py                            # Live web application
│
├── 📁 tableau/
│   └── berlin_dashboard.twbx             # Tableau dashboard
│
├── 📁 outputs/
│   └── charts/                           # All saved charts + interactive HTML files
│       ├── berlin_interactive_map.html   ← Open this in browser
│       └── ...
│
├── README.md
├── requirements.txt
└── .gitignore
```

---

##  Key Findings

###  Hidden Gem Neighbourhoods
These areas score **above average on rating and location** but **below average on price** — the best value in Berlin that most people overlook:


###  Most Overpriced Areas
High price tag not matched by proportionally better quality or location scores.

###  Best for Students (Private Rooms under €50/night)
Neighbourhoods with multiple affordable private room options, rating ≥ 4.0, and good transport links.

###  Best for Young Professionals (Entire Apartment €60–100/night)
Optimal balance of price, location score, and superhost quality ratio.

---

##  Machine Learning Results

| Model | MAE | R² Score |
|---|---|---|
| Random Forest | ~€18 | ~0.72 |
| Gradient Boosting | ~€20 | ~0.69 |
| Ridge Regression | ~€25 | ~0.58 |
| Linear Regression | ~€28 | ~0.54 |

**Key finding:** `accommodates`, `neighbourhood`, and `room_type` are the top 3 drivers of rental price in Berlin — not ratings or host quality.

---

##  Neighbourhood Value Score: How It Works

I built a custom scoring algorithm that ranks every neighbourhood on a 0–100 scale:

```
Value Score =
    Affordability    × 35%   (lower price = higher score)
  + Guest Rating     × 25%   (overall satisfaction)
  + Location Score   × 25%   (transport, amenities, centrality)
  + Cleanliness      × 10%   (listing quality)
  + Listing Choice   × 5%    (how many options exist)
```

This goes far beyond simple price comparison — it answers the real question every newcomer asks.

---

## SQL Highlights

The project includes 15+ SQL queries covering:

```sql
-- Hidden Gem Detection using CTEs
WITH neighbourhood_stats AS (
    SELECT neighbourhood,
           AVG(price_eur)            AS avg_price,
           AVG(review_scores_rating) AS avg_rating
    FROM listings
    GROUP BY neighbourhood
),
city_benchmarks AS (
    SELECT AVG(avg_price)  AS city_price,
           AVG(avg_rating) AS city_rating
    FROM neighbourhood_stats
)
SELECT ns.neighbourhood,
    CASE
        WHEN ns.avg_price  < cb.city_price
         AND ns.avg_rating > cb.city_rating
        THEN '💎 HIDDEN GEM'
        ELSE '🟡 Standard'
    END AS market_position
FROM neighbourhood_stats ns, city_benchmarks cb
ORDER BY ns.avg_rating DESC;
```

**Techniques used:** CTEs, Window Functions, RANK(), PARTITION BY, CASE WHEN, HAVING, subqueries

---

## 📊 Tableau Dashboard

Built using `neighbourhood_stats.csv` with 4 sheets:
- Neighbourhood Value Score ranking
- Price tier distribution treemap
- Price vs Rating scatter with trendline
- Top 10 best value vs most expensive comparison

---

## Full Tech Stack

| Technology | How I Used It |
|---|---|
| **Python — Pandas, NumPy** | Data cleaning, feature engineering, analysis |
| **Matplotlib + Seaborn** | 7 publication-ready static charts |
| **Plotly** | 5 interactive charts — scatter, sunburst, box plots |
| **Folium** | Interactive Berlin heatmap + neighbourhood markers |
| **Scikit-Learn** | Price prediction (Random Forest, GBM, Linear, Ridge) |
| **SQL + SQLite** | 15+ business queries — CTEs, Window Functions |
| **Streamlit** | Live web app with budget slider + map |
| **Tableau** | Executive-grade dashboard |

---

##  Setup Notes

**Dataset:** Download `listings.csv` from http://insideairbnb.com/get-the-data/ under Berlin, Germany. The file is large (20MB+) which is why it's excluded from this repository via `.gitignore`.

**Python version:** Tested on Python 3.10+. If using Python 3.14, use `python -m streamlit run streamlit/app.py` to ensure correct environment.

**VS Code users:** Each notebook uses `os.path` for file paths to handle VS Code's working directory behaviour correctly.

---

##  About me!

**Dhara Parmar**
MSc Artificial Intelligence — BTU Cottbus-Senftenberg, Germany

I built this project because I experienced the Berlin rental problem firsthand as an international student. The goal was to turn a frustrating real-world experience into a data product that actually helps people and to demonstrate end-to-end data analytics skills in the process.

📧 dharaprm.159@gmail.com
🔗 [LinkedIn](https://www.linkedin.com/in/dharap1509/)
🐙 [GitHub](https://github.com/dhara-prm)

---

## 📄 Data Source

**Inside Airbnb** — http://insideairbnb.com/get-the-data/
Data is publicly available under Creative Commons Attribution 4.0 International (CC BY 4.0).
This project uses the data for educational and portfolio purposes only.

---

*⭐ If you found this project useful or interesting, feel free to give it a star!*

[def]: 02_neighbourhood_prices.png