"""Script pour telecharger ffmpeg dans ffmpeg_bin/"""
import urllib.request
import zipfile
import os
import shutil

FFMPEG_URL = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
DEST_DIR = os.path.join(os.path.dirname(__file__), "ffmpeg_bin")

def main():
    os.makedirs(DEST_DIR, exist_ok=True)
    
    # Check if already exists
    if os.path.exists(os.path.join(DEST_DIR, "ffmpeg.exe")):
        print("ffmpeg.exe already exists in ffmpeg_bin/")
        return
    
    zip_path = os.path.join(DEST_DIR, "ffmpeg.zip")
    print(f"Downloading ffmpeg from {FFMPEG_URL}...")
    urllib.request.urlretrieve(FFMPEG_URL, zip_path)
    print("Download complete. Extracting...")
    
    with zipfile.ZipFile(zip_path, 'r') as zf:
        zf.extractall(DEST_DIR)
    
    # Move binaries from nested folder to ffmpeg_bin root
    for root, dirs, files in os.walk(DEST_DIR):
        for f in files:
            if f in ('ffmpeg.exe', 'ffprobe.exe', 'ffplay.exe'):
                src = os.path.join(root, f)
                dst = os.path.join(DEST_DIR, f)
                if src != dst:
                    shutil.move(src, dst)
                    print(f"Moved {f} to ffmpeg_bin/")
    
    # Clean up
    os.remove(zip_path)
    # Remove nested extracted folder
    for item in os.listdir(DEST_DIR):
        item_path = os.path.join(DEST_DIR, item)
        if os.path.isdir(item_path):
            shutil.rmtree(item_path)
            print(f"Cleaned up {item}")
    
    print("Done! ffmpeg is ready in ffmpeg_bin/")

if __name__ == "__main__":
    main()
