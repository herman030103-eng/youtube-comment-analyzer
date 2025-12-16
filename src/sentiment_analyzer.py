"""
Sentiment Analyzer
Модуль для анализа тональности комментариев
"""

from typing import List, Dict
from tqdm import tqdm
import warnings
import re

warnings.filterwarnings('ignore')


class SentimentAnalyzer:
    """Класс для анализа тональности текста"""

    def __init__(self, analyzer_type: str = 'transformers', model_name: str = None):
        """
        Инициализация анализатора

        Args:
            analyzer_type:   Тип анализатора ('transformers' или 'ollama')
            model_name:  Название модели (опционально)
        """
        self.analyzer_type = analyzer_type
        self.model_name = model_name

        if analyzer_type == 'transformers':
            self._init_transformers(model_name)
        elif analyzer_type == 'ollama':
            self._init_ollama(model_name)
        else:
            raise ValueError(f"Неизвестный тип анализатора: {analyzer_type}")

    def _init_transformers(self, model_name: str = None):
        """Инициализация Transformers модели"""
        from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification, AutoConfig
        import torch

        # Выбор модели
        if model_name is None:
            model_name = "blanchefort/rubert-base-cased-sentiment"

        self.model_name = model_name
        print(f"Загрузка модели {model_name}...")

        try:
            # Загрузка конфигурации
            config = AutoConfig.from_pretrained(model_name)

            tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                use_fast=True,
                trust_remote_code=True
            )

            model = AutoModelForSequenceClassification.from_pretrained(
                model_name,
                trust_remote_code=True
            )

            device = 0 if torch.cuda.is_available() else -1

            # ИСПРАВЛЕНО: используем top_k=None вместо return_all_scores
            self.pipeline = pipeline(
                "sentiment-analysis",
                model=model,
                tokenizer=tokenizer,
                device=device,
                top_k=None  # Возвращает ВСЕ метки с вероятностями
            )

            print("✅ Модель загружена")

            if hasattr(config, 'id2label'):
                print(f"📋 Метки модели: {config.id2label}")
                self.id2label = config.id2label

        except Exception as e:
            print(f"⚠️ Ошибка загрузки модели {model_name}: {e}")
            raise

    def _init_ollama(self, model_name: str = None):
        """Инициализация Ollama"""
        import ollama
        import os

        self.ollama_client = ollama.Client(
            host=os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        )
        self.ollama_model = model_name or os.getenv('OLLAMA_MODEL', 'llama3.2')

        try:
            self.ollama_client.generate(
                model=self.ollama_model,
                prompt="test",
                options={"num_predict": 1}
            )
            print(f"✅ Ollama подключен, модель:  {self.ollama_model}")
        except Exception as e:
            print(f"❌ Ошибка подключения к Ollama: {e}")
            raise

    def _analyze_with_transformers(self, text: str) -> float:
        """
        Анализ текста с помощью Transformers

        Args:
            text: Текст для анализа

        Returns:
            Оценка от -1 до 1
        """
        if not text or len(text.strip()) == 0:
            return 0.0

        try:
            text_truncated = text[:512]
            results = self.pipeline(text_truncated)

            # results = [[
            #   {'label': 'negative', 'score': 0.05},
            #   {'label':  'neutral', 'score':  0.10},
            #   {'label':  'positive', 'score':  0.85}
            # ]]

            # Извлекаем первый элемент (это список результатов)
            if isinstance(results, list) and len(results) > 0:
                scores_list = results[0]
            else:
                return 0.0

            # Создаем словарь label -> score
            scores_dict = {}
            for item in scores_list:
                label = item['label'].lower()
                scores_dict[label] = item['score']

            # Получаем вероятности
            pos_score = scores_dict.get('positive', 0.0)
            neg_score = scores_dict.get('negative', 0.0)
            neu_score = scores_dict.get('neutral', 0.0)

            # Взвешенная сумма
            sentiment_score = (pos_score * 1.0) + (neu_score * 0.0) + (neg_score * -1.0)

            return round(sentiment_score, 3)

        except Exception as e:
            print(f"\n⚠️ Ошибка анализа: {e}")
            print(f"   Результаты: {results if 'results' in locals() else 'N/A'}")
            return 0.0

    def _analyze_with_ollama(self, text: str) -> float:
        """Анализ текста с помощью Ollama"""
        if not text or len(text.strip()) == 0:
            return 0.0

        prompt = f"""Проанализируй тональность этого комментария и дай точную оценку от -1.0 до 1.0.

ВАЖНО: Используй десятичные числа для нюансов!  

Примеры:  
- "Это ужасно!" → -0.9
- "Не очень, могло быть лучше" → -0.3
- "Нормально" → 0.0
- "Довольно хорошо!" → 0.6
- "Абсолютно потрясающе! !" → 0.95

Шкала: 
-1.0 до -0.7: Очень негативно (злость, ненависть)
-0.6 до -0.3: Умеренно негативно (разочарование, критика)
-0.2 до 0.2: Нейтрально (факты, баланс)
0.3 до 0.6: Умеренно позитивно (удовлетворение)
0.7 до 1.0: Очень позитивно (восторг, любовь)

Комментарий: "{text[: 500]}"

Ответь ТОЛЬКО числом от -1.0 до 1.0 (например, 0.7 или -0.3):"""

        try:
            response = self.ollama_client.generate(
                model=self.ollama_model,
                prompt=prompt,
                options={
                    "temperature": 0.5,
                    "num_predict": 20,
                    "top_p": 0.9
                }
            )

            response_text = response['response'].strip()
            numbers = re.findall(r'-?\d*\.?\d+', response_text)

            if numbers:
                score = float(numbers[0])
                score = max(-1.0, min(1.0, score))
                return round(score, 3)
            else:
                response_lower = response_text.lower()
                if 'positive' in response_lower or 'позитив' in response_lower:
                    return 0.5
                elif 'negative' in response_lower or 'негатив' in response_lower:
                    return -0.5
                else:
                    return 0.0

        except Exception as e:
            print(f"\n⚠️ Ошибка при анализе:  {e}")
            return 0.0

    def analyze(self, text: str) -> float:
        """Анализ одного текста"""
        if self.analyzer_type == 'transformers':
            return self._analyze_with_transformers(text)
        else:
            return self._analyze_with_ollama(text)

    def analyze_batch(self, comments: List[Dict[str, str]]) -> List[Dict[str, any]]:
        """Анализ списка комментариев"""
        results = []

        # Тестируем на первых примерах
        if len(comments) > 0:
            print("\n🧪 Тестирование на примерах:")
            test_samples = [
                "Отличное видео!  Спасибо! ",
                "Ужасный контент",
                "Нормально",
            ]

            for i, text in enumerate(test_samples, 1):
                score = self.analyze(text)
                print(f"{i}.[{score:+.3f}] {text}")
            print()

        for comment in tqdm(comments, desc="Анализ комментариев"):
            score = self.analyze(comment['comment'])
            results.append({
                'username': comment['username'],
                'comment': comment['comment'],
                'sentiment_score': score
            })

        return results
