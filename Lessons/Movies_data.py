import pandas as pd
import requests

api_key = "49bc4f29cb041f28754897fbc74f1ee3"

url = f"https://api.themoviedb.org/3/movie/popular?api_key={api_key}"

response = requests.get(url)

df = pd.DataFrame(response.json()['results'])[['title','original_language','overview','release_date','vote_count']]

df = pd.DataFrame()

# print(df)

for i in range(1,48):
    response = requests.get(url)
    temp_df = pd.DataFrame(response.json()['results'])[['title','original_language','overview','release_date','vote_count']]
    df = df.concat(temp_df, ignore_index=True)



