"""
Berlin Rental Intelligence — Streamlit Web App
================================================
Author: Dhara Parmar
Description: Interactive neighbourhood recommendation system for Berlin
Run: streamlit run streamlit/app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Berlin Rental Intelligence",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS — Professional Dark Theme
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #1C1C2E 0%, #2D2D44 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        border-left: 5px solid #E63946;
    }

    .main-header h1 {
        color: #FFFFFF;
        font-size: 2.4rem;
        font-weight: 700;
        margin: 0;
        line-height: 1.2;
    }

    .main-header p {
        color: #8D99AE;
        font-size: 1rem;
        margin-top: 0.5rem;
    }

    .metric-card {
        background: white;
        padding: 1.2rem 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #2A9D8F;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
        margin-bottom: 1rem;
    }

    .metric-card h3 {
        color: #1C1C2E;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
    }

    .metric-card p {
        color: #8D99AE;
        font-size: 0.85rem;
        margin: 0;
        margin-top: 0.2rem;
    }

    .rec-card {
        background: linear-gradient(135deg, #f8f9fa, #ffffff);
        padding: 1.2rem 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #2A9D8F;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin-bottom: 0.8rem;
    }

    .rec-card h4 { color: #1C1C2E; margin: 0 0 0.4rem 0; font-size: 1.1rem; }
    .rec-card .score { color: #2A9D8F; font-weight: 700; font-size: 1.3rem; }

    .stSelectbox label, .stSlider label { font-weight: 600; color: #1C1C2E; }

    div[data-testid="metric-container"] {
        background: white;
        border: 1px solid #E9ECEF;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    }

    .section-header {
        font-size: 1.4rem;
        font-weight: 700;
        color: #1C1C2E;
        border-bottom: 3px solid #E63946;
        padding-bottom: 0.5rem;
        margin: 1.5rem 0 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# LOAD DATA
# ============================================================
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('data/processed/berlin_listings_clean.csv', low_memory=False)
        nb = pd.read_csv('data/processed/neighbourhood_stats.csv')
        return df, nb
    except FileNotFoundError:
        st.error("⚠️ Data not found. Please run Notebook 01 first to generate processed data.")
        st.stop()

df, nb = load_data()
neighbourhood_col = 'neighbourhood_cleansed' if 'neighbourhood_cleansed' in df.columns else 'neighbourhood'


# ============================================================
# HEADER
# ============================================================
st.markdown("""
<div class="main-header">
    <h1>🏙️ Berlin Rental Intelligence System</h1>
    <p>Data-driven neighbourhood recommendations for students & young professionals moving to Berlin</p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR — USER INPUTS
# ============================================================
st.sidebar.markdown("## 🎯 Find Your Neighbourhood")
st.sidebar.markdown("---")

budget = st.sidebar.slider(
    "💶 Max Budget per Night (€)",
    min_value=15, max_value=300, value=60, step=5,
    help="Your maximum nightly budget in EUR"
)

room_type = st.sidebar.selectbox(
    "🏠 Room Type",
    options=['Private Room', 'Entire Apartment', 'Shared Room'],
    index=0
)

min_rating = st.sidebar.slider(
    "⭐ Minimum Rating",
    min_value=3.0, max_value=5.0, value=4.0, step=0.1
)

top_n = st.sidebar.slider(
    "📊 Number of Recommendations",
    min_value=3, max_value=10, value=5
)

st.sidebar.markdown("---")
st.sidebar.markdown(f"""
**💡 Monthly Estimate**
At €{budget}/night → **~€{budget*30:,}/month**
""")

st.sidebar.markdown("---")
st.sidebar.markdown("""
**About this project**
Built using real Berlin listings data from Inside Airbnb (2024/2025).

**Tech stack:** Python · SQL · Plotly · Folium · Scikit-Learn · Streamlit

**Author:** Dhara Parmar | MSc AI, BTU Cottbus-Senftenberg
""")


# ============================================================
# TOP KPIs
# ============================================================
st.markdown('<div class="section-header">📊 Berlin Market Overview</div>', unsafe_allow_html=True)

col1, col2, col3, col4, col5 = st.columns(5)

filtered_base = df[
    (df['price_eur'] <= budget) &
    (df['room_type_clean'] == room_type)
]

