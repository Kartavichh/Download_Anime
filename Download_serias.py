import requests
import os
import re
from urllib.parse import urlparse
from tqdm import tqdm
import subprocess
import tempfile

def download_anime_series(base_url, output_filename):
    # Создаем временную папку для хранения сегментов
    temp_dir = tempfile.mkdtemp()
    segments = []
    # Определяем шаблон URL для сегментов
    segment_pattern = re.sub(r'seg-\d+', 'seg-{}', base_url)

    # Заголовки для запросов
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 YaBrowser/25.6.0.0 Safari/537.36',
        'Referer': 'https://kodik.info/',
        'Origin': 'https://kodik.info',
        'Accept': '*/*',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'DNT': '1',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'cross-site',
    }

    print("Поиск количества сегментов...")

    # Пытаемся определить количество сегментов

    max_segments = 1000


    # Скачиваем все сегменты
    for i in tqdm(range(1, max_segments + 1), desc="Загрузка сегментов"):
        segment_url = segment_pattern.format(i)
        response = requests.get(segment_url, headers=headers, stream=True)

        if response.status_code == 200:
            segment_path = os.path.join(temp_dir, f'segment_{i:04d}.ts')
            with open(segment_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            segments.append(segment_path)
        else:
            print(f"Ошибка при загрузке сегмента {i}: {response.status_code}")
            break

    print("Все сегменты загружены. Объединяем...")

    # Создаем файл-список для ffmpeg
    list_file = os.path.join(temp_dir, 'file_list.txt')
    with open(list_file, 'w') as f:
        for segment in segments:
            f.write(f"file '{segment}'\n")

    # Используем ffmpeg для объединения
    try:
        subprocess.run([
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-c', 'copy',
            '-y',  # Перезаписать выходной файл, если существует
            output_filename
        ], check=True)
        print(f"Видео успешно сохранено как {output_filename}")
    except subprocess.CalledProcessError as e:
        print(f"Ошибка при объединении сегментов: {e}")
    except FileNotFoundError:
        print("Ошибка: ffmpeg не установлен. Установите ffmpeg и добавьте его в PATH.")

    # Удаляем временные файлы
    for segment in segments:
        try:
            os.remove(segment)
        except:
            pass
    try:
        os.remove(list_file)
    except:
        pass
    try:
        os.rmdir(temp_dir)
    except:
        pass

if __name__ == "__main__":
    # Пример использования:
    # Замените base_url на URL первого сегмента, который вы нашли
    base_url = "https://milanium.cloud.kodik-storage.com/useruploads/d483067c-9b94-4f36-9cb8-b452f2c0e6ad/2598f305411356a845425c04e09a9d59:2025081301/720.mp4:hls:seg-1-v1-a1.ts"

    # Имя выходного файла
    output_filename = "anime_episode2.mp4"

    download_anime_series(base_url, output_filename)