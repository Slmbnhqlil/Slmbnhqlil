import datetime
import json
import os
import urllib.request
from html import escape

KULLANICI = os.environ.get("GH_KULLANICI", "Slmbnhqlil")
TOKEN = os.environ["GITHUB_TOKEN"]
CIKTI = os.environ.get("CIKTI_KLASORU", "dist")

ARKA = "#0d1117"
CERCEVE = "#1e293b"
YAZI = "#e2e8f0"
SOLUK = "#94a3b8"
VURGU1 = "#06b6d4"
VURGU2 = "#3b82f6"
FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"


def sorgu(q, degiskenler):
    istek = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": degiskenler}).encode(),
        headers={"Authorization": "bearer " + TOKEN, "User-Agent": "profil-kartlari"},
    )
    with urllib.request.urlopen(istek, timeout=60) as yanit:
        veri = json.load(yanit)
    if "errors" in veri:
        raise SystemExit(json.dumps(veri["errors"], ensure_ascii=False))
    return veri["data"]


GENEL = """
query($login: String!) {
  user(login: $login) {
    name
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}
"""

YILLIK = """
query($login: String!, $bas: DateTime!, $son: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $bas, to: $son) {
      totalCommitContributions
      restrictedContributionsCount
    }
  }
}
"""


def sayi(n):
    return "{:,}".format(n).replace(",", ".")


