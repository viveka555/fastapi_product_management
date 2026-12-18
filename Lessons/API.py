import pandas as pd
import requests

api_key = "49bc4f29cb041f28754897fbc74f1ee3"

df = pd.DataFrame()

for i in range(1, 49):

    url = f"https://api.themoviedb.org/3/movie/popular?api_key={api_key}&page={i}"

    response = requests.get(url)

    temp_df = pd.DataFrame(response.json()['results'])[
        ['title', 'original_language', 'overview', 'release_date', 'vote_count']
    ]

    df = pd.concat([df, temp_df], ignore_index=True)

pd.set_option('display.max_rows', None)

print(df) 


# print(df.info())