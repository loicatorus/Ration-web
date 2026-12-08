# Validation biologique du moteur

## Statut actuel

**NON VALIDÉ BIOLOGIQUEMENT selon le NASEM 2021.**

Le solveur linéaire exact est validé mathématiquement. Cependant, une validation biologique NASEM exige que les équations de consommation, d'énergie au niveau de la ration, de protéine métabolisable et d'acides aminés, de minéraux, de vitamines et les modèles propres aux groupes d'animaux soient intégrés puis comparés à des sorties de référence du modèle NASEM.

## Cadre ajouté

Le fichier `biological_validation.py` contient :
- un audit automatique de préparation à la validation;
- un comparateur avec tolérances;
- un premier benchmark de cohérence basé sur le rapport RTM fourni au projet;
- un statut explicite empêchant de présenter l'application comme biologiquement validée trop tôt.

## Benchmark de cohérence interne

Le rapport RTM fourni sert à vérifier la capacité future de l'application à reproduire :
- MS : 22,96 kg/j;
- NEL : 1,5618 Mcal/kg MS;
- PB : 15,575 % MS;
- NDF : 33,1651 % MS;
- amidon : 23,50 % MS;
- gras : 3,6207 % MS.

Ce benchmark n'est pas présenté comme un cas officiel NASEM. Il sert de contrôle de régression du bilan de ration.

## Conditions avant validation NASEM complète

1. Intégrer les équations NASEM de consommation de MS.
2. Calculer DE, ME et NEL à l'échelle de la ration et de l'animal.
3. Intégrer la protéine métabolisable et les acides aminés.
4. Intégrer absorption et besoins minéraux.
5. Intégrer les besoins vitaminiques.
6. Séparer lactation, tarissement et transition.
7. Comparer les résultats à des sorties officielles ou publiées du modèle NASEM.
8. Documenter les écarts et les tolérances acceptables.