def cerceve(genislik, yukseklik, icerik):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{genislik}" height="{yukseklik}" viewBox="0 0 {genislik} {yukseklik}" font-family="{FONT}">
  <defs>
    <linearGradient id="vurgu" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{VURGU1}"/>
      <stop offset="1" stop-color="{VURGU2}"/>
    </linearGradient>
    <linearGradient id="alan" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{VURGU1}" stop-opacity="0.45"/>
      <stop offset="1" stop-color="{VURGU1}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .baslik {{ fill: {YAZI}; font-size: 17px; font-weight: 700; }}
    .etiket {{ fill: {SOLUK}; font-size: 12.5px; }}
    .deger {{ fill: {YAZI}; font-size: 22px; font-weight: 700; }}
    .kucuk {{ fill: {SOLUK}; font-size: 11px; }}
    .gir {{ opacity: 0; animation: gir 0.6s ease-out forwards; }}
    @keyframes gir {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  </style>
  <rect x="0.5" y="0.5" width="{genislik - 1}" height="{yukseklik - 1}" rx="14" fill="{ARKA}" stroke="{CERCEVE}"/>
  <rect x="0.5" y="0.5" width="{genislik - 1}" height="4" rx="2" fill="url(#vurgu)"/>
{icerik}
</svg>
"""


def istatistik_karti(v):
    kutular = [
        ("Toplam Commit", sayi(v["commit"]), "tüm yıllar"),
        ("Son 1 Yıl Katkı", sayi(v["katki"]), "commit, PR, issue"),
        ("Public Repo", sayi(v["repo"]), "kendi projeleri"),
        ("Pull Request", sayi(v["pr"]), "toplam"),
        ("Yıldız", sayi(v["yildiz"]), "public repolar"),
        ("Takipçi", sayi(v["takipci"]), "GitHub"),
    ]
    parca = [f'  <text x="24" y="38" class="baslik">GitHub İstatistikleri</text>']
    parca.append(f'  <text x="24" y="58" class="kucuk">{escape(v["ad"])} · {v["yil"]} yıldır GitHub\'da</text>')
    for i, (etiket, deger, alt) in enumerate(kutular):
        sutun = i % 3
        satir = i // 3
        x = 24 + sutun * 152
        y = 80 + satir * 78
        parca.append(
            f'  <g class="gir" style="animation-delay:{0.08 * i:.2f}s">'
            f'<rect x="{x}" y="{y}" width="140" height="66" rx="10" fill="#111827" stroke="{CERCEVE}"/>'
            f'<text x="{x + 14}" y="{y + 22}" class="etiket">{etiket}</text>'
            f'<text x="{x + 14}" y="{y + 48}" class="deger">{deger}</text>'
            f'<text x="{x + 126}" y="{y + 48}" class="kucuk" text-anchor="end">{alt}</text></g>'
        )
    return cerceve(495, 250, "\n".join(parca))


def diller_karti(diller):
    toplam = sum(b for _, b, _ in diller) or 1
    parca = ['  <text x="24" y="38" class="baslik">En Çok Kullanılan Diller</text>']
    parca.append('  <text x="24" y="58" class="kucuk">public repolardaki kod boyutuna göre</text>')
    parca.append(f'  <clipPath id="cubuk"><rect x="24" y="76" width="447" height="10" rx="5"/></clipPath>')
    parca.append('  <g clip-path="url(#cubuk)">')
    x = 24.0
    for ad, boyut, renk in diller:
        g = 447 * boyut / toplam
        parca.append(f'    <rect x="{x:.2f}" y="76" width="{g + 0.5:.2f}" height="10" fill="{renk}"/>')
        x += g
    parca.append("  </g>")
    for i, (ad, boyut, renk) in enumerate(diller):
        sutun = i % 2
        satir = i // 2
        lx = 24 + sutun * 228
        ly = 116 + satir * 30
        yuzde = 100 * boyut / toplam
        parca.append(
            f'  <g class="gir" style="animation-delay:{0.06 * i:.2f}s">'
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="6" fill="{renk}"/>'
            f'<text x="{lx + 20}" y="{ly}" class="etiket" style="fill:{YAZI}">{escape(ad)}</text>'
            f'<text x="{lx + 210}" y="{ly}" class="etiket" text-anchor="end">%{yuzde:.1f}</text></g>'
        )
    return cerceve(495, 250, "\n".join(parca))


def aktivite_karti(gunler):
    genislik, yukseklik = 1000, 260
    sol, sag, ust, alt = 48, 24, 70, 44
    w = genislik - sol - sag
    h = yukseklik - ust - alt
    enbuyuk = max([g["contributionCount"] for g in gunler] + [4])
    adim = w / (len(gunler) - 1)

    def nokta(i, c):
        return sol + i * adim, ust + h - h * c / enbuyuk

    noktalar = [nokta(i, g["contributionCount"]) for i, g in enumerate(gunler)]
    cizgi = " ".join(f"{x:.1f},{y:.1f}" for x, y in noktalar)
    alan = f"{sol},{ust + h} " + cizgi + f" {sol + w},{ust + h}"
    toplam = sum(g["contributionCount"] for g in gunler)

    parca = [f'  <text x="24" y="38" class="baslik">Son {len(gunler)} Günlük Aktivite</text>']
    parca.append(f'  <text x="{genislik - 24}" y="38" class="etiket" text-anchor="end">{sayi(toplam)} katkı</text>')
    for k in range(5):
        y = ust + h * k / 4
        deger = round(enbuyuk * (4 - k) / 4)
        parca.append(f'  <line x1="{sol}" y1="{y:.1f}" x2="{sol + w}" y2="{y:.1f}" stroke="{CERCEVE}" stroke-dasharray="3 4"/>')
        parca.append(f'  <text x="{sol - 10}" y="{y + 4:.1f}" class="kucuk" text-anchor="end">{deger}</text>')
    parca.append(f'  <polygon points="{alan}" fill="url(#alan)"/>')
    parca.append(
        f'  <polyline points="{cizgi}" fill="none" stroke="url(#vurgu)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" '
        f'stroke-dasharray="3000" stroke-dashoffset="3000"><animate attributeName="stroke-dashoffset" from="3000" to="0" dur="1.6s" fill="freeze"/></polyline>'
    )
    for i, (x, y) in enumerate(noktalar):
        if gunler[i]["contributionCount"] > 0:
            parca.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{ARKA}" stroke="{VURGU1}" stroke-width="2"/>')
    for i in range(0, len(gunler), 7):
        x, _ = noktalar[i]
        tarih = datetime.date.fromisoformat(gunler[i]["date"]).strftime("%d.%m")
        parca.append(f'  <text x="{x:.1f}" y="{ust + h + 22}" class="kucuk" text-anchor="middle">{tarih}</text>')
    return cerceve(genislik, yukseklik, "\n".join(parca))


def main():
    veri = sorgu(GENEL, {"login": KULLANICI})["user"]

    baslangic = datetime.datetime.fromisoformat(veri["createdAt"].replace("Z", "+00:00"))
    simdi = datetime.datetime.now(datetime.timezone.utc)

    commit = 0
    for yil in range(baslangic.year, simdi.year + 1):
        bas = max(baslangic, datetime.datetime(yil, 1, 1, tzinfo=datetime.timezone.utc))
        son = min(simdi, datetime.datetime(yil, 12, 31, 23, 59, 59, tzinfo=datetime.timezone.utc))
        y = sorgu(YILLIK, {"login": KULLANICI, "bas": bas.isoformat(), "son": son.isoformat()})
        c = y["user"]["contributionsCollection"]
        commit += c["totalCommitContributions"] + c["restrictedContributionsCount"]

    repolar = veri["repositories"]["nodes"]
    diller = {}
    for repo in repolar:
        for kenar in repo["languages"]["edges"]:
            ad = kenar["node"]["name"]
            renk = kenar["node"]["color"] or SOLUK
            onceki = diller.get(ad, (0, renk))
            diller[ad] = (onceki[0] + kenar["size"], renk)
    siralı = sorted(diller.items(), key=lambda x: x[1][0], reverse=True)[:8]
    diller_listesi = [(ad, b, r) for ad, (b, r) in siralı]

    takvim = veri["contributionsCollection"]["contributionCalendar"]
    gunler = [g for hafta in takvim["weeks"] for g in hafta["contributionDays"]][-60:]

    bilgiler = {
        "ad": veri["name"] or KULLANICI,
        "yil": max(1, simdi.year - baslangic.year),
        "commit": commit,
        "katki": takvim["totalContributions"],
        "repo": veri["repositories"]["totalCount"],
        "pr": veri["pullRequests"]["totalCount"],
        "yildiz": sum(r["stargazerCount"] for r in repolar),
        "takipci": veri["followers"]["totalCount"],
    }

    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, "istatistik.svg"), "w", encoding="utf-8") as f:
        f.write(istatistik_karti(bilgiler))
    with open(os.path.join(CIKTI, "diller.svg"), "w", encoding="utf-8") as f:
        f.write(diller_karti(diller_listesi))
    with open(os.path.join(CIKTI, "aktivite.svg"), "w", encoding="utf-8") as f:
        f.write(aktivite_karti(gunler))
    print(json.dumps(bilgiler, ensure_ascii=False))


if __name__ == "__main__":
    main()
