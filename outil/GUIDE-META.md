# Brancher Instagram (environ 15 minutes, une seule fois par compte)

## 0. Compte Facebook (obligatoire pour Meta, une seule fois)
Créez un compte sur https://www.facebook.com/r.php avec votre email. Il ne sert qu'à accéder
à l'espace développeur : pas besoin de page, de photo ni d'amis, et rien n'y sera publié.
Pensez à activer la double authentification (Paramètres > Espace comptes > Mot de passe et sécurité).

## 1. Compte Instagram en mode Professionnel
Dans l'application Instagram : Paramètres > Type de compte et outils > Passer à un compte professionnel.

## 2. Créer l'application chez Meta
1. Allez sur https://developers.facebook.com, connectez-vous et acceptez de devenir développeur.
2. « Mes apps » > « Créer une app ».
3. Cas d'usage : choisissez celui qui concerne **Instagram** (gérer les messages et le contenu sur Instagram).
4. Donnez un nom (ex. « Gîtes publication ») et terminez la création.

## 3. Relier le compte @les_iris_de_troo
1. Dans l'app : Instagram > « Configuration de l'API avec connexion Instagram ».
2. Section « Générer des tokens d'accès » : « Ajouter un compte », connectez-vous avec @les_iris_de_troo et acceptez.
3. Notez **l'identifiant du compte Instagram** (un long nombre) affiché à côté du compte.
4. Cliquez sur « Générer un token » et copiez le jeton (valable 60 jours, renouvelé automatiquement ensuite).

Pas besoin de soumettre l'app à Meta : elle ne sert qu'à vos propres comptes.

## 4. Donner ces informations à GitHub
Dépôt gites-instagram > Settings > Secrets and variables > Actions > New repository secret :
- `IG_USER_ID_TROO` : l'identifiant du compte
- `IG_TOKEN_TROO` : le jeton

Pour le renouvellement automatique du jeton, ajoutez aussi `GH_PAT` :
GitHub > Settings (votre profil) > Developer settings > Personal access tokens > Fine-grained tokens >
accès au seul dépôt gites-instagram, permission « Secrets : Read and write ».

## 5. Tester
Onglet Actions > « Publier sur Instagram » > Run workflow (mode test coché).
