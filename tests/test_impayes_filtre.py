import unittest

from edupaie.services.impayes_filtre import filtrer, libelle, repartition


def resultat():
    lignes = [{"eleve_id": i, "nom": f"Élève {i}", "classe": "6e A", "retard": retard}
              for i, retard in enumerate((5000, 10000, 10001, 25000), start=1)]
    return {"date_ref": "2026-11-05", "lignes": lignes,
            "total_retard": sum(l["retard"] for l in lignes), "sans_echeancier": 2}


class TestFiltreImpayes(unittest.TestCase):
    def test_jusqu_au_seuil_inclus(self):
        r = filtrer(resultat(), "jusqu_a", 10000)
        self.assertEqual([l["retard"] for l in r["lignes"]], [5000, 10000])
        self.assertEqual(r["total_retard"], 15000)
        self.assertIn("jusqu'à 10 000 FCFA", r["filtre"])

    def test_au_dessus_du_seuil_exclu(self):
        r = filtrer(resultat(), "plus_de", 10000)
        self.assertEqual([l["retard"] for l in r["lignes"]], [10001, 25000])
        self.assertEqual(r["total_retard"], 35001)
        self.assertIn("plus de 10 000 FCFA", r["filtre"])

    def test_les_deux_groupes_se_completent_sans_chevauchement(self):
        base = resultat()
        petits, grands = filtrer(base, "jusqu_a", 10000), filtrer(base, "plus_de", 10000)
        self.assertEqual(len(petits["lignes"]) + len(grands["lignes"]), len(base["lignes"]))
        self.assertEqual(petits["total_retard"] + grands["total_retard"], base["total_retard"])
        self.assertFalse({l["eleve_id"] for l in petits["lignes"]}
                         & {l["eleve_id"] for l in grands["lignes"]})

    def test_tous_et_resultat_d_origine_intact(self):
        base = resultat()
        self.assertIs(filtrer(base, "tous", 10000), base)
        filtrer(base, "plus_de", 10000)
        self.assertEqual(len(base["lignes"]), 4)  # l'original n'est pas modifié
        r = filtrer(base, "plus_de", 10000)
        self.assertEqual((r["date_ref"], r["sans_echeancier"]), ("2026-11-05", 2))

    def test_seuils_extremes(self):
        self.assertEqual(filtrer(resultat(), "jusqu_a", 0)["lignes"], [])
        self.assertEqual(filtrer(resultat(), "plus_de", 0)["total_retard"], 50001)
        self.assertEqual(filtrer(resultat(), "plus_de", 1_000_000)["lignes"], [])
        self.assertEqual(len(filtrer(resultat(), "jusqu_a", 1_000_000)["lignes"]), 4)

    def test_repartition(self):
        p = repartition(resultat(), 10000)
        self.assertEqual(p["jusqu_a"], {"nb": 2, "total": 15000})
        self.assertEqual(p["plus_de"], {"nb": 2, "total": 35001})
        vide = repartition({"lignes": []}, 10000)
        self.assertEqual((vide["jusqu_a"]["nb"], vide["plus_de"]["nb"]), (0, 0))

    def test_valeurs_invalides(self):
        for mode, seuil in (("inconnu", 10000), ("jusqu_a", -1), ("jusqu_a", "10000"),
                            ("plus_de", 1.5), ("plus_de", True), ("plus_de", None)):
            with self.assertRaises(ValueError, msg=(mode, seuil)):
                filtrer(resultat(), mode, seuil)
        with self.assertRaises(ValueError):
            repartition(resultat(), -5)

    def test_libelles(self):
        self.assertEqual(libelle("tous", 10000), "tous les montants")


if __name__ == "__main__":
    unittest.main()
