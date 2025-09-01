import requests
import os
import re
from urllib.parse import urlparse
from tqdm import tqdm
import subprocess
import tempfile

def download_episode(base_url, output_filename):
    temp_dir = tempfile.mkdtemp()
    segments = []
    segment_pattern = re.sub(r'seg-\d+', 'seg-{}', base_url)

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

    print(f"\nЗагрузка серии: {output_filename}")

    # Скачиваем сегменты (максимум 1000, но прерываем при ошибке)
    for i in tqdm(range(1, 1001), desc="Скачивание сегментов"):
        segment_url = segment_pattern.format(i)
        try:
            response = requests.get(segment_url, headers=headers, stream=True, timeout=10)
            if response.status_code == 200:
                segment_path = os.path.join(temp_dir, f'segment_{i:04d}.ts')
                with open(segment_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                segments.append(segment_path)
            else:
                print(f"Сегмент {i} недоступен (код {response.status_code}). Прерывание.")
                break
        except Exception as e:
            print(f"Ошибка при загрузке сегмента {i}: {str(e)}")
            break

    if not segments:
        print("Не удалось скачать ни одного сегмента. Пропуск.")
        return

    # Объединяем через FFmpeg
    list_file = os.path.join(temp_dir, 'file_list.txt')
    with open(list_file, 'w') as f:
        for segment in segments:
            f.write(f"file '{segment}'\n")

    try:
        subprocess.run([
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-c', 'copy',
            '-y',
            output_filename
        ], check=True)
        print(f"Успешно: {output_filename}")
    except subprocess.CalledProcessError as e:
        print(f"Ошибка FFmpeg: {e}")
    finally:
        # Очистка временных файлов
        for segment in segments:
            try:
                os.remove(segment)
            except:
                pass
        try:
            os.remove(list_file)
            os.rmdir(temp_dir)
        except:
            pass

def download_season(episode_urls, season_name="Фрирен_Сезон_1"):
    for idx, url in enumerate(episode_urls, start=1):
        output_name = f"{season_name}_Серия_{idx+18 }.mp4"
        download_episode(url, output_name)

if __name__ == "__main__":
    # Вариант 1: Чтение URL из файла urls.txt
    if os.path.exists("urls.txt"):
        with open("urls.txt", "r") as f:
            urls = [line.strip() for line in f if line.strip()]
    else:
        # Вариант 2: Ручной ввод URL (пример для 3 серий)
        urls = [
            "0",
            "1"
        ]
        print("Файл urls.txt не найден. Используются тестовые URL.")

    download_season(urls)