import yfinance as yf


def calculer_portefeuille(entree: str) -> str:
    """Calcule la valeur d'un portefeuille.

    Entrée : liste d'actions au format SYMBOLE:QUANTITE séparée par '|'.
    Exemple : 'AAPL:10|MSFT:5|TSLA:2'
    """
    entree = entree.strip()
    if not entree:
        return "Entrée vide. Format attendu : SYMBOLE:QUANTITE|SYMBOLE:QUANTITE"

    lignes_str = [l for l in entree.split("|") if l.strip()]
    positions = []
    for bloc in lignes_str:
        if ":" not in bloc:
            return f"Format invalide pour '{bloc}'. Attendu SYMBOLE:QUANTITE."
        sym, qte = bloc.split(":", 1)
        sym = sym.strip().upper()
        try:
            quantite = float(qte.strip())
        except ValueError:
            return f"Quantité invalide pour '{sym}' : '{qte}'."
        positions.append((sym, quantite))

    lignes_rapport = []
    total_valeur = 0.0
    total_valeur_veille = 0.0

    for symbole, quantite in positions:
        try:
            ticker = yf.Ticker(symbole)
            hist = ticker.history(period="2d")
            if hist.empty:
                lignes_rapport.append(f"  {symbole} x{quantite:g} : données indisponibles")
                continue

            cours = float(hist.iloc[-1]["Close"])
            precedent = float(hist.iloc[-2]["Close"]) if len(hist) >= 2 else cours
            valeur = cours * quantite
            valeur_veille = precedent * quantite
            total_valeur += valeur
            total_valeur_veille += valeur_veille

            var_ligne = (cours - precedent) / precedent * 100 if precedent else 0.0
            lignes_rapport.append(
                f"  {symbole} x{quantite:g} @ {cours:.2f} = {valeur:.2f} ({var_ligne:+.2f}%)"
            )
        except Exception as exc:
            lignes_rapport.append(f"  {symbole} x{quantite:g} : erreur ({exc})")

    variation_globale = 0.0
    if total_valeur_veille:
        variation_globale = (total_valeur - total_valeur_veille) / total_valeur_veille * 100

    rapport = "Portefeuille :\n" + "\n".join(lignes_rapport)
    rapport += f"\nValeur totale : {total_valeur:.2f}"
    rapport += f"\nVariation du jour : {variation_globale:+.2f}%"
    return rapport


if __name__ == "__main__":
    print(calculer_portefeuille("AAPL:10|MSFT:5"))
