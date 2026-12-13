# ============================================================
#   math_023 — CONFIGURATION DU BOT
#   Tu peux tout modifier ici (noms, couleurs, salons, liens).
#   fait par math_0235
# ============================================================

PSEUDO = "math_023"

# Nom que le bot donne au serveur pendant /setup
NOM_SERVEUR = "math_023 • Communauté"

# Image du serveur (photo de profil) — remplace assets/icon.png par la tienne si tu veux
ICONE_SERVEUR = "assets/icon.png"

# Bannière du serveur (mets ton image dans assets/banner.png — il faut le boost niveau 2)
BANNIERE_SERVEUR = "assets/banner.png"

# Couleur principale des messages du bot (violet néon)
COULEUR = 0x9B5CFF

# ---------- Tes réseaux ----------
RESEAUX = {
    "TikTok":  {"emoji": "🎵", "lien": "https://www.tiktok.com/@math_0235"},
    "YouTube": {"emoji": "▶️", "lien": "https://www.youtube.com/@math_023"},
    "Twitch":  {"emoji": "🟣", "lien": "https://www.twitch.tv/math_0235"},
    "Kik":     {"emoji": "💬", "lien": None, "texte": "Pseudo Kik : **math_023**"},
}

# ---------- Rôles (du plus haut au plus bas) ----------
# perms : permissions générales du rôle sur tout le serveur
ROLES = [
    {"key": "fondateur", "name": "👑 Fondateur",     "color": 0xFFC83D, "hoist": True,  "perms": {"administrator": True}},
    {"key": "admin",     "name": "🛡️ Admin",         "color": 0xFF4D4D, "hoist": True,  "perms": {"administrator": True}},
    {"key": "modo",      "name": "⚔️ Modérateur",    "color": 0x3DA5FF, "hoist": True,  "perms": {
        "kick_members": True, "ban_members": True, "moderate_members": True, "manage_messages": True,
        "manage_nicknames": True, "mute_members": True, "deafen_members": True, "move_members": True,
        "view_audit_log": True, "manage_threads": True}},
    {"key": "createur",  "name": "🎬 Créateur",      "color": 0xFF5CC8, "hoist": True,  "perms": {}},
    {"key": "vip",       "name": "💎 VIP",            "color": 0x5CFFE4, "hoist": True,  "perms": {}},
    {"key": "actif",     "name": "🔥 Membre actif",   "color": 0xFF8A3D, "hoist": False, "perms": {}},
    {"key": "membre",    "name": "✅ Membre",         "color": 0x9B5CFF, "hoist": True,  "perms": {}},
    # rôles que les membres se donnent eux-mêmes (salon 🎭・rôles)
    {"key": "tiktok",    "name": "🎵 TikTok",         "color": 0x25F4EE, "hoist": False, "perms": {}},
    {"key": "youtube",   "name": "▶️ YouTube",        "color": 0xFF0000, "hoist": False, "perms": {}},
    {"key": "twitch",    "name": "🟣 Twitch",         "color": 0x9146FF, "hoist": False, "perms": {}},
    {"key": "kik",       "name": "💬 Kik",            "color": 0x82BC23, "hoist": False, "perms": {}},
    {"key": "notif_live",  "name": "🔔 Notif Live",   "color": 0xE0E0E0, "hoist": False, "perms": {}},
    {"key": "notif_video", "name": "🔔 Notif Vidéos", "color": 0xE0E0E0, "hoist": False, "perms": {}},
    {"key": "notif_event", "name": "🔔 Notif Events", "color": 0xE0E0E0, "hoist": False, "perms": {}},
]

# Boutons du salon 🎭・rôles : (clé du rôle, emoji, texte du bouton)
ROLES_AUTO = [
    ("tiktok", "🎵", "TikTok"), ("youtube", "▶️", "YouTube"), ("twitch", "🟣", "Twitch"), ("kik", "💬", "Kik"),
    ("notif_live", "🔴", "Notif Live"), ("notif_video", "🎬", "Notif Vidéos"), ("notif_event", "🎉", "Notif Events"),
]

