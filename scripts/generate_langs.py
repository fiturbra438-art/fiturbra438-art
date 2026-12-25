import html
import json
import os
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "fiturbra438-art")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
TOP_N = 5
OTHERS_LABEL = "Others"  # Bisa diganti jadi "Another" atau "Dan Lainnya"
EXCLUDE_LANGS = {"jupyter notebook"}

LANG_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "C++": "#F34B7D",
    "C": "#555555",
    "C#": "#178600",
    "Java": "#B07219",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Vue": "#41B883",
    "Rust": "#DEA584",
    "Dart": "#00B4AB",
    "Kotlin": "#A97BFF",
    "PHP": "#4F5D95",
    "Go": "#00ADD8",
    "Shell": "#89E051",
    "SQL": "#E38C00",
    "Arduino": "#00979D",
    "Blade": "#F7523F",
    "SCSS": "#C6538C",
}


def api_get(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "top-langs-svg-generator",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_language_totals():
    totals = {}
    page = 1
    while True:
        url = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&page={page}"
        repos = api_get(url)
        if not repos:
            break
        for repo in repos:
            if repo.get("fork"):
                continue
            langs = api_get(repo["languages_url"])
            for lang, byte_count in langs.items():
                if lang.lower() in EXCLUDE_LANGS:
                    continue
                totals[lang] = totals.get(lang, 0) + byte_count
        if len(repos) < 100:
            break
        page += 1
    return totals


def build_svg(items, dark=True):
    width = 850
    pad_x = 28
    bar_max_w = width - (pad_x * 2)
    row_h = 44
    start_y = 66
    height = start_y + len(items) * row_h + 18

    if dark:
        bg, border, title_c, text_c, sub_c, track_c, others_c = (
            "#1A1B27", "#6A5ACD", "#6A5ACD", "#C0CAF5", "#A9B1D6", "#292E42", "#8B8FA3"
        )
    else:
        bg, border, title_c, text_c, sub_c, track_c, others_c = (
            "#FFFFFF", "#6A5ACD", "#6A5ACD", "#24292F", "#57606A", "#EAECEF", "#8B949E"
        )

    clip_defs = []
    rows = []

    for i, (name, pct) in enumerate(items):
        y = start_y + i * row_h
        color = others_c if name == OTHERS_LABEL else LANG_COLORS.get(name, "#6A5ACD")
        bar_w = max(6.0, round((pct / 100.0) * bar_max_w, 2))
        delay = round(0.12 * i, 2)
        safe_name = html.escape(name)

        clip_defs.append(
            f'<clipPath id="clip-{i}">'
            f'<rect x="{pad_x}" y="{y + 12}" width="{bar_w}" height="10" rx="5" />'
            f"</clipPath>"
        )

        rows.append(f"""
  <g class="row" style="animation-delay: {delay}s;">
    <circle cx="{pad_x + 5}" cy="{y - 1}" r="5" fill="{color}" />
    <text x="{pad_x + 18}" y="{y + 3}" class="lang-name">{safe_name}</text>
    <text x="{width - pad_x}" y="{y + 3}" text-anchor="end" class="lang-pct">{pct:.2f}%</text>
    <rect x="{pad_x}" y="{y + 12}" width="{bar_max_w}" height="10" rx="5" fill="{track_c}" />
    <g class="bar-grow" style="animation-delay: {delay + 0.1}s;">
      <rect x="{pad_x}" y="{y + 12}" width="{bar_w}" height="10" rx="5" fill="{color}" />
      <rect x="{pad_x}" y="{y + 12}" width="{bar_max_w}" height="10" fill="url(#shimmer-grad)" clip-path="url(#clip-{i})" class="shimmer" style="animation-delay: {delay + 1.2}s;" />
    </g>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Most Used Languages">
  <defs>
    <linearGradient id="shimmer-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0" />
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.35" />
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0" />
    </linearGradient>
    {"".join(clip_defs)}
  </defs>
  <style>
    .title {{ font: 600 18px 'Segoe UI', Ubuntu, Sans-Serif; fill: {title_c}; }}
    .lang-name {{ font: 600 13px 'Segoe UI', Ubuntu, Sans-Serif; fill: {text_c}; }}
    .lang-pct {{ font: 500 13px 'Segoe UI', Ubuntu, Sans-Serif; fill: {sub_c}; }}
    .row {{ opacity: 0; animation: fadeIn 0.5s ease-out forwards; }}
    .bar-grow {{ transform-box: fill-box; transform-origin: left center; transform: scaleX(0); animation: growBar 0.9s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
    .shimmer {{ transform: translateX(-100%); animation: sweep 3.2s ease-in-out infinite; }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes growBar {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
    @keyframes sweep {{ 0% {{ transform: translateX(-100%); }} 45%, 100% {{ transform: translateX(120%); }} }}
  </style>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="10" fill="{bg}" stroke="{border}" stroke-width="1.5" />
  <text x="{pad_x}" y="36" class="title">Most Used Languages</text>
  {"".join(rows)}
</svg>
"""


def main():
    totals = fetch_language_totals()
    sorted_langs = sorted(totals.items(), key=lambda x: x[1], reverse=True)
    grand_total = sum(v for _, v in sorted_langs) or 1

    top_items = [(name, (val / grand_total) * 100) for name, val in sorted_langs[:TOP_N]]
    rest_total = sum(val for _, val in sorted_langs[TOP_N:])
    if rest_total > 0:
        top_items.append((OTHERS_LABEL, (rest_total / grand_total) * 100))

    os.makedirs("assets", exist_ok=True)
    with open("assets/top-langs-dark.svg", "w", encoding="utf-8") as f:
        f.write(build_svg(top_items, dark=True))
    with open("assets/top-langs-light.svg", "w", encoding="utf-8") as f:
        f.write(build_svg(top_items, dark=False))


if __name__ == "__main__":
    main()
