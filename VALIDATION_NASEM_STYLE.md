# Validation du solveur exact — cas de structure NASEM

## Portée
Ce test valide le modèle mathématique linéaire et non l’intégralité des équations biologiques NASEM 2021.

## Cas
- Fourrage A : 90 % MS, 10 % PB/MS, 1,50 Mcal NEL/kg MS, 0,20 $/kg TQS
- Concentré B : 90 % MS, 30 % PB/MS, 2,00 Mcal NEL/kg MS, 0,50 $/kg TQS
- MS imposée : 20,00 kg/j
- PB : 16 à 18 % MS
- NEL : 1,60 à 1,80 Mcal/kg MS
- Objectif : coût minimal

## Solution attendue analytiquement
- Fourrage A : 15,555556 kg TQS/j
- Concentré B : 6,666667 kg TQS/j
- Coût : 6,444444 $/j

## Résultat du solveur
- Fourrage A : 15.555556 kg TQS/j
- Concentré B : 6.666667 kg TQS/j
- MS : 20.000000 kg/j
- PB : 16.000000 % MS
- NEL : 1.650000 Mcal/kg MS
- Coût : 6.444444 $/j

## Contrôles
- optimal_status: RÉUSSI
- x_expected: RÉUSSI
- y_expected: RÉUSSI
- dm_exact: RÉUSSI
- cp_min_met: RÉUSSI
- nel_min_met: RÉUSSI
- cost_matches: RÉUSSI
- infeasible_detected: RÉUSSI

## Cas infaisable
En limitant le concentré B à 2 kg/j, le solveur retourne : The problem is infeasible. (HiGHS Status 8: model_status is Infeasible; primal_status is At lower/fixed bound)

## Conclusion
Tous les contrôles mathématiques : RÉUSSIS.
