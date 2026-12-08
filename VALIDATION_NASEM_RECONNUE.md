# Intégration du modèle NASEM 2021 et comparaison reconnue

L'application appelle maintenant `nasem_dairy==1.0.2`, une implémentation Python dont les équations proviennent des fonctions R diffusées avec le logiciel NASEM.

## Cas reconnu intégré

Le test `lactating_cow_test`, fourni avec le paquet, est exécuté par l'application. Les sorties sont comparées aux valeurs publiées dans l'exemple du paquet : production de lait, lait permis par MP et NE, ingestion et utilisation de ME, ingestion et utilisation de MP, RDP, DCAD et protéine microbienne.

## Limites d'interprétation

- La comparaison valide que l'installation locale reproduit le cas démonstratif publié.
- Le paquet documente un usage avec des scénarios de démonstration et des rapports.
- Cette intégration ne remplace pas une révision par un nutritionniste.
- La page du National Animal Nutrition Program décrit son application NASEM simplifiée comme destinée à l'éducation et à la recherche, pas aux décisions commerciales ou à la ferme.
