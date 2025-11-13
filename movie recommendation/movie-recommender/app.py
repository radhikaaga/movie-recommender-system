import pickle
import streamlit as st
import pickle
import pandas as pd
import requests
import random

# ---------------- OMDb API Key ----------------
OMDB_API_KEY = "8d9fcfd6"   # apna API key yaha daalna

# ---------------- Load Movies Dataset ----------------
movies_dict = pickle.load(open('movie_list.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))

# ---------------- Fetch Movie Details ----------------
def fetch_movie_details(movie_name):
    url = f"http://www.omdbapi.com/?t={movie_name}&apikey={OMDB_API_KEY}"
    response = requests.get(url)
    data = response.json()
    return data

# ---------------- Recommendation Function ----------------
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    recommended_movies = []
    for i in distances[1:6]:
        recommended_movies.append(movies.iloc[i[0]].title)
    return recommended_movies

# ---------------- Streamlit UI ----------------
st.set_page_config(page_title="Movie Recommender", layout="wide")
st.markdown("<h1 style='text-align:center; color:#FF4B4B;'>🎬 Movie Recommendation System</h1>", unsafe_allow_html=True)

# ---------------- Sidebar ----------------
st.sidebar.title("⚡ Explore")
st.sidebar.markdown("Choose options below 👇")

# Genre filter (demo)
genres = ["All", "Action", "Comedy", "Drama", "Thriller", "Sci-Fi", "Romance"]
selected_genre = st.sidebar.selectbox("🎭 Filter by Genre", genres)

# Theme toggle
dark_theme = """
<style>
.stButton>button {background-color:#1f1f1f; color:white; border-radius:10px; border:1px solid #555;}
.stButton>button:hover {background-color:#333;}
img {transition: transform 0.3s ease;}
img:hover {transform: scale(1.08); border-radius:12px; box-shadow:0px 4px 20px rgba(0,0,0,0.5);}
[data-testid="stAppViewContainer"] {background-color:#0e1117; color:white;}
</style>
"""
light_theme = """
<style>
.stButton>button {background-color:#f5f5f5; color:black; border-radius:10px; border:1px solid #ccc;}
.stButton>button:hover {background-color:#ddd;}
img {transition: transform 0.3s ease;}
img:hover {transform: scale(1.08); border-radius:12px; box-shadow:0px 4px 20px rgba(0,0,0,0.3);}
[data-testid="stAppViewContainer"] {background-color:#ffffff; color:black;}
</style>
"""
theme = st.sidebar.radio("🌓 Theme", ["Dark", "Light"])
st.markdown(dark_theme if theme=="Dark" else light_theme, unsafe_allow_html=True)

st.sidebar.markdown("---")
#st.sidebar.info("This app uses **OMDb API** + **Content Similarity** to suggest movies!")

# ---------------- Search Bar ----------------
selected_movie = st.selectbox("🔍 Search Movies", movies['title'].values)

# ---------------- Recommendation Section ----------------
if st.button("✨ Recommend"):
    st.subheader(f"🎥 Results for: {selected_movie}")
    details = fetch_movie_details(selected_movie)
    if details.get("Response") == "True":
        with st.expander("📌 Movie Details", expanded=True):
            poster_url = details.get("Poster", "N/A")
            if poster_url != "N/A":
                st.image(poster_url, width=250)
            else:
                st.image("https://via.placeholder.com/250x350?text=No+Image", width=250)
            st.markdown(f"**⭐ IMDb Rating:** {details['imdbRating']}")
            st.markdown(f"**🎭 Genre:** {details.get('Genre', 'N/A')}")
            st.markdown(f"**📝 Plot:** {details.get('Plot', 'N/A')}")

    recs = recommend(selected_movie)
    st.markdown("---")
    st.markdown("<h3 style='color:#00BFFF;'>🔮 Recommended Movies:</h3>", unsafe_allow_html=True)
    cols = st.columns(len(recs))
    for i, rec in enumerate(recs):
        rec_details = fetch_movie_details(rec)
        if rec_details.get("Response") == "True":
            with cols[i]:
                poster_url = rec_details.get("Poster", "N/A")
                if poster_url != "N/A":
                    st.image(poster_url, width=150, caption=rec_details["Title"])
                else:
                    st.image("https://via.placeholder.com/150x220?text=No+Image", width=150, caption=rec_details["Title"])

# ---------------- Trending Section ----------------
st.markdown("---")
st.markdown("<h2 style='color:#32CD32;'>🔥 Trending Movies</h2>", unsafe_allow_html=True)
trending_list = random.sample(list(movies['title'].values), 5)
cols = st.columns(5)
for i, mov in enumerate(trending_list):
    mov_details = fetch_movie_details(mov)
    if mov_details.get("Response") == "True":
        with cols[i]:
            poster_url = mov_details.get("Poster", "N/A")
            if poster_url != "N/A":
                st.image(poster_url, width=150, caption=mov_details["Title"])
            else:
                st.image("https://via.placeholder.com/150x220?text=No+Image", width=150, caption=mov_details["Title"])
