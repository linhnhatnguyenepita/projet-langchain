import random

import yfinance as yf


CRYPTOS = {
    "BTC": {"nom": "Bitcoin",  "prix_base": 67500.00},
    "ETH": {"nom": "Ethereum", "prix_base": 3200.00},
    "SOL": {"nom": "Solana",   "prix_base": 175.00},
}


def obtenir_cours_action(symbole: str) -> str:
    """Cours réel d'une action via yfinance. Entrée : symbole (ex: AAPL)."""
    symbole = symbole.strip().upper()
    if not symbole:
        return "Symbole vide."

    try:
        ticker = yf.Ticker(symbole)
        hist = ticker.history(period="2d")
        if hist.empty:
            return f"Action '{symbole}' non trouvée ou données indisponibles."

        dernier = hist.iloc[-1]
        cours = float(dernier["Close"])
        volume = int(dernier["Volume"])

        if len(hist) >= 2:
            precedent = float(hist.iloc[-2]["Close"])
            variation_pct = (cours - precedent) / precedent * 100
        else:
            variation_pct = 0.0

        devise = "USD"
        try:
            devise = ticker.fast_info.get("currency", "USD") or "USD"
        except Exception:
            pass

        tendance = "📈" if variation_pct >= 0 else "📉"
        return (
            f"{symbole} {tendance} : {cours:.2f} {devise} "
            f"({variation_pct:+.2f}%) | Volume : {volume:,}"
        )
    except Exception as exc:
        return f"Erreur lors de la récupération de '{symbole}' : {exc}"


def obtenir_cours_crypto(symbole: str) -> str:
    """Retourne le cours simulé d'une cryptomonnaie avec sa variation (+/-5%)."""
    symbole = symbole.strip().upper()
    if symbole not in CRYPTOS:
        return f"Crypto '{symbole}' non trouvée."
    crypto = CRYPTOS[symbole]
    variation_pct = random.uniform(-5.0, 5.0)
    cours = crypto["prix_base"] * (1 + variation_pct / 100)
    tendance = "📈" if variation_pct >= 0 else "📉"
    return f"{symbole} {tendance} : {cours:.2f} $ ({variation_pct:+.2f}%)"


if __name__ == "__main__":
    print("=== Test obtenir_cours_action ===")
    for symbole in ["AAPL", "MSFT", "TSLA", "INCONNU"]:
        print(obtenir_cours_action(symbole))

    print("\n=== Test obtenir_cours_crypto ===")
    for symbole in ["BTC", "ETH", "SOL", "DOGE"]:
        print(obtenir_cours_crypto(symbole))
