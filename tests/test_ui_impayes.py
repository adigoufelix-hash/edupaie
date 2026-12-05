import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # pas de fenêtre réelle pendant les tests

from PySide6.QtWidgets import QApplication  # noqa: E402

from edupaie.ui.impayes_page import ImpayesPage  # noqa: E402

app = QApplication.instance() or QApplication([])

RETARDS = (5000, 10000, 10001, 25000)
LIGNES = [{"eleve_id": i, "nom": f"Élève {i}", "classe": "6e A", "tranche": "T1",
           "date_limite": "2026-10-15", "jours": 21, "exigible": retard, "paye": 0,
           "retard": retard, "tuteur": "", "telephone": ""}
          for i, retard in enumerate(RETARDS, start=1)]


class FauxService:
    def classes(self):
        return ["6e A"]

    def peut_modifier_contact(self):
        return False

    def impayes(self, date_ref=None, classe=None):
        return {"date_ref": date_ref, "lignes": list(LIGNES), "sans_echeancier": 0,
                "total_retard": sum(RETARDS)}


class TestFiltreMontant(unittest.TestCase):
    def regler(self, page, mode, seuil=10000):
        page.mode.setCurrentIndex(page.mode.findData(mode))
        page.seuil.setValue(seuil)

    def test_le_filtre_change_la_liste_et_les_exports(self):
        page = ImpayesPage(FauxService())
        self.assertEqual(page.table.rowCount(), 4)
        self.assertFalse(page.seuil.isEnabled())  # sans filtre, le seuil est grisé

        self.regler(page, "jusqu_a")
        self.assertEqual(page.table.rowCount(), 2)
        self.assertTrue(page.seuil.isEnabled())
        self.assertEqual(page.table.item(0, 0).text(), "Élève 1")
        self.assertEqual(page.resultat["total_retard"], 15000)  # ce que les exports contiennent

        self.regler(page, "plus_de")
        self.assertEqual(page.table.rowCount(), 2)
        self.assertEqual(page.table.item(0, 0).text(), "Élève 3")
        self.assertEqual(page.resultat["total_retard"], 35001)

        self.regler(page, "plus_de", 100000)
        self.assertEqual(page.table.rowCount(), 0)
        self.assertIn("Aucun élève dans cette tranche", page.resume.text())

        self.regler(page, "tous")
        self.assertEqual(page.table.rowCount(), 4)

    def test_le_resume_donne_les_deux_groupes(self):
        page = ImpayesPage(FauxService())
        texte = page.resume.text()
        self.assertIn("2 élève(s)", texte)
        self.assertIn("Jusqu'à 10 000 FCFA", texte)
        self.assertIn("Plus de 10 000 FCFA", texte)


if __name__ == "__main__":
    unittest.main()
