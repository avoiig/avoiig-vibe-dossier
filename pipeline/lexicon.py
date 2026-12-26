"""Léxicos em português para análise de sentimento, temperatura emocional e palavras-gatilho."""

POSITIVE_WORDS = {
    "avanço", "avanços", "crescimento", "recorde", "sucesso", "vitória", "melhora",
    "melhoria", "alívio", "otimismo", "esperança", "conquista", "inovação", "estável",
    "estabilidade", "acordo", "aprova", "aprovado", "benefício", "benefícios", "forte",
    "alta", "recuperação", "salto", "impulso", "promissor", "seguro", "segurança",
    "eficiente", "histórico", "supera", "superou", "cresce", "lidera", "apoio",
    "proteção", "sustentável", "transparente", "justo", "solução", "soluções"
}

NEGATIVE_WORDS = {
    "crise", "queda", "colapso", "risco", "riscos", "alerta", "medo", "tensão",
    "conflito", "ataque", "perda", "perdas", "prejuízo", "fracasso", "atraso",
    "pressiona", "pressão", "grave", "graves", "crítico", "crítica", "despenca",
    "inflação", "corte", "cortes", "ameaça", "ameaças", "escândalo", "impasse",
    "protesto", "protestos", "violência", "insegurança", "falha", "falhas",
    "desemprego", "dívida", "rombo", "pior", "piora", "bloqueio", "sanção",
    "polêmica", "acusação", "investiga", "investigação", "alarma", "choque"
}

INTENSIFIERS = {
    "muito", "extremo", "extrema", "extremamente", "total", "totalmente",
    "absoluto", "absoluta", "urgente", "urgência", "inédito", "inédita",
    "drástico", "drástica", "severo", "severa", "massivo", "massiva",
    "dispara", "explode", "disparada", "brutal", "enorme", "gigante",
    "sem", "nunca", "jamais", "sempre", "imediato", "imediata", "alarmante"
}

ALARM_WORDS = {
    "urgente", "alerta", "colapso", "choque", "dispara", "despenca", "explode",
    "guerra", "emergência", "ameaça", "crítico", "crítica", "pânico", "caos",
    "rombo", "escândalo", "bomba", "ultimato", "catástrofe", "tragédia"
}

STOPWORDS = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "do", "da", "dos", "das",
    "em", "no", "na", "nos", "nas", "por", "pelo", "pela", "pelos", "pelas", "para",
    "com", "sem", "sob", "sobre", "entre", "até", "após", "antes", "durante", "contra",
    "e", "ou", "mas", "porém", "contudo", "todavia", "que", "se", "como", "quando",
    "onde", "porque", "pois", "já", "ainda", "também", "não", "mais", "menos", "muito",
    "pouco", "todo", "toda", "todos", "todas", "este", "esta", "esse", "essa", "aquele",
    "aquela", "isto", "isso", "aquilo", "ser", "estar", "ter", "haver", "fazer", "ir",
    "diz", "afirma", "aponta", "mostra", "segundo", "vai", "vão", "pode", "podem",
    "foi", "são", "era", "está", "estão", "tem", "têm", "seu", "sua", "seus", "suas",
    "ao", "aos", "à", "às", "num", "numa", "é", "será", "foram", "ele", "ela", "eles"
}