col1.metric("Total Listings", f"{len(df):,}")
col2.metric("Avg Price/Night", f"€{df['price_eur'].mean():.0f}")
col3.metric("Neighbourhoods", f"{df[neighbourhood_col].nunique()}")
col4.metric(f"Within Budget", f"{len(filtered_base):,}", f"{len(filtered_base)/len(df)*100:.0f}% of market")
col5.metric("Avg Rating", f"{df['review_scores_rating'].mean():.2f} ⭐")


# ============================================================
# RECOMMENDATION ENGINE
# ============================================================
st.markdown('<div class="section-header">🎯 Your Personalised Recommendations</div>', unsafe_allow_html=True)

def get_recommendations(budget, room_type, min_rating, top_n):
    filtered = df[
        (df['price_eur'] <= budget) &
        (df['room_type_clean'] == room_type) &
        (df['review_scores_rating'] >= min_rating)
    ].copy()

    if len(filtered) < 5:
        return None

    recs = filtered.groupby(neighbourhood_col).agg(
        available_listings=('price_eur', 'count'),
        avg_price=('price_eur', 'mean'),
        median_price=('price_eur', 'median'),
        avg_rating=('review_scores_rating', 'mean'),
        avg_location=('review_scores_location', 'mean'),
        avg_cleanliness=('review_scores_cleanliness', 'mean')
    ).reset_index()
    recs.columns = ['neighbourhood'] + list(recs.columns[1:])

    recs = recs.merge(nb[['neighbourhood', 'value_score', 'value_tier']], on='neighbourhood', how='left')
    recs = recs[recs['available_listings'] >= 3]

    recs['budget_fit'] = 1 - (recs['avg_price'] / budget).clip(0, 1)
    recs['rec_score'] = (
        recs['budget_fit'] * 0.40 +
        (recs['avg_rating'] / 5) * 0.30 +
        (recs['avg_location'].fillna(4) / 5) * 0.20 +
        (recs['avg_cleanliness'].fillna(4) / 5) * 0.10
    ) * 100

    return recs.sort_values('rec_score', ascending=False).head(top_n)

recs = get_recommendations(budget, room_type, min_rating, top_n)

if recs is None:
    st.warning(f"⚠️ No listings found for budget €{budget}/night with {room_type}. Try increasing your budget.")
else:
    # Display recommendation cards
    cols = st.columns(min(top_n, 3))
    for i, (_, row) in enumerate(recs.iterrows()):
        col_idx = i % 3
        with cols[col_idx]:
            tier = str(row.get('value_tier', 'N/A'))
            score = row['rec_score']
            score_color = '#2A9D8F' if score >= 70 else '#F4A261' if score >= 50 else '#E63946'

            st.markdown(f"""
            <div class="rec-card">
                <h4>📍 {row['neighbourhood']}</h4>
                <span class="score" style="color:{score_color}">Score: {score:.0f}/100</span>
                <br><br>
                💶 Avg: <b>€{row['avg_price']:.0f}/night</b> (~€{row['avg_price']*30:.0f}/mo)<br>
                ⭐ Rating: <b>{row['avg_rating']:.2f}/5.0</b><br>
                🏠 Options: <b>{int(row['available_listings'])} listings</b><br>
                🏆 Value Tier: <b>{tier}</b>
            </div>
            """, unsafe_allow_html=True)

    # Recommendation chart
    fig_rec = px.bar(
        recs.sort_values('rec_score'),
        x='rec_score',
        y='neighbourhood',
        orientation='h',
        color='avg_price',
        color_continuous_scale='RdYlGn_r',
        hover_data={'avg_price': ':.0f', 'avg_rating': ':.2f', 'available_listings': True},
        title=f'Top {top_n} Neighbourhoods for {room_type} under €{budget}/night',
        labels={'rec_score': 'Recommendation Score', 'neighbourhood': '', 'avg_price': 'Avg Price (€)'},
        template='plotly_white'
    )
    fig_rec.update_layout(
        height=400, font=dict(family='Arial', size=12),
        title_font_size=15, coloraxis_colorbar=dict(title='Avg Price (€)')
    )
    st.plotly_chart(fig_rec, use_container_width=True)


