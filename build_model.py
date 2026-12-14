"""
Ek baar local machine par chalao:  python build_model.py
Ye tmdb CSV files se model/movie_list.csv banata hai (notebook wali same logic).
Dono CSV files isi folder mein rakho (ya data/ folder mein).
"""
import ast
import os
import pandas as pd

def find(name):
    for p in (name, os.path.join("data", name)):
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"{name} nahi mili. Isse is folder ya data/ folder mein rakho.")

def convert(text):
    return [i["name"] for i in ast.literal_eval(text)]

def fetch_director(text):
    return [i["name"] for i in ast.literal_eval(text) if i["job"] == "Director"]

def collapse(L):
    return [i.replace(" ", "") for i in L]

movies = pd.read_csv(find("tmdb_5000_movies.csv"))
credits = pd.read_csv(find("tmdb_5000_credits.csv"))

movies = movies.merge(credits, on="title")
movies = movies[["movie_id", "title", "overview", "genres", "keywords", "cast", "crew"]]
movies.dropna(inplace=True)

movies["genres"] = movies["genres"].apply(convert)
movies["keywords"] = movies["keywords"].apply(convert)
movies["cast"] = movies["cast"].apply(convert).apply(lambda x: x[0:3])
movies["crew"] = movies["crew"].apply(fetch_director)

for col in ["cast", "crew", "genres", "keywords"]:
    movies[col] = movies[col].apply(collapse)

movies["overview"] = movies["overview"].apply(lambda x: x.split())
movies["tags"] = movies["overview"] + movies["genres"] + movies["keywords"] + movies["cast"] + movies["crew"]

new = movies.drop(columns=["overview", "genres", "keywords", "cast", "crew"]).reset_index(drop=True)
new["tags"] = new["tags"].apply(lambda x: " ".join(x))

os.makedirs("model", exist_ok=True)
new.to_csv("model/movie_list.csv", index=False)
print("Done! movies:", new.shape, "->", "model/movie_list.csv")
