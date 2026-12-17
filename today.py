import calendar
import datetime
import html
import os
import urllib.request
import json

USER_NAME = os.environ.get("USER_NAME", "a-abdulazeez")
ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN", "")
BIRTHDAY = datetime.date(2003, 4, 9)

ASCII_ART = [
    "                  =*#%@@%#*-                  ",
    "               :*%@%%%#####%#+:               ",
    "              =@@%%###*++=++*#%:              ",
    "              %@%%#**+=-::-=++#*              ",
    "              #%%#*+=---:::-=+**              ",
    "              #%%#*##*=--+*=-+*+              ",
    "             +%%%%%*%%+:-*##**+*=             ",
    "             +%#*+++*#+:::::::=*-             ",
    "             :#%#+=+#*+:--  :-++              ",
    "               *%#**##+=--::=++               ",
    "               :%%##%*++=++=+*:               ",
    "                #@%%%#*+++++*+                ",
    "               =%@@@%#*===*%##:               ",
    "            :-+#@@@@@@@%%@@@*%*:              ",
    "        :=+*##**%@@@@@@@@@#+*%=-=+--:         ",
    "  .:-=+*****#****#@@%%%#**+*%+---+-====--:    ",
    "-=++++=+++++*+++*++#%####*##=----==-=======--:",
    "+=========++*+=+**%%%#**#*#%%+------====-====-",
    "++=====+===+++++++++++#*+=***#*+=---===-====--",
    "++*====+=-======-====*+--==-----=----=--===-==",
    "++#+-==++-======-====#---=-----------=--======",
]


def get_uptime(birthday: datetime.date) -> str:
    today = datetime.date.today()
    years = today.year - birthday.year
    months = today.month - birthday.month
    days = today.day - birthday.day
    if days < 0:
        months -= 1
        prev_month = today.month - 1 or 12
        prev_year = today.year if today.month > 1 else today.year - 1
        days += calendar.monthrange(prev_year, prev_month)[1]
    if months < 0:
        years -= 1
        months += 12
    return f"{years} years, {months} months, {days} days"


