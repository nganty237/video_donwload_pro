import urllib.request
import zipfile
import os
import shutil

def download_ffmpeg():
    url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
    zip_path = "ffmpeg.zip"
    bin_dir = "ffmpeg_bin"

    print("Downloading FFmpeg...")
    urllib.request.urlretrieve(url, zip_path)
    print("Download complete. Extracting...")

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        for file in zip_ref.namelist():
            if file.endswith('ffmpeg.exe') or file.endswith('ffprobe.exe'):
                filename = os.path.basename(file)
                source = zip_ref.open(file)
                os.makedirs(bin_dir, exist_ok=True)
                target = open(os.path.join(bin_dir, filename), "wb")
                with source, target:
                    shutil.copyfileobj(source, target)
                print(f"Extracted {filename} to {bin_dir}")

    print("Cleaning up...")
    os.remove(zip_path)
    print("Done! FFmpeg is ready.")

if __name__ == "__main__":
    download_ffmpeg()
