"""
YouTube Comment Sentiment Analyzer
Главный файл программы для запуска анализа
"""

import argparse
import sys
import os
import csv
from pathlib import Path
from dotenv import load_dotenv

from src.youtube_parser import YouTubeParser
from src. sentiment_analyzer import SentimentAnalyzer
from src.csv_exporter import CSVExporter

def load_comments_from_csv(csv_file: str) -> list:
    """
    Загрузка комментариев из CSV файла
    
    Args:
        csv_file: Путь к CSV файлу с колонками username, comment
        
    Returns: 
        Список словарей с комментариями
    """
    comments = []
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if 'username' in row and 'comment' in row:
                    comments.append({
                        'username': row['username'],
                        'comment':  row['comment']
                    })
        
        print(f"✅ Загружено {len(comments)} комментариев из {csv_file}")
        return comments
        
    except FileNotFoundError: 
        print(f"❌ Файл {csv_file} не найден!")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Ошибка при чтении CSV:  {e}")
        sys.exit(1)

def main():
    # Загрузка переменных окружения
    load_dotenv()
    
    # Парсинг аргументов командной строки
    parser = argparse.ArgumentParser(
        description='Анализ тональности комментариев YouTube видео'
    )
    
    # Группа для выбора источника комментариев
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        '--url',
        type=str,
        help='Ссылка на YouTube видео (загрузка через API)'
    )
    source_group.add_argument(
        '--csv',
        type=str,
        help='Путь к CSV файлу с комментариями (username, comment)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='results.csv',
        help='Имя выходного CSV файла (по умолчанию:  results.csv)'
    )
    parser.add_argument(
        '--analyzer',
        type=str,
        choices=['transformers', 'ollama'],
        default='transformers',
        help='Тип анализатора (по умолчанию: transformers)'
    )
    parser.add_argument(
        '--model',
        type=str,
        default=None,
        help='Название модели для анализа'
    )
    parser.add_argument(
        '--include-replies',
        action='store_true',
        help='Включить ответы на комментарии (только для --url)'
    )
    
    args = parser.parse_args()
    
    print("🎬 YouTube Comment Sentiment Analyzer")
    print("=" * 50)
    
    try:
        # 1. Получение комментариев
        if args.csv:
            # Загрузка из CSV
            print(f"\n📂 Загрузка комментариев из CSV...")
            comments = load_comments_from_csv(args.csv)
            video_url = None
            
        else:
            # Загрузка через API
            api_key = os.getenv('YOUTUBE_API_KEY')
            if not api_key: 
                print("❌ Ошибка: YouTube API ключ не найден!")
                print("Создайте файл . env и добавьте:  YOUTUBE_API_KEY=ваш_ключ")
                sys.exit(1)
            
            print(f"\n📥 Загрузка комментариев с видео...")
            if args.include_replies:
                print("   (включая ответы на комментарии)")
            
            youtube_parser = YouTubeParser(api_key)
            comments = youtube_parser.get_comments(args. url, include_replies=args. include_replies)
            video_url = args.url
        
        if not comments:
            print("❌ Комментарии не найдены")
            sys.exit(1)
        
        print(f"✅ Всего комментариев: {len(comments)}")
        
        # 2. Анализ тональности
        print(f"\n🤖 Анализ тональности ({args.analyzer})...")
        analyzer = SentimentAnalyzer(
            analyzer_type=args.analyzer,
            model_name=args.model
        )
        
        analyzed_comments = analyzer.analyze_batch(comments)
        
        # 3. Экспорт в CSV
        print(f"\n💾 Сохранение результатов в {args.output}...")
        exporter = CSVExporter()
        exporter.export(analyzed_comments, args.output, video_url or "from CSV")
        
        # 4. Статистика
        print("\n📊 Статистика:")
        print("=" * 50)
        scores = [c['sentiment_score'] for c in analyzed_comments]
        avg_score = sum(scores) / len(scores)
        positive = len([s for s in scores if s > 0.2])
        neutral = len([s for s in scores if -0.2 <= s <= 0.2])
        negative = len([s for s in scores if s < -0.2])
        
        print(f"Всего комментариев: {len(analyzed_comments)}")
        print(f"Средняя оценка: {avg_score:.3f}")
        print(f"Позитивные:  {positive} ({positive/len(scores)*100:.1f}%)")
        print(f"Нейтральные: {neutral} ({neutral/len(scores)*100:.1f}%)")
        print(f"Негативные: {negative} ({negative/len(scores)*100:.1f}%)")
        
        # Дополнительная статистика по распределению
        print(f"\n📈 Распределение оценок:")
        print(f"Мин: {min(scores):.3f}")
        print(f"Макс: {max(scores):.3f}")
        
        # Подсчет уникальных значений
        unique_scores = {}
        for s in scores:
            unique_scores[s] = unique_scores.get(s, 0) + 1
        
        if len(unique_scores) <= 5:
            print(f"⚠️  ВНИМАНИЕ: Обнаружено только {len(unique_scores)} уникальных значений!")
            print(f"Распределение:  {unique_scores}")
            print(f"Возможно, модель работает некорректно.  Попробуйте другую модель.")
        
        print(f"\n✅ Готово!  Результаты сохранены в {args.output}")
        
    except KeyboardInterrupt: 
        print("\n\n⚠️ Прервано пользователем")
        sys.exit(0)
    except Exception as e: 
        print(f"\n❌ Ошибка:  {str(e)}")
        sys.exit(1)

if __name__ == "__main__": 
    main()