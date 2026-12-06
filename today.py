"""
Generates light_mode.svg / dark_mode.svg: a neofetch-style terminal card
with live GitHub stats. Run by .github/workflows/build.yml.

Env:
  USER_NAME     GitHub login (defaults to Adithya-1987)
  ACCESS_TOKEN  PAT (classic, scope: repo) for private-repo line counts.
                Falls back to GITHUB_TOKEN -> public repos only.
"""
import datetime
import os
import sys
import time

import requests

USER_NAME = os.environ.get("USER_NAME", "Adithya-1987")
TOKEN = os.environ.get("ACCESS_TOKEN") or os.environ["GITHUB_TOKEN"]
HEADERS = {"authorization": "token " + TOKEN}
API = "https://api.github.com"

# ---------------------------------------------------------------- static bio
# Edit these freely. Everything else is fetched live.
BIO = [
    ("OS", "Windows 11, Ubuntu, Android"),
    ("Uptime", None),  # filled with GitHub account age
    ("Host", "Student & Builder"),
    ("Kernel", "Full-Stack | Mobile | AI/ML Engineer"),
    ("IDE", "VS Code, Cursor, Android Studio"),
    None,
    ("Languages.Programming", "Python, TypeScript, JavaScript, Java, C"),
    ("Languages.Computer", "HTML, CSS, SQL, YAML, Markdown"),
    ("Languages.Real", "English"),
    None,
    ("Currently", "AI agents & full-stack products"),
    ("Hobbies.Software", "Game dev (Unity, Godot), UI design"),
    ("Hobbies.Hardware", "Arduino & Raspberry Pi tinkering"),
]
CONTACT = [
    ("Email", "gugulothadithyajadhav@gmail.com"),
    ("LinkedIn", "adithyajadhav"),
    ("Instagram", "innocent__jadhav_1907"),
]

ASCII_ART = """

            @@88888@@@@@@@@@@@@@@
           @8088888@@80@@@@@@@@@@@@@@@@@
          @08@@@@@@@800880@@@@@@@@@@@@@@@@
          @@@@@80880G0@@@@@@@@@@@@88@08@@@@
          @@88@@808GG@@@8008@@@@@@@88@@@@@@@
          @@@@8088@@@@@@0G0@@@@@@@@@08@80G8@@@
          8880LC8@888@@@0@88@88@@@@8G@@0CG88@@@@@
           @@@8@88C1;;i1ifCCGLC08@8GG@GG8@@@@@@@@
            88@@@Cfi:,,....:tCGGGGCG@8G8@@@@0000@
             @@@0t;:,,,,,,..,1CCCC088000@@@@088G8
               @Gfi;,.........:;;f@@@@80@88@@@@8@
              8@GCLii:,;;ii;::;:::f08@@@8@@@@@@@@
            0888tf1:t1;;1fL;;;:,:tCf8@@@@@88@@@@
             8@C;;;fi,1:,;i,:;;;;11L80G8@@808@@
              8L;:i1..;;,.,,.,:.,:;GL:.:C@@@@
               f::;i:,,:;:,,,:.,:;1L;::f@@@@
               L;tt1::,,,,,,...,:1Ct::f@@8@@
               0;1ti;:;;;i;...,:iLC000@@@88
                f1i;:,,,,,:..,,:1L8   @@@@
                0t;:,........,;tC0@
               0Cf1::,,,,:;1fLCG0GG8
              G0i;tt1tttfffffffLLG00
            @GGL,:;;;;::::::;ttttC80G8
     @    88GG0L,::;::,..,:;ttiiiC0GGG08
08880800800GGGGGf,,:,,..,,;11;;;i00GGG0008@
CGG00000G80GGGGLCL;.,...,:iiii;;C0GGGGGG0008
G00GGGGG00GGCGCLCCCi,,,,:;;;;;;LGCGCCGGGG0008
0G80GLC00GGGCLfGCCCC1:::;;;;;;LGCCCCCG00000008
C0880G88GGGGGCG0CtLLCi:;;;;i;tGCGGLCG00000GGGG
G880G08GGGGGGGGCCLLLfL:::;;:1GG000CC00000GGGGG@
G80080CCGCCCCCCLLLLCLCt,,,,;LG000GGG0000GGGCCGG
fCCGC11fLLLfffLLfffLLfL;.,:LCCGGGGGGGGGGGGGCCGf
,.,;i1tt11111ttffttfLfff,.1LCCCGCCCCGGGGGCCCCCLC
,,:t1ii1t1iiiii1tt1tLftt;:fLCCCLLLCCCCCCCCCLCGGC
.,:i,.:,itt1iiii1111fLti11tff11fLLCCCCCLLCLLCGGC
.,,..,i:,i1iiiiiiiii1fttt1t1i1fffLLLLLLLLLffLGCG
,,,::1ti;iiii;;iiii111ft1tt1tf1tfffLLLLLfLftCGCG
,,,.:;:1ftffffttttffLftLfLCLL1111ttffLLffft1GGCG
..,,,..iGCCLLLfffffffffCLftt1iiiii1ttfffff1f0GL0
...,,.,1t1111ttfffftt1itLLfff11iiii1tttttttGGLLG
""".strip("\n").split("\n")

THEMES = {
    "dark_mode.svg": dict(bg="#0d1117", border="#1f2733", text="#e6edf3",
                          key="#d4a373", value="#9ecbff", dots="#4a5568",
                          art="#3a506b", add="#3fb950", dele="#f85149"),
    "light_mode.svg": dict(bg="#f6f1e7", border="#e0d6c4", text="#1c2541",
                           key="#a9622a", value="#1f4e79", dots="#b9ae99",
                           art="#8d9db6", add="#1a7f37", dele="#cf222e"),
}

WIDTH, HEIGHT, LINE_W = 1040, 530, 60


# ----------------------------------------------------------------- fetching
def graphql(query, variables=None):
    r = requests.post("https://api.github.com/graphql",
                      json={"query": query, "variables": variables or {}},
                      headers=HEADERS, timeout=30)
    r.raise_for_status()
    data = r.json()
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]


def account_age(created_at):
    born = datetime.datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ")
    now = datetime.datetime.utcnow()
    years = now.year - born.year
    months = now.month - born.month
    days = now.day - born.day
    if days < 0:
        months -= 1
        prev = (now.replace(day=1) - datetime.timedelta(days=1)).day
        days += prev
    if months < 0:
        years -= 1
        months += 12
    plural = lambda n: "" if n == 1 else "s"
    cake = " (cake day)" if months == 0 and days == 0 else ""
    return f"{years} year{plural(years)}, {months} month{plural(months)}, {days} day{plural(days)}{cake}"


def profile():
    d = graphql("""
    query($login:String!){ user(login:$login){
        createdAt followers{totalCount}
        repositories(first:100, ownerAffiliations:OWNER, isFork:false){
            totalCount nodes{ name owner{login} stargazerCount isPrivate } }
        repositoriesContributedTo(first:1, includeUserRepositories:false,
            contributionTypes:[COMMIT,PULL_REQUEST,REPOSITORY]){ totalCount }
    }}""", {"login": USER_NAME})["user"]
    repos = d["repositories"]["nodes"]
    return dict(
        created=d["createdAt"],
        followers=d["followers"]["totalCount"],
        repos=d["repositories"]["totalCount"],
        contributed=d["repositoriesContributedTo"]["totalCount"],
        stars=sum(r["stargazerCount"] for r in repos),
        repo_names=[(r["owner"]["login"], r["name"]) for r in repos],
    )


def all_time_commits(created_at):
    """contributionsCollection caps at one year per call, so walk year by year."""
    start = datetime.datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ")
    now = datetime.datetime.utcnow()
    total = 0
    cursor = start
    while cursor < now:
        end = min(cursor + datetime.timedelta(days=365), now)
        d = graphql("""
        query($login:String!,$from:DateTime!,$to:DateTime!){
          user(login:$login){ contributionsCollection(from:$from,to:$to){
            totalCommitContributions restrictedContributionsCount }}}""",
                    {"login": USER_NAME,
                     "from": cursor.strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "to": end.strftime("%Y-%m-%dT%H:%M:%SZ")})
        c = d["user"]["contributionsCollection"]
        total += c["totalCommitContributions"] + c["restrictedContributionsCount"]
        cursor = end
    return total


def lines_of_code(repo_names):
    """Sum this user's additions/deletions across their own repos.

    ponytail: uses the REST contributor-stats endpoint instead of walking every
    commit tree. Cheap and good enough; swap to a cached commit walk only if
    GitHub's weekly aggregation ever proves too coarse.
    """
    add = dele = 0
    for owner, name in repo_names:
        url = f"{API}/repos/{owner}/{name}/stats/contributors"
        for _ in range(4):  # 202 = GitHub is still computing; back off and retry
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 202:
                time.sleep(3)
                continue
            break
        if r.status_code != 200 or not r.text.strip():
            print(f"  skip {owner}/{name} ({r.status_code})", file=sys.stderr)
            continue
        for c in r.json() or []:
            if (c.get("author") or {}).get("login", "").lower() != USER_NAME.lower():
                continue
            add += sum(w["a"] for w in c["weeks"])
            dele += sum(w["d"] for w in c["weeks"])
    return add, dele


