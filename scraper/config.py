# eSoccer Scraper — Sources config

SOURCES = {
    "esoccerbet": {
        "name": "EsoccerBet",
        "url": "https://esoccerbet.org/app/",
        "enabled": True,
    },
    "h2hggl": {
        "name": "H2H GGL",
        "url": "https://h2hggl.com/en/esoccer",
        "enabled": True,
    },
}

# User-Agent to avoid blocks
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    )
}

OUTPUT_DIR = "output"