# ============================================================
# INTERACTIVE MAP
# ============================================================
st.markdown('<div class="section-header">🗺️ Berlin Neighbourhood Map</div>', unsafe_allow_html=True)

@st.cache_data
def build_map(budget, room_type):
    m = folium.Map(location=[52.5200, 13.4050], zoom_start=11, tiles='CartoDB positron')

    nb_valid = nb[nb['total_listings'] >= 15].copy()

    for _, row in nb_valid.iterrows():
        score = row.get('value_score', 50)
        avg_price = row.get('avg_price', 0)

        color = 'green' if score >= 70 else 'blue' if score >= 55 else 'orange' if score >= 40 else 'red'
        within_budget = avg_price <= budget

        popup_html = f"""
        <div style="font-family:Arial; width:200px; padding:8px;">
            <b style="font-size:14px;">{row['neighbourhood']}</b>
            <hr style="margin:4px 0">
            🏆 Value Score: <b>{score:.0f}/100</b><br>
            💶 Avg Price: <b>€{avg_price:.0f}/night</b><br>
            ⭐ Rating: <b>{row.get('avg_rating', 0):.2f}</b><br>
            🏠 Listings: <b>{int(row.get('total_listings', 0)):,}</b><br>
            {'✅ Within your budget!' if within_budget else '❌ Over your budget'}
        </div>
        """

        folium.CircleMarker(
            location=[row['centre_lat'], row['centre_lon']],
            radius=8 if within_budget else 5,
            color='white',
            weight=2,
            fill=True,
            fill_color=color if within_budget else '#cccccc',
            fill_opacity=0.85 if within_budget else 0.4,
            popup=folium.Popup(popup_html, max_width=230),
            tooltip=f"{row['neighbourhood']} | Score: {score:.0f} | €{avg_price:.0f}/night"
        ).add_to(m)

    return m

berlin_map = build_map(budget, room_type)
st_folium(berlin_map, width=None, height=500)

st.caption("🟢 Best Value  🔵 Good Value  🟠 Average  🔴 Overpriced  ⬜ Over your budget")


# ============================================================
# PRICE ANALYSIS CHARTS
# ============================================================
st.markdown('<div class="section-header">📈 Market Analysis</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    # Price distribution
    fig_dist = px.histogram(
        df, x='price_eur', nbins=50,
        color='room_type_clean',
        color_discrete_sequence=['#E63946', '#2A9D8F', '#F4A261', '#8D99AE'],
        title='Price Distribution by Room Type',
        labels={'price_eur': 'Price per Night (€)', 'count': 'Listings'},
        template='plotly_white', barmode='overlay', opacity=0.7
    )
    fig_dist.add_vline(x=budget, line_dash='dash', line_color='#1C1C2E',
                       annotation_text=f'Your budget: €{budget}')
    fig_dist.update_xaxes(range=[0, 300])
    fig_dist.update_layout(height=380, font=dict(family='Arial', size=11))
    st.plotly_chart(fig_dist, use_container_width=True)

with col2:
    # Value score scatter
    nb_plot = nb[nb['total_listings'] >= 15].copy()
    fig_scatter = px.scatter(
        nb_plot, x='avg_price', y='avg_rating',
        size='total_listings', color='value_score',
        hover_name='neighbourhood',
        color_continuous_scale='RdYlGn',
        title='Price vs Rating — Neighbourhood Value Matrix',
        labels={'avg_price': 'Avg Price (€)', 'avg_rating': 'Avg Rating', 'value_score': 'Value Score'},
        template='plotly_white'
    )
    fig_scatter.add_vline(x=budget, line_dash='dash', line_color='#E63946',
                          annotation_text=f'Budget: €{budget}')
    fig_scatter.update_layout(height=380, font=dict(family='Arial', size=11))
    st.plotly_chart(fig_scatter, use_container_width=True)


# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#8D99AE; font-size:0.85rem; padding:1rem;">
    🏙️ <b>Berlin Rental Intelligence System</b> | Built by Dhara Parmar<br>
    Data: Inside Airbnb Berlin 2024/2025 | Stack: Python · SQL · Plotly · Folium · Scikit-Learn · Streamlit<br>
    <i>MSc Artificial Intelligence, BTU Cottbus-Senftenberg</i>
</div>
""", unsafe_allow_html=True)