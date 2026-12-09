from pathlib import Path
import threading
import time
import webbrowser
from urllib.request import urlopen
import uvicorn


def open_pages():
    for _ in range(120):
        try:
            with urlopen("http://127.0.0.1:8104/api/health", timeout=1) as r:
                if b"documents" in r.read():
                    webbrowser.open(
                        (Path(__file__).parent / "learning/explorer.html")
                        .resolve()
                        .as_uri()
                    )
                    webbrowser.open("http://127.0.0.1:8104/")
                    return
        except OSError:
            pass
        time.sleep(1)


if __name__ == "__main__":
    threading.Thread(target=open_pages, daemon=True).start()
    uvicorn.run("main:app", host="127.0.0.1", port=8104)
