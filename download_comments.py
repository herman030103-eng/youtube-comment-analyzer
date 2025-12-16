"""
Скачивание комментариев YouTube в CSV файл
Простой скрипт без анализа тональности
"""

import argparse
import sys
import os
import csv
from dotenv import load_dotenv

from src.youtube_parser import YouTubeParser

def save_comments_to_csv(comments:  list, filename: str):
    """
    Сохранение комментариев в CSV
    
    Args:
        comments: Список комментариев
        filename: Имя файла
    """
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['username', 'comment'])
        writer.writeheader()
        
        for comment in comments:
            writer.writerow({
                'username': comment['username'],
                'comment': comment['comment']
            })
    
    print(f"✅ Сохранено {len(comments)} комментариев в {filename}")

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(
        description='Скачивание комментариев YouTube в CSV'
    )
    parser.add_argument(
        '--url',
        type=str,
        required=True,
        help='Ссылка на YouTube видео'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='comments.csv',
        help='Имя выходного CSV файла (по умолчанию: comments.csv)'
    )
    parser.add_argument(
        '--include-replies',
        action='store_true',
        help='Включить ответы на комментарии'
    )
    
    args = parser.parse_args()
    
    # Проверка API ключа
    api_key = os.getenv('YOUTUBE_API_KEY')
    if not api_key: 
        print("❌ Ошибка: YouTube API ключ не найден!")
        print("Создайте файл .env и добавьте:  YOUTUBE_API_KEY=ваш_ключ")
        sys.exit(1)
    
    print("📥 YouTube Comment Downloader")
    print("=" * 50)
    
    try:
        # Загрузка комментариев
        print(f"\n📥 Загрузка комментариев с видео...")
        if args.include_replies:
            print("   (включая ответы на комментарии)")
        
        youtube_parser = YouTubeParser(api_key)
        comments = youtube_parser.get_comments(
            args.url, 
            include_replies=args.include_replies
        )
        
        if not comments:
            print("❌ Комментарии не найдены или отключены на этом видео")
            sys.exit(1)
        
        print(f"✅ Загружено {len(comments)} комментариев")
        
        # Сохранение в CSV
        print(f"\n💾 Сохранение в {args.output}...")
        save_comments_to_csv(comments, args.output)
        
        # Статистика
        print("\n📊 Статистика:")
        print("=" * 50)
        print(f"Всего комментариев: {len(comments)}")
        print(f"Уникальных авторов: {len(set(c['username'] for c in comments))}")
        
        # Топ-3 самых активных
        from collections import Counter
        authors = [c['username'] for c in comments]
        top_authors = Counter(authors).most_common(3)
        
        print(f"\nТоп-3 самых активных:")
        for i, (author, count) in enumerate(top_authors, 1):
            print(f"{i}. {author}:  {count} комментариев")
        
        print(f"\n✅ Готово! Файл сохранён:  {args.output}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Прервано пользователем")
        sys.exit(0)
    except Exception as e: 
        print(f"\n❌ Ошибка:  {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()