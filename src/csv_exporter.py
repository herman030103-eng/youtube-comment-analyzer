"""
CSV Exporter
Модуль для экспорта результатов в CSV
"""

import csv
from typing import List, Dict
from datetime import datetime

class CSVExporter:
    """Класс для экспорта данных в CSV"""
    
    def export(self, data: List[Dict], filename: str, video_url: str = None):
        """
        Экспорт данных в CSV файл
        
        Args:
            data: Список словарей с данными
            filename: Имя выходного файла
            video_url: URL видео (для метаданных)
        """
        if not data:
            raise ValueError("Нет данных для экспорта")
        
        # Запись CSV
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['username', 'comment', 'sentiment_score']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer. writeheader()
            for row in data:
                writer.writerow(row)
        
        # Добавление метаданных в отдельный файл (опционально)
        if video_url:
            metadata_filename = filename.replace('.csv', '_metadata. txt')
            with open(metadata_filename, 'w', encoding='utf-8') as f:
                f.write(f"Video URL: {video_url}\n")
                f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Comments: {len(data)}\n")