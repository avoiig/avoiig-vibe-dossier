"""Motor de NLP leve (sem dependências pesadas) para análise forense de manchetes."""

import math
import re
from collections import Counter
from lexicon import ALARM_WORDS, INTENSIFIERS, NEGATIVE_WORDS, POSITIVE_WORDS, STOPWORDS

WORD_RE = re.compile(r"[a-zA-ZáàâãéèêíìîóòôõúùûçÁÀÂÃÉÈÊÍÌÎÓÒÔÕÚÙÛÇ]{2,}")


def tokenize(text: str) -> list[str]:
    return [w.lower() for w in WORD_RE.findall(text)]


def content_tokens(text: str) -> list[str]:
    return [w for w in tokenize(text) if w not in STOPWORDS and len(w) >= 3]


def analyze_headline(text: str) -> dict:
    """Calcula sentimento, temperatura emocional, densidade de intensidade e gatilhos."""
    tokens = tokenize(text)
    if not tokens:
        return {
            "sentiment": 0.0,
            "temperature": 0,
            "label": "NEUTRO",
            "intensity_density": 0.0,
            "triggers": [],
            "positive_hits": [],
            "negative_hits": [],
        }

    pos_hits = sorted({t for t in tokens if t in POSITIVE_WORDS})
    neg_hits = sorted({t for t in tokens if t in NEGATIVE_WORDS})
    int_hits = sorted({t for t in tokens if t in INTENSIFIERS})
    alarm_hits = sorted({t for t in tokens if t in ALARM_WORDS})

    pos_count = sum(1 for t in tokens if t in POSITIVE_WORDS)
    neg_count = sum(1 for t in tokens if t in NEGATIVE_WORDS)
    int_count = sum(1 for t in tokens if t in INTENSIFIERS)
    alarm_count = sum(1 for t in tokens if t in ALARM_WORDS)

    total_polarity = pos_count + neg_count
    sentiment = (pos_count - neg_count) / max(1, total_polarity) if total_polarity else 0.0
    # Suaviza com tamanho da frase para não exagerar 1 única palavra
    sentiment = round(max(-1.0, min(1.0, sentiment * (0.65 + 0.35 * min(1.0, total_polarity / 3)))), 3)

    # Pontuação e símbolos também aquecem a manchete
    punct_heat = text.count("!") * 14 + text.count("?") * 8 + text.count('"') * 4
    caps_words = sum(1 for w in text.split() if len(w) >= 3 and w.isupper())
    caps_heat = caps_words * 10

    raw_temp = (
        (abs(sentiment) * 42)
        + (int_count * 12)
        + (alarm_count * 18)
        + (total_polarity * 6)
        + punct_heat
        + caps_heat
    )
    temperature = int(max(5, min(100, round(raw_temp))))

    if sentiment >= 0.25:
        label = "OTIMISTA / POSITIVO"
    elif sentiment <= -0.25:
        label = "CRÍTICO / ALERTA"
    elif temperature >= 60:
        label = "CARREGADO / TENSO"
    else:
        label = "DESCRITIVO / NEUTRO"

    intensity_density = round((int_count + alarm_count + total_polarity) / len(tokens), 3)
    triggers = []
    seen = set()
    for word in alarm_hits + int_hits + neg_hits + pos_hits:
        if word not in seen:
            seen.add(word)
            if word in alarm_hits:
                kind = "alarme"
            elif word in int_hits:
                kind = "intensificador"
            elif word in neg_hits:
                kind = "negativo"
            else:
                kind = "positivo"
            triggers.append({"word": word, "type": kind})

    return {
        "sentiment": sentiment,
        "temperature": temperature,
        "label": label,
        "intensity_density": intensity_density,
        "triggers": triggers,
        "positive_hits": pos_hits,
        "negative_hits": neg_hits,
    }


def cosine_similarity(text_a: str, text_b: str) -> float:
    """Similaridade de cosseno via TF simples sobre tokens de conteúdo."""
    ca = Counter(content_tokens(text_a))
    cb = Counter(content_tokens(text_b))
    if not ca or not cb:
        return 0.0
    common = set(ca.keys()) & set(cb.keys())
    dot = sum(ca[w] * cb[w] for w in common)
    mag_a = math.sqrt(sum(v * v for v in ca.values()))
    mag_b = math.sqrt(sum(v * v for v in cb.values()))
    if not mag_a or not mag_b:
        return 0.0
    return dot / (mag_a * mag_b)


def compare_pair(item_a: dict, item_b: dict) -> dict:
    """Calcula convergência temática e divergência de enquadramento entre duas manchetes."""
    sim = round(cosine_similarity(item_a["title"], item_b["title"]), 3)
    temp_delta = abs(item_a["analysis"]["temperature"] - item_b["analysis"]["temperature"])
    sent_delta = round(abs(item_a["analysis"]["sentiment"] - item_b["analysis"]["sentiment"]), 3)

    # Índice de divergência combina diferença de sentimento e de temperatura emocional
    divergence = int(min(100, round((sent_delta / 2.0) * 65 + (temp_delta / 100.0) * 35)))
    convergence = int(min(100, round(sim * 100)))

    tokens_a = set(content_tokens(item_a["title"]))
    tokens_b = set(content_tokens(item_b["title"]))
    shared_terms = sorted(tokens_a & tokens_b)
    only_a = sorted(tokens_a - tokens_b)[:6]
    only_b = sorted(tokens_b - tokens_a)[:6]

    return {
        "convergence": convergence,
        "divergence": divergence,
        "sentiment_delta": sent_delta,
        "temperature_delta": temp_delta,
        "shared_terms": shared_terms,
        "exclusive_a": only_a,
        "exclusive_b": only_b,
    }


def group_topics(articles: list[dict], threshold: float = 0.14) -> list[dict]:
    """Agrupa manchetes de fontes diferentes que tratam do mesmo assunto."""
    clusters = []
    used = set()

    for i, art in enumerate(articles):
        if i in used:
            continue
        cluster = [art]
        used.add(i)
        for j in range(i + 1, len(articles)):
            if j in used:
                continue
            other = articles[j]
            if other["source"] == art["source"]:
                continue
            if cosine_similarity(art["title"], other["title"]) >= threshold:
                cluster.append(other)
                used.add(j)
        if len(cluster) >= 2:
            # Extrai os 3 termos mais comuns para nomear o caso
            all_terms = Counter()
            for c in cluster:
                all_terms.update(content_tokens(c["title"]))
            topic_terms = [t.upper() for t, _ in all_terms.most_common(3)]
            clusters.append({
                "topic": " · ".join(topic_terms),
                "articles": cluster,
            })

    return clusters
