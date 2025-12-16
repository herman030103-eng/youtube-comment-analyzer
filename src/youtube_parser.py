"""
YouTube Parser
Модуль для парсинга комментариев с YouTube видео
"""

import re
from typing import List, Dict
from googleapiclient. discovery import build
from googleapiclient.errors import HttpError

class YouTubeParser:
    """Класс для работы с YouTube API и извлечения комментариев"""

    def __init__(self, api_key: str):
        """
        Инициализация парсера

        Args:
            api_key:  YouTube Data API ключ
        """
        self.api_key = api_key
        self.youtube = build('youtube', 'v3', developerKey=api_key)

    def extract_video_id(self, url:  str) -> str:
        """
        Извлечение video ID из URL

        Args:
            url: URL YouTube видео

        Returns:
            Video ID

        Raises:
            ValueError:  Если URL невалидный
        """
        # Паттерны для различных форматов YouTube URL
        patterns = [
            r'youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',  # Стандартный формат
            r'youtu\.be/([a-zA-Z0-9_-]{11})',              # Короткий формат
            r'youtube\. com/embed/([a-zA-Z0-9_-]{11})',     # Embed формат
            r'youtube\.com/v/([a-zA-Z0-9_-]{11})',         # /v/ формат
            r'youtube\.com/shorts/([a-zA-Z0-9_-]{11})',    # Shorts формат
        ]

        for pattern in patterns:
            match = re. search(pattern, url)
            if match:
                video_id = match.group(1)
                print(f"✓ Извлечен Video ID: {video_id}")
                return video_id

        # Если ничего не найдено, попробуем найти любую строку из 11 символов
        simple_match = re.search(r'[a-zA-Z0-9_-]{11}', url)
        if simple_match:
            video_id = simple_match.group(0)
            print(f"✓ Извлечен Video ID: {video_id}")
            return video_id

        raise ValueError(f"Невозможно извлечь video ID из URL: {url}")

    def get_comments(self, video_url:  str, max_results: int = 100) -> List[Dict[str, str]]:
        """
        Получение всех комментариев с видео

        Args:
            video_url: URL YouTube видео
            max_results:  Максимальное количество комментариев за один запрос (по умолчанию 100)

        Returns:
            Список словарей с комментариями [{'username': str, 'comment': str}, ...]
        """
        try:
            video_id = self.extract_video_id(video_url)
        except ValueError as e:
            raise ValueError(f"Ошибка в URL: {e}")

        comments = []
        next_page_token = None
        page_count = 0

        try:
            while True:
                page_count += 1
                print(f"  Загрузка страницы {page_count}.. .", end='\r')

                # Запрос к API
                request = self.youtube. commentThreads().list(
                    part='snippet',
                    videoId=video_id,
                    maxResults=max_results,
                    pageToken=next_page_token,
                    textFormat='plainText'
                )

                response = request. execute()

                # Извлечение комментариев
                for item in response.get('items', []):
                    comment_data = item['snippet']['topLevelComment']['snippet']
                    comments.append({
                        'username': comment_data['authorDisplayName'],
                        'comment': comment_data['textDisplay']
                    })

                # Проверка наличия следующей страницы
                next_page_token = response.get('nextPageToken')
                if not next_page_token:
                    break

            print(f"  Загружено {page_count} страниц                    ")

        except HttpError as e:
            if e.resp.status == 403:
                raise Exception("Комментарии отключены на этом видео или достигнут лимит API")
            elif e.resp.status == 404:
                raise Exception("Видео не найдено")
            else:
                raise Exception(f"Ошибка YouTube API: {e}")
        
        return comments