"""Filtre des impayés par montant en retard (fonctions pures : ni base de données, ni écran)."""

MODES = ("tous", "jusqu_a", "plus_de")


def _fcfa(valeur) -> str:
    return f"{int(valeur):,}".replace(",", " ") + " FCFA"


def libelle(mode: str, seuil: int) -> str:
    if mode == "jusqu_a":
        return f"retard jusqu'à {_fcfa(seuil)}"
    if mode == "plus_de":
        return f"retard de plus de {_fcfa(seuil)}"
    return "tous les montants"


def _verifier(mode, seuil) -> None:
    if mode not in MODES:
        raise ValueError(f"Mode de filtre inconnu : {mode!r}")
    if isinstance(seuil, bool) or not isinstance(seuil, int) or seuil < 0:
        raise ValueError("Le seuil doit être un nombre entier positif ou nul.")


def filtrer(resultat: dict, mode: str, seuil: int) -> dict:
    """Copie du résultat de l'écran Impayés qui ne garde que les retards inférieurs ou égaux
    au seuil ('jusqu_a') ou strictement supérieurs ('plus_de'). 'tous' ne change rien."""
    _verifier(mode, seuil)
    if mode == "tous":
        return resultat
    gardees = [l for l in resultat["lignes"]
               if (l["retard"] <= seuil if mode == "jusqu_a" else l["retard"] > seuil)]
    return {**resultat, "lignes": gardees,
            "total_retard": sum(l["retard"] for l in gardees),
            "filtre": libelle(mode, seuil)}


def repartition(resultat: dict, seuil: int) -> dict:
    """Les deux groupes côte à côte : jusqu'au seuil (inclus) et au-dessus du seuil."""
    _verifier("tous", seuil)
    petits = [l for l in resultat["lignes"] if l["retard"] <= seuil]
    grands = [l for l in resultat["lignes"] if l["retard"] > seuil]
    return {"seuil": seuil,
            "jusqu_a": {"nb": len(petits), "total": sum(l["retard"] for l in petits)},
            "plus_de": {"nb": len(grands), "total": sum(l["retard"] for l in grands)}}