def graphql_query(query: str, variables: dict) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": USER_NAME,
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_stats() -> dict:
    if not ACCESS_TOKEN:
        return {
            "repos": 0,
            "contributed": 0,
            "stars": 0,
            "commits": 0,
            "followers": 0,
            "loc_add": 0,
            "loc_del": 0,
            "loc_total": 0,
        }

    query = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          totalCount
          nodes {
            stargazerCount
            defaultBranchRef {
              target {
                ... on Commit {
                  history(first: 0) {
                    totalCount
                  }
                }
              }
            }
          }
        }
        repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) {
          totalCount
        }
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
        }
      }
    }
    """
    data = graphql_query(query, {"login": USER_NAME})["data"]["user"]
    repos = data["repositories"]["totalCount"]
    contributed = data["repositoriesContributedTo"]["totalCount"]
    stars = sum(n["stargazerCount"] for n in data["repositories"]["nodes"])
    commits = (
        data["contributionsCollection"]["totalCommitContributions"]
        + data["contributionsCollection"]["restrictedContributionsCount"]
    )
    followers = data["followers"]["totalCount"]
    return {
        "repos": repos,
        "contributed": contributed,
        "stars": stars,
        "commits": commits,
        "followers": followers,
        "loc_add": 0,
        "loc_del": 0,
        "loc_total": 0,
    }


def dot_line(label: str, value: str, width: int = 58) -> tuple[str, str]:
    dots_count = max(2, width - len(label) - len(value) - 2)
    return f" {'.' * dots_count} ", value


def render_svg(stats: dict, theme: str = "dark") -> str:
    if theme == "dark":
        bg = "#161b22"
        text = "#c9d1d9"
        key_color = "#ffa657"
        val_color = "#a5d6ff"
        muted = "#8b949e"
        ascii_color = "#c9d1d9"
        add_color = "#3fb950"
        del_color = "#f85149"
    else:
        bg = "#ffffff"
        text = "#24292f"
        key_color = "#953800"
        val_color = "#0a3069"
        muted = "#57606a"
        ascii_color = "#24292f"
        add_color = "#1a7f37"
        del_color = "#cf222e"

    uptime = get_uptime(BIRTHDAY)

    info_rows = [
        ("header", f"{USER_NAME}@github", ""),
        ("kv", "OS", "macOS"),
        ("kv", "Uptime", uptime),
        ("kv", "Languages.Programming", "Java, Python, JavaScript, Rust"),
        ("kv", "Languages.Real", "English, Hausa, Yoruba"),
        ("kv", "Hobbies.Gaming", "FC 27, Roblox, RDR2"),
        ("blank", "", ""),
        ("section", "Contact", ""),
        ("kv", "Website", "abdulazeez.tech"),
        ("kv", "Email", "adebex999@gmail.com"),
        ("kv", "GitHub", USER_NAME),
        ("blank", "", ""),
        ("section", "GitHub Stats", ""),
        ("stats1", f"Repos: {stats['repos']} (Contributed: {stats['contributed']})", f"Stars: {stats['stars']}"),
        ("stats2", f"Commits: {stats['commits']}", f"Followers: {stats['followers']}"),
    ]

    ascii_tspans = []
    for i, line in enumerate(ASCII_ART):
        y = 38 + i * 20
        escaped = html.escape(line)
        ascii_tspans.append(f'<tspan x="24" y="{y}">{escaped}</tspan>')

    info_tspans = []
    x_info = 390
    for i, row in enumerate(info_rows):
        y = 38 + i * 20
        kind, a, b = row
        if kind == "header":
            dashes = "-" * max(5, 58 - len(a) - 1)
            info_tspans.append(
                f'<tspan x="{x_info}" y="{y}" fill="{val_color}" font-weight="bold">{html.escape(a)}</tspan>'
                f'<tspan fill="{muted}"> {dashes}</tspan>'
            )
        elif kind == "section":
            dashes = "-" * max(5, 58 - len(a) - 3)
            info_tspans.append(
                f'<tspan x="{x_info}" y="{y}" fill="{muted}">- </tspan>'
                f'<tspan fill="{text}" font-weight="bold">{html.escape(a)}</tspan>'
                f'<tspan fill="{muted}"> {dashes}</tspan>'
            )
        elif kind == "kv":
            dots, val = dot_line(a + ":", b, 58)
            info_tspans.append(
                f'<tspan x="{x_info}" y="{y}" fill="{key_color}">{html.escape(a)}:</tspan>'
                f'<tspan fill="{muted}">{dots}</tspan>'
                f'<tspan fill="{val_color}">{html.escape(val)}</tspan>'
            )
        elif kind == "stats1":
            info_tspans.append(
                f'<tspan x="{x_info}" y="{y}" fill="{key_color}">Repos:</tspan>'
                f'<tspan fill="{val_color}"> {stats["repos"]}</tspan>'
                f'<tspan fill="{muted}"> (Contributed: {stats["contributed"]}) | </tspan>'
                f'<tspan fill="{key_color}">Stars:</tspan>'
                f'<tspan fill="{val_color}"> {stats["stars"]}</tspan>'
            )
        elif kind == "stats2":
            info_tspans.append(
                f'<tspan x="{x_info}" y="{y}" fill="{key_color}">Commits:</tspan>'
                f'<tspan fill="{val_color}"> {stats["commits"]}</tspan>'
                f'<tspan fill="{muted}"> | </tspan>'
                f'<tspan fill="{key_color}">Followers:</tspan>'
                f'<tspan fill="{val_color}"> {stats["followers"]}</tspan>'
            )

    height = max(38 + len(ASCII_ART) * 20, 38 + len(info_rows) * 20) + 20

    return f"""<svg xmlns="http://www.w3.org/2000/svg" font-family="Consolas, 'Liberation Mono', Menlo, Courier, monospace" width="960" height="{height}" font-size="14px">
  <rect width="960" height="{height}" fill="{bg}" rx="8" ry="8"/>
  <text x="24" y="38" fill="{ascii_color}" xml:space="preserve">
    {"".join(ascii_tspans)}
  </text>
  <text x="{x_info}" y="38" fill="{text}" xml:space="preserve">
    {"".join(info_tspans)}
  </text>
</svg>
"""


if __name__ == "__main__":
    stats = fetch_github_stats()
    with open("dark_mode.svg", "w", encoding="utf-8") as f:
        f.write(render_svg(stats, "dark"))
    with open("light_mode.svg", "w", encoding="utf-8") as f:
        f.write(render_svg(stats, "light"))
    print("Generated dark_mode.svg and light_mode.svg")
