import time
from fastembed import TextEmbedding

def download_model():
    print("Starting download...")
    for i in range(10):
        try:
            model = TextEmbedding()
            print("Successfully initialized and downloaded model!")
            return True
        except Exception as e:
            print(f"Attempt {i+1} failed: {e}")
            time.sleep(2)
    return False

if __name__ == "__main__":
    download_model()
