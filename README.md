# 🤖 math_023 — Bot Discord de la communauté

Bot qui **construit ton serveur Discord de A à Z** avec une seule commande (`/setup`), puis le **modère 24h/24** sur le cloud.

*fait par math_0235*

## Ce que fait `/setup`
- Renomme le serveur (**math_023 • Communauté**) et change sa **photo** (`assets/icon.png`)
- Crée **14 rôles** avec leurs couleurs et permissions : 👑 Fondateur, 🛡️ Admin, ⚔️ Modérateur, 🎬 Créateur, 💎 VIP, 🔥 Membre actif, ✅ Membre, rôles TikTok / YouTube / Twitch / Kik, rôles de notifications
- Crée **8 catégories et 33 salons** (bienvenue, règlement, vérification, réseaux, annonces, lives, vidéos, discussion, memes, vocaux, VIP, tickets, staff, logs...)
- Règle **les permissions de chaque salon** : avant la vérification on ne voit que l'accueil, les salons d'infos sont en lecture seule, le VIP et le staff sont privés...
- Poste le règlement, le bouton de vérification, les boutons de rôles, tes réseaux et le système de tickets
- Active le niveau de vérification, le filtre de contenu, le salon AFK et le compteur de membres

## Modération automatique
Anti-pub (liens discord.gg), anti-spam, anti-mentions en masse, anti-MAJUSCULES, mots interdits, avertissements avec sanctions automatiques (3 = mute 1 h, 5 = mute 24 h, 7 = kick, 10 = ban), logs de tout ce qui se passe.

## Commandes
| Qui | Commandes |
|---|---|
| Tout le monde | `/reseaux` `/aide` |
| Staff | `/warn` `/warns` `/clearwarns` `/mute` `/unmute` `/kick` `/ban` `/unban` `/clear` `/slowmode` `/lock` `/unlock` |
| Contenu | `/annonce` `/live` `/video` `/sondage` |
| Admin | `/setup` (option `reset` = supprime tout avant de reconstruire) |

## Tout modifier
Tout est dans **`config.py`** : nom du serveur, liens de tes réseaux, rôles, salons, règlement, mots interdits, sanctions.
