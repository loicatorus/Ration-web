# Ration Web en ligne

## Déploiement recommandé avec Render

1. Créer un dépôt GitHub privé et y déposer tous les fichiers de ce dossier.
2. Dans Render, créer un nouveau Web Service lié au dépôt.
3. Choisir Docker comme environnement.
4. Render détectera le Dockerfile.
5. Ajouter la variable secrète RATION_WEB_PASSWORD dans Environment.
6. Déployer puis ouvrir l'adresse HTTPS fournie par Render.
7. Dans Microsoft Edge, utiliser l'option Installer cette application pour obtenir une icône dans Windows.

## Sécurité

- Un mot de passe HTTP est activé si RATION_WEB_PASSWORD est défini.
- Ne pas inscrire ce mot de passe dans le dépôt Git.
- Pour plusieurs utilisateurs, des comptes individuels et une base de données devront remplacer ce mode simple.

## Données

Cette première version en ligne conserve les données de ration dans le navigateur de chaque appareil. Utiliser Exporter JSON pour sauvegarder ou transférer les données. Les certificats sont lus temporairement pendant l'extraction et ne sont pas conservés sur le serveur.

## Limites

Le service doit fonctionner en permanence pour les calculs NASEM, le solveur et l'OCR. Le cache PWA permet d'afficher l'interface en cas de perte momentanée de réseau, mais les calculs serveur ne fonctionnent pas sans connexion.
