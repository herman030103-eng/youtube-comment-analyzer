python download_comments. py --url "https://www.youtube.com/watch?v=XsreXOypRy8"


# С Transformers (рекомендуется для лучшего качества)
python main_v3.py --csv comments.csv --output results.csv

# С улучшенным Ollama
python main_v3.py --csv comments. csv --output results.csv --analyzer ollama --model llama3.2

# Или с более умной моделью Ollama
python main_v3.py --csv comments.csv --output results.csv --analyzer ollama --model llama3.1: 8b

# Используйте специализированную русскоязычную модель
python main_v3.py --csv comments.csv --output results_rus.csv --model "blanchefort/rubert-base-cased-sentiment"
python main_v3.py --csv comments.csv --output results_cointegrated.csv --model "cointegrated/rubert-tiny-sentiment-balanced"