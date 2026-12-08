# Complétude fonctionnelle V2.2

## Liens ajoutés
- Groupe animal -> paramètres du scénario NASEM lorsque les clés correspondantes existent.
- Ration de base + top dress -> `user_diet` NASEM en kg de matière sèche.
- Ingrédient local -> nom `Fd_Name` de la bibliothèque NASEM par correspondance explicite.
- Sorties NASEM -> écran d'évaluation de la ration actuelle.
- Solveur exact -> diagnostic d'infaisabilité avec assouplissements numériques proposés.
- Analyse importée -> profil nutritionnel -> solveur et top dress.

## Limites honnêtes
- Un ingrédient doit être associé à un nom exact de la bibliothèque NASEM pour l'évaluation complète.
- Les analyses locales ne peuvent remplacer directement une ligne de la bibliothèque NASEM sans fournir toutes les colonnes exigées par le modèle.
- Le solveur linéaire et le modèle biologique NASEM restent deux étapes : optimisation linéaire, puis évaluation biologique NASEM. Le modèle biologique complet n'est pas un programme linéaire.
