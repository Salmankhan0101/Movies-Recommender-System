import os
import pickle

import requests
import streamlit as st

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

PLACEHOLDER = "https://placehold.co/500x750?text=No+Poster"


def get_api_key():
    # Streamlit Cloud: Settings -> Secrets mein TMDB_API_KEY daalo
    try:
        return st.secrets["TMDB_API_KEY"]
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def fetch_poster(movie_id, api_key):
    if not api_key:
        return PLACEHOLDER
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&language=en-US"
        data = requests.get(url, timeout=5).json()
        poster_path = data.get("poster_path")
        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path
    except Exception:
        pass
    return PLACEHOLDER


@st.cache_resource(show_spinner="Model load ho raha hai...")
def load_model():
    base = os.path.dirname(os.path.abspath(__file__))

    def path(name):
        # file root mein ho ya model/ folder mein, dono chalega
        for p in (os.path.join(base, name), os.path.join(base, "model", name)):
            if os.path.exists(p):
                return p
        raise FileNotFoundError(f"{name} repo mein nahi mili")

    movies = pickle.load(open(path("movie_list.pkl"), "rb"))
    similarity = pickle.load(open(path("similarity.pkl"), "rb"))
    return movies, similarity


def recommend(movie, movies, similarity, n=5):
    index = movies[movies["title"] == movie].index[0]
    api_key = get_api_key()
    names, posters = [], []
    for i in similarity["indices"][index][:n]:
        names.append(movies.iloc[i].title)
        posters.append(fetch_poster(int(movies.iloc[i].movie_id), api_key))
    return names, posters


st.header("🎬 Movie Recommender System")
movies, similarity = load_model()

selected_movie = st.selectbox(
    "Type or select a movie from the dropdown", movies["title"].values
)

if st.button("Show Recommendation"):
    names, posters = recommend(selected_movie, movies, similarity)
    cols = st.columns(5)
    for col, name, poster in zip(cols, names, posters):
        with col:
            st.text(name)
            st.image(poster)