# ------------------------------------------------------------------ drawing
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def row(y, key, value):
    """'. key: ....... value' padded with dots to a fixed width."""
    pad = LINE_W - len(key) - 2 - len(value)
    dots = " " + "." * max(pad - 2, 1) + " " if pad > 2 else " "
    keyed = '<tspan class="text">.</tspan>'.join(
        f'<tspan class="key">{esc(part)}</tspan>' for part in key.split("."))
    return (f'<tspan x="390" y="{y}"><tspan class="dots">. </tspan>{keyed}'
            f'<tspan class="text">:</tspan><tspan class="dots">{dots}</tspan>'
            f'<tspan class="value">{esc(value)}</tspan></tspan>')


def rule(y, label):
    dashes = "-" * max(LINE_W - len(label) - 3, 1)
    return (f'<tspan x="390" y="{y}"><tspan class="text">- {esc(label)} -'
            f'{dashes}</tspan></tspan>')


def build(theme_file, stats):
    t = THEMES[theme_file]
    y = 30
    out = [f'<tspan x="390" y="{y}"><tspan class="key">{USER_NAME.lower()}</tspan>'
           f'<tspan class="text">@github </tspan>'
           f'<tspan class="text">{"-" * (LINE_W - len(USER_NAME) - 8)}</tspan></tspan>']
    for item in BIO:
        y += 20
        if item is None:
            out.append(f'<tspan x="390" y="{y}"><tspan class="dots">.</tspan></tspan>')
            continue
        k, v = item
        out.append(row(y, k, stats["age"] if v is None else v))
    y += 20
    out.append(rule(y, "Contact"))
    for k, v in CONTACT:
        y += 20
        out.append(row(y, k, v))
    y += 20
    out.append(rule(y, "GitHub Stats"))

    y += 20
    out.append(row(y, "Repos", f'{stats["repos"]:,}  (contributed to {stats["contributed"]:,})'))
    y += 20
    out.append(row(y, "Commits", f'{stats["commits"]:,}      (followers {stats["followers"]:,})'))
    y += 20
    loc = f'{stats["add"] - stats["dele"]:,}'
    pad = LINE_W - len("Lines of Code") - 2 - len(loc) - 26
    out.append(
        f'<tspan x="390" y="{y}"><tspan class="dots">. </tspan>'
        f'<tspan class="key">Lines of Code</tspan><tspan class="text">:</tspan>'
        f'<tspan class="dots"> {"." * max(pad, 1)} </tspan>'
        f'<tspan class="value">{loc}</tspan><tspan class="text">  ( </tspan>'
        f'<tspan class="add">{stats["add"]:,}++</tspan><tspan class="text">, </tspan>'
        f'<tspan class="del">{stats["dele"]:,}--</tspan><tspan class="text"> )</tspan></tspan>')

    art = "".join(f'<tspan x="15" y="{26 + i * 12}">{esc(l)}</tspan>'
                  for i, l in enumerate(ASCII_ART))

    return f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}px" height="{HEIGHT}px"
     font-family="ConsolasFallback,Consolas,'JetBrains Mono',monospace" font-size="16px">
<style>
@font-face {{ src: local('Consolas'), local('Consolas Bold');
  font-family: 'ConsolasFallback'; font-display: swap; size-adjust: 109%; }}
.key {{ fill: {t['key']}; }}
.value {{ fill: {t['value']}; }}
.dots {{ fill: {t['dots']}; }}
.text {{ fill: {t['text']}; }}
.art {{ fill: {t['art']}; }}
.add {{ fill: {t['add']}; }}
.del {{ fill: {t['dele']}; }}
text, tspan {{ white-space: pre; }}
</style>
<rect width="{WIDTH}px" height="{HEIGHT}px" fill="{t['bg']}" rx="16"/>
<rect x="0.5" y="0.5" width="{WIDTH - 1}px" height="{HEIGHT - 1}px" fill="none"
      stroke="{t['border']}" rx="16"/>
<text class="art" font-size="11px">{art}</text>
<text class="text">{"".join(out)}</text>
</svg>
"""


def main():
    print("fetching profile...")
    p = profile()
    print("counting commits...")
    commits = all_time_commits(p["created"])
    print(f"counting lines across {len(p['repo_names'])} repos...")
    add, dele = lines_of_code(p["repo_names"])
    stats = dict(age=account_age(p["created"]), repos=p["repos"],
                 contributed=p["contributed"], stars=p["stars"],
                 followers=p["followers"], commits=commits, add=add, dele=dele)
    print(stats)
    for name in THEMES:
        with open(name, "w", encoding="utf-8") as f:
            f.write(build(name, stats))
        print("wrote", name)


if __name__ == "__main__":
    main()
