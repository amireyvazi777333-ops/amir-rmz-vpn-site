
import os
import json
import base64
import urllib.request
from urllib.parse import urlparse

FEEDS = os.environ.get("CONFIG_FEEDS", "").splitlines()

ALLOWED = ("vless://", "vmess://", "trojan://", "ss://")

def get_configs():
    results = []
    seen = set()

    for feed in FEEDS:
        feed = feed.strip()

        if not feed.startswith("https://"):
            continue

        try:
            request = urllib.request.Request(
                feed,
                headers={"User-Agent": "AMIR-RMZ-VPN/1.0"}
            )

            with urllib.request.urlopen(request, timeout=20) as response:
                raw = response.read(2_000_000).decode("utf-8", "ignore")

            lines = raw.splitlines()

            if len(lines) == 1 and not any(
                raw.strip().lower().startswith(p) for p in ALLOWED
            ):
                try:
                    decoded = base64.b64decode(
                        raw.strip() + "=" * (-len(raw.strip()) % 4)
                    ).decode("utf-8", "ignore")
                    lines = decoded.splitlines()
                except Exception:
                    pass

            for line in lines:
                config = line.strip()

                if not config.lower().startswith(ALLOWED):
                    continue

                if config in seen:
                    continue

                seen.add(config)
                protocol = config.split(":", 1)[0].upper()

                results.append({
                    "name": f"{protocol} - {len(results) + 1}",
                    "type": protocol,
                    "config": config
                })

        except Exception as error:
            print("Feed failed:", type(error).__name__)

    return results


configs = get_configs()

if not FEEDS:
    raise RuntimeError("CONFIG_FEEDS is not configured")

if not configs:
    raise RuntimeError("No valid configurations found")

with open("configs.json", "w", encoding="utf-8") as file:
    json.dump(configs, file, ensure_ascii=False, indent=2)

print("Updated configurations:", len(configs))