# ---------- Catégories et salons ----------
# access : "public"  = visible même avant vérification
#          "membres" = visible quand on a le rôle ✅ Membre
#          "vip"     = VIP, Créateurs et staff
#          "staff"   = seulement le staff
# readonly : les membres peuvent lire mais pas écrire
CATEGORIES = [
    {"key": "cat_bienvenue", "name": "📌 BIENVENUE", "access": "public", "readonly": True, "channels": [
        {"key": "stats",      "name": "👥 Membres : 0", "type": "voice", "locked": True},
        {"key": "bienvenue",  "name": "👋・bienvenue",   "topic": "Bienvenue dans la communauté de math_023 !"},
        {"key": "reglement",  "name": "📜・règlement",   "topic": "Lis le règlement avant tout."},
        {"key": "verif",      "name": "✅・vérification", "topic": "Clique sur le bouton pour accéder au serveur.", "verif": True},
        {"key": "reseaux",    "name": "🔗・mes-réseaux", "topic": "Tous les réseaux de math_023."},
        {"key": "roles",      "name": "🎭・rôles",       "topic": "Choisis tes rôles et tes notifications."},
    ]},
    {"key": "cat_infos", "name": "📢 INFOS", "access": "membres", "readonly": True, "channels": [
        {"key": "annonces",   "name": "📢・annonces",        "topic": "Les annonces officielles."},
        {"key": "lives",      "name": "🔴・lives",           "topic": "Notifications des lives."},
        {"key": "videos",     "name": "🎬・nouvelles-vidéos", "topic": "Les nouvelles vidéos TikTok / YouTube."},
        {"key": "events",     "name": "🎉・événements",      "topic": "Concours, events, giveaways."},
    ]},
    {"key": "cat_commu", "name": "💬 COMMUNAUTÉ", "access": "membres", "readonly": False, "channels": [
        {"key": "discussion", "name": "💬・discussion",  "topic": "Parle de tout (dans le respect)."},
        {"key": "memes",      "name": "😂・memes",       "topic": "Les memes c'est ici."},
        {"key": "medias",     "name": "📸・médias",      "topic": "Photos, vidéos, clips.", "slowmode": 10},
        {"key": "gaming",     "name": "🎮・gaming",      "topic": "Jeux vidéo, recherche de mates."},
        {"key": "commandes",  "name": "🤖・commandes",   "topic": "Utilise les commandes des bots ici."},
        {"key": "suggestions","name": "💡・suggestions", "topic": "Tes idées pour le serveur et les vidéos.", "slowmode": 60},
    ]},
    {"key": "cat_creation", "name": "🎥 RÉSEAUX", "access": "membres", "readonly": False, "channels": [
        {"key": "c_tiktok",   "name": "🎵・tiktok",  "topic": "Parle des TikTok de math_023."},
        {"key": "c_youtube",  "name": "▶️・youtube", "topic": "Parle des vidéos YouTube."},
        {"key": "c_twitch",   "name": "🟣・twitch",  "topic": "Parle des lives Twitch."},
        {"key": "c_kik",      "name": "💬・kik",     "topic": "La commu Kik."},
        {"key": "clips",      "name": "✂️・clips",   "topic": "Partage les meilleurs moments des lives.", "slowmode": 15},
    ]},
    {"key": "cat_vocaux", "name": "🔊 VOCAUX", "access": "membres", "readonly": False, "channels": [
        {"key": "v_general",  "name": "🔊 Général",            "type": "voice"},
        {"key": "v_gaming1",  "name": "🎮 Gaming 1",           "type": "voice", "limit": 5},
        {"key": "v_gaming2",  "name": "🎮 Gaming 2",           "type": "voice", "limit": 5},
        {"key": "v_musique",  "name": "🎵 Musique",            "type": "voice"},
        {"key": "v_live",     "name": "🔴 En live avec math_023", "type": "voice", "listen_only": True},
        {"key": "afk",        "name": "💤 AFK",                "type": "voice"},
    ]},
    {"key": "cat_vip", "name": "💎 VIP", "access": "vip", "readonly": False, "channels": [
        {"key": "vip_chat",   "name": "💎・vip-chat", "topic": "Le coin des VIP."},
        {"key": "vip_vocal",  "name": "💎 VIP Vocal", "type": "voice"},
    ]},
    {"key": "cat_support", "name": "🎫 SUPPORT", "access": "membres", "readonly": True, "channels": [
        {"key": "tickets",    "name": "🎫・ouvrir-un-ticket", "topic": "Un problème ? Ouvre un ticket."},
    ]},
    {"key": "cat_staff", "name": "🛡️ STAFF", "access": "staff", "readonly": False, "channels": [
        {"key": "staff_chat", "name": "🛡️・staff-chat", "topic": "Discussion du staff."},
        {"key": "logs",       "name": "📋・logs",       "topic": "Tout ce que fait le bot est noté ici."},
        {"key": "staff_vocal","name": "🛡️ Staff Vocal", "type": "voice"},
    ]},
]

# ---------- Règlement ----------
REGLEMENT = [
    "**1.** Respecte tout le monde : pas d'insultes, de harcèlement, de racisme ni de discrimination.",
    "**2.** Pas de spam, de flood, de majuscules en masse ni de mentions inutiles.",
    "**3.** Pas de pub pour d'autres serveurs ou chaînes sans l'accord du staff.",
    "**4.** Pas de contenu choquant, NSFW, violent ou illégal.",
    "**5.** Pas d'infos perso (les tiennes ou celles des autres).",
    "**6.** Utilise les bons salons pour chaque sujet.",
    "**7.** Pas d'arnaques, de liens louches ni de faux giveaways.",
    "**8.** Les décisions du staff sont à respecter. Un souci ? Ouvre un ticket.",
    "**9.** Respecte les règles de Discord : https://discord.com/terms",
]

# ---------- Modération automatique ----------
AUTOMOD = {
    "bloquer_invitations": True,   # supprime les liens discord.gg des non-staff
    "spam_messages": 5,            # X messages...
    "spam_secondes": 5,            # ...en Y secondes = timeout
    "spam_timeout_minutes": 5,
    "max_mentions": 5,             # au-delà : message supprimé + timeout
    "majuscules_min_longueur": 15, # messages longs en MAJUSCULES supprimés
    "majuscules_pourcent": 80,
    "mots_interdits": [
        # ajoute tes mots ici, en minuscules
        "exemple_mot_interdit",
    ],
}

# Sanctions automatiques selon le nombre d'avertissements
SANCTIONS = {
    3: ("timeout", 60),    # 3 avertissements = muet 1 heure
    5: ("timeout", 1440),  # 5 avertissements = muet 24 heures
    7: ("kick", None),     # 7 avertissements = expulsé
    10: ("ban", None),     # 10 avertissements = banni
}

# Nombre de messages pour devenir "🔥 Membre actif" automatiquement
MESSAGES_MEMBRE_ACTIF = 300
