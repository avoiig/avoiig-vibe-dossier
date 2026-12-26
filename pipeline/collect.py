"""Coletor RSS -> Análise Forense -> JSON estático para o GitHub Pages."""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import feedparser

from analyzer import analyze_headline, compare_pair, group_topics

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT / "docs" / "data" / "dossier.json"

FEEDS = [
    {"source": "G1 Economia", "bias_group": "A", "url": "https://g1.globo.com/rss/g1/economia/"},
    {"source": "Agência Brasil", "bias_group": "B", "url": "https://agenciabrasil.ebc.com.br/rss/economia/feed.xml"},
    {"source": "BBC News Brasil", "bias_group": "C", "url": "https://feeds.bbci.co.uk/portuguese/rss.xml"},
    {"source": "InfoMoney", "bias_group": "A", "url": "https://www.infomoney.com.br/feed/"},
]


def fetch_articles(limit_per_feed: int = 12) -> list[dict]:
    articles = []
    for feed_info in FEEDS:
        try:
            parsed = feedparser.parse(feed_info["url"])
            for entry in parsed.entries[:limit_per_feed]:
                title = (entry.get("title") or "").strip()
                link = (entry.get("link") or "").strip()
                published = entry.get("published") or entry.get("updated") or ""
                if not title:
                    continue
                articles.append({
                    "source": feed_info["source"],
                    "url": link,
                    "title": title,
                    "published": published,
                    "analysis": analyze_headline(title),
                })
        except Exception as exc:
            print(f"[WARN] Falha ao ler {feed_info['source']}: {exc}", file=sys.stderr)
    return articles


def build_dossier(articles: list[dict]) -> dict:
    clusters = group_topics(articles, threshold=0.14)
    cases = []

    for idx, cluster in enumerate(clusters[:10], start=1):
        # Escolhe o par mais divergente dentro do cluster para o dossiê lado a lado
        best_pair = None
        best_metrics = None
        arts = cluster["articles"]
        for i in range(len(arts)):
            for j in range(i + 1, len(arts)):
                metrics = compare_pair(arts[i], arts[j])
                if best_metrics is None or metrics["divergence"] > best_metrics["divergence"]:
                    best_pair = (arts[i], arts[j])
                    best_metrics = metrics

        if best_pair and best_metrics:
            cases.append({
                "id": f"CASE-{idx:03d}",
                "topic": cluster["topic"],
                "category": "CONVERGÊNCIA DETECTADA",
                "summary": (
                    f"Comparativo automático entre {best_pair[0]['source']} e {best_pair[1]['source']}. "
                    f"Convergência lexical de {best_metrics['convergence']}% com divergência de enquadramento de {best_metrics['divergence']}%."
                ),
                "left": best_pair[0],
                "right": best_pair[1],
                "metrics": best_metrics,
            })

    avg_temp = (
        round(sum(a["analysis"]["temperature"] for a in articles) / len(articles), 1)
        if articles else 0.0
    )

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "LIVE_RSS",
        "stats": {
            "total_headlines": len(articles),
            "total_sources": len({a["source"] for a in articles}),
            "total_cases": len(cases),
            "avg_temperature": avg_temp,
        },
        "cases": cases,
    }


def main():
    articles = fetch_articles()
    if not articles:
        print("[WARN] Nenhum artigo coletado. Mantendo dataset atual em docs/data/dossier.json.")
        return

    dossier = build_dossier(articles)
    if not dossier["cases"]:
        print("[WARN] Nenhum par semelhante encontrado nos feeds agora. Mantendo dataset atual.")
        return

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(dossier, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Dossiê atualizado em {OUTPUT_PATH} com {len(dossier['cases'])} casos.")


if __name__ == "__main__":
    main()
