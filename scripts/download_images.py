import os
import requests

out = os.path.join(os.path.dirname(__file__), '..', 'static', 'img')
os.makedirs(out, exist_ok=True)

def dl(url, path):
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    with open(path, 'wb') as f:
        f.write(r.content)
    print("Saved", path)

# hero + 6 cards
dl("https://source.unsplash.com/800x800/?video-games,retro&sig=1", os.path.join(out, "hero.jpg"))
for i in range(1,7):
    dl(f"https://source.unsplash.com/600x400/?video-game,controller&sig={i}", os.path.join(out, f"game{i}.jpg"))
print("Descarga completada.")