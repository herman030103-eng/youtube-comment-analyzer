import pandas as pd

df = pd.read_csv("results.csv")

df = df.drop(columns=["sentiment_score"])

df.to_csv("comments.csv", index=False)
