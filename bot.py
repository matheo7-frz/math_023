# ============================================================
#   math_023 — Bot Discord de la communauté (TikTok / YouTube / Twitch / Kik)
#   Construit le serveur de A à Z avec /setup, puis le modère 24h/24.
#   fait par math_0235
# ============================================================
import os
import re
import json
import time
import asyncio
import datetime as dt
from collections import defaultdict, deque

import discord
from discord import app_commands
from discord.ext import commands
from aiohttp import web

import config as C

TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
if not TOKEN and os.path.exists("token.txt"):          # pour lancer en local
    TOKEN = open("token.txt", encoding="utf-8").read().strip()

DATA_FILE = "data.json"


# ------------------------------------------------------------
# Sauvegarde
# ------------------------------------------------------------
def load_data():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


DATA = load_data()


def save_data():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(DATA, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Sauvegarde impossible :", e)


def gdata(guild_id):
    return DATA.setdefault(str(guild_id), {"roles": {}, "channels": {}, "warns": {}, "messages": {}})


ROLE_NAMES = {r["key"]: r["name"] for r in C.ROLES}
CHAN_NAMES = {c["key"]: c["name"] for cat in C.CATEGORIES for c in cat["channels"]}
CHAN_NAMES.update({cat["key"]: cat["name"] for cat in C.CATEGORIES})


def get_role(guild, key):
    rid = gdata(guild.id)["roles"].get(key)
    role = guild.get_role(rid) if rid else None
    if role is None and key in ROLE_NAMES:          # retrouve le rôle par son nom (après un redémarrage)
        role = discord.utils.get(guild.roles, name=ROLE_NAMES[key])
        if role:
            gdata(guild.id)["roles"][key] = role.id
    return role


def get_chan(guild, key):
    cid = gdata(guild.id)["channels"].get(key)
    ch = guild.get_channel(cid) if cid else None
    if ch is None and key in CHAN_NAMES:
        if key == "stats":
            ch = next((c for c in guild.voice_channels if c.name.startswith("👥 Membres")), None)
        else:
            ch = discord.utils.get(guild.channels, name=CHAN_NAMES[key])
        if ch:
            gdata(guild.id)["channels"][key] = ch.id
    return ch


def is_staff(member):
    if not isinstance(member, discord.Member):
        return False
    if member.guild_permissions.administrator or member.guild_permissions.moderate_members:
        return True
    return any(get_role(member.guild, k) in member.roles for k in ("fondateur", "admin", "modo"))


def embed(title=None, desc=None, color=None):
    e = discord.Embed(title=title, description=desc, color=color or C.COULEUR,
                      timestamp=discord.utils.utcnow())
    e.set_footer(text=f"{C.PSEUDO} • fait par math_0235")
    return e


async def log(guild, title, desc, color=0x2B2D31):
    ch = get_chan(guild, "logs")
    if ch:
        try:
            await ch.send(embed=embed(title, desc, color))
        except discord.HTTPException:
            pass


# ------------------------------------------------------------
# Bot
# ------------------------------------------------------------
intents = discord.Intents.default()
intents.members = True
intents.message_content = True


class Math023(commands.Bot):
    async def setup_hook(self):
        self.add_view(VerifView())
        self.add_view(RoleView())
        self.add_view(TicketView())
        self.add_view(CloseTicketView())
        await start_web()


bot = Math023(command_prefix="!", intents=intents, help_command=None)


# Petit serveur web : permet à Render de garder le bot allumé
async def start_web():
    app = web.Application()

    async def home(_):
        return web.Response(text=f"{C.PSEUDO} est en ligne ✅")

    app.router.add_get("/", home)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", "8080"))
    await web.TCPSite(runner, "0.0.0.0", port).start()
    print(f"Serveur web sur le port {port}")


# ------------------------------------------------------------
# Boutons permanents
# ------------------------------------------------------------
class VerifView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="J'accepte le règlement", emoji="✅", style=discord.ButtonStyle.success,
                       custom_id="m023:verif")
    async def verif(self, inter: discord.Interaction, _):
        role = get_role(inter.guild, "membre")
        if not role:
            return await inter.response.send_message("Le rôle Membre n'existe pas. Un admin doit faire /setup.", ephemeral=True)
        if role in inter.user.roles:
            return await inter.response.send_message("Tu es déjà vérifié 😉", ephemeral=True)
        await inter.user.add_roles(role, reason="Vérification")
        await inter.response.send_message(
            f"Bienvenue dans la commu, {inter.user.mention} ! 🎉 Tu as maintenant accès à tout le serveur.", ephemeral=True)
        await log(inter.guild, "✅ Vérification", f"{inter.user.mention} a accepté le règlement.", 0x43B581)


class RoleView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        for i, (key, emoji, label) in enumerate(C.ROLES_AUTO):
            b = discord.ui.Button(label=label, emoji=emoji, custom_id=f"m023:role:{key}",
                                  style=discord.ButtonStyle.primary if key.startswith("notif") else discord.ButtonStyle.secondary,
                                  row=0 if i < 4 else 1)
            b.callback = self._make(key)
            self.add_item(b)

    @staticmethod
    def _make(key):
        async def cb(inter: discord.Interaction):
            role = get_role(inter.guild, key)
            if not role:
                return await inter.response.send_message("Ce rôle n'existe plus. Un admin doit refaire /setup.", ephemeral=True)
            if role in inter.user.roles:
                await inter.user.remove_roles(role, reason="Rôle auto")
                await inter.response.send_message(f"❌ Rôle **{role.name}** retiré.", ephemeral=True)
            else:
                await inter.user.add_roles(role, reason="Rôle auto")
                await inter.response.send_message(f"✅ Rôle **{role.name}** ajouté !", ephemeral=True)
        return cb


class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ouvrir un ticket", emoji="🎫", style=discord.ButtonStyle.primary, custom_id="m023:ticket")
    async def open_ticket(self, inter: discord.Interaction, _):
        g = inter.guild
        cat = get_chan(g, "cat_support")
        for ch in (cat.text_channels if cat else []):
            if ch.topic and str(inter.user.id) in ch.topic:
                return await inter.response.send_message(f"Tu as déjà un ticket ouvert : {ch.mention}", ephemeral=True)
        ow = {
            g.default_role: discord.PermissionOverwrite(view_channel=False),
            inter.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, attach_files=True, read_message_history=True),
            g.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True),
        }
        for k in ("fondateur", "admin", "modo"):
            r = get_role(g, k)
            if r:
                ow[r] = discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_messages=True)
        name = re.sub(r"[^a-z0-9-]", "", inter.user.name.lower())[:20] or "membre"
        ch = await g.create_text_channel(f"🎫・ticket-{name}", category=cat, overwrites=ow,
                                         topic=f"Ticket de {inter.user} ({inter.user.id})")
        staff = get_role(g, "modo")
        await ch.send(content=f"{inter.user.mention} {staff.mention if staff else ''}",
                      embed=embed("🎫 Ticket ouvert",
                                  "Explique ton problème ici, un membre du staff va te répondre.\n"
                                  "Clique sur **Fermer** quand c'est réglé."),
                      view=CloseTicketView())
        await inter.response.send_message(f"Ton ticket est ouvert : {ch.mention}", ephemeral=True)
        await log(g, "🎫 Ticket ouvert", f"{inter.user.mention} → {ch.mention}")


class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Fermer", emoji="🔒", style=discord.ButtonStyle.danger, custom_id="m023:close")
    async def close(self, inter: discord.Interaction, _):
        ch = inter.channel
        if not (is_staff(inter.user) or (ch.topic and str(inter.user.id) in ch.topic)):
            return await inter.response.send_message("Tu ne peux pas fermer ce ticket.", ephemeral=True)
        await inter.response.send_message("🔒 Le ticket se ferme dans 5 secondes...")
        await log(inter.guild, "🔒 Ticket fermé", f"`{ch.name}` fermé par {inter.user.mention}")
        await asyncio.sleep(5)
        await ch.delete(reason="Ticket fermé")


# ------------------------------------------------------------
# /setup — construction du serveur de A à Z
# ------------------------------------------------------------
def overwrites_for(guild, R, access, readonly, extra=None):
    extra = extra or {}
    ev = guild.default_role
    P = discord.PermissionOverwrite
    staff = [R.get(k) for k in ("fondateur", "admin", "modo") if R.get(k)]
    ow = {}

    # @everyone (pas encore vérifié)
    if access == "public":
        ow[ev] = P(view_channel=True, send_messages=False, add_reactions=False, create_public_threads=False,
                   create_private_threads=False, connect=False, read_message_history=True)
    else:
        ow[ev] = P(view_channel=False)

    can_write = not readonly
    member_like = []
    if access in ("public", "membres"):
        member_like.append(R["membre"])
    if access in ("public", "membres", "vip"):
        member_like += [R["vip"], R["createur"]]
    for r in member_like:
        ow[r] = P(view_channel=True, send_messages=can_write, add_reactions=True, read_message_history=True,
                  connect=True, speak=True, stream=True, use_voice_activation=True,
                  attach_files=can_write, embed_links=can_write)

    if extra.get("verif"):                         # salon vérification : caché une fois vérifié
        ow[R["membre"]] = P(view_channel=False)
    if extra.get("listen_only"):                   # vocal live : on écoute, seuls staff/créateurs parlent
        for r in member_like:
            ow[r].update(speak=False, stream=False)
        ow[R["createur"]] = P(view_channel=True, connect=True, speak=True, stream=True)
    if extra.get("locked"):                        # compteur de membres
        ow[ev] = P(view_channel=True, connect=False)
        for r in member_like:
            ow[r] = P(view_channel=True, connect=False)

    for r in staff:
        ow[r] = P(view_channel=True, send_messages=True, manage_messages=True, read_message_history=True,
                  connect=True, speak=True, stream=True, mute_members=True, move_members=True, mention_everyone=True)
    ow[guild.me] = P(view_channel=True, send_messages=True, manage_channels=True, manage_permissions=True,
                     manage_messages=True, embed_links=True, connect=True, read_message_history=True)
    return ow


async def build_server(inter: discord.Interaction, reset: bool):
    g = inter.guild
    me = g.me
    d = gdata(g.id)
    steps = []

    async def progress(txt):
        steps.append(txt)
        try:
            await inter.edit_original_response(content="🛠️ **Construction du serveur...**\n" + "\n".join(steps[-12:]), view=None)
        except discord.HTTPException:
            pass

    # 1. Nettoyage
    if reset:
        await progress("🧹 Suppression des anciens salons et rôles...")
        for ch in list(g.channels):
            try:
                await ch.delete(reason="math_023 /setup")
            except discord.HTTPException:
                pass
        for role in list(g.roles):
            if role.is_default() or role.managed or role >= me.top_role:
                continue
            try:
                await role.delete(reason="math_023 /setup")
            except discord.HTTPException:
                pass
        d["roles"], d["channels"], d["messages"] = {}, {}, {}

    # 2. Nom, photo et réglages du serveur
    await progress("✏️ Nouveau nom et nouvelle photo du serveur...")
    kwargs = dict(name=C.NOM_SERVEUR,
                  verification_level=discord.VerificationLevel.medium,
                  default_notifications=discord.NotificationLevel.only_mentions,
                  explicit_content_filter=discord.ContentFilter.all_members)
    if os.path.exists(C.ICONE_SERVEUR):
        with open(C.ICONE_SERVEUR, "rb") as f:
            kwargs["icon"] = f.read()
    try:
        await g.edit(**kwargs, reason="math_023 /setup")
    except discord.HTTPException as e:
        await progress(f"⚠️ Réglages du serveur : {e}")
    # Bannière du serveur (Discord l'autorise seulement à partir du boost niveau 2)
    if os.path.exists(C.BANNIERE_SERVEUR):
        if "BANNER" in g.features:
            try:
                with open(C.BANNIERE_SERVEUR, "rb") as f:
                    await g.edit(banner=f.read(), reason="math_023 /setup")
            except discord.HTTPException as e:
                await progress(f"⚠️ Bannière : {e}")
        else:
            await progress("ℹ️ Bannière pas mise : il faut le boost niveau 2 sur le serveur.")

    # 3. @everyone : permissions de base
    base = discord.Permissions(view_channel=True, read_message_history=True, send_messages=True, add_reactions=True,
                               embed_links=True, attach_files=True, use_external_emojis=True, use_external_stickers=True,
                               connect=True, speak=True, stream=True, use_voice_activation=True,
                               use_application_commands=True, change_nickname=True, create_public_threads=True,
                               send_messages_in_threads=True)
    try:
        await g.default_role.edit(permissions=base, reason="math_023 /setup")
    except discord.HTTPException:
        pass

    # 4. Rôles
    await progress("🎭 Création des rôles et de leurs permissions...")
    R = {}
    for spec in C.ROLES:
        role = get_role(g, spec["key"])
        perms = discord.Permissions(**spec["perms"])
        try:
            if role is None:
                role = await g.create_role(name=spec["name"], color=discord.Color(spec["color"]),
                                           hoist=spec["hoist"], mentionable=False, permissions=perms,
                                           reason="math_023 /setup")
            elif role < me.top_role:
                await role.edit(name=spec["name"], color=discord.Color(spec["color"]),
                                hoist=spec["hoist"], permissions=perms)
        except discord.HTTPException as e:
            await progress(f"⚠️ Rôle {spec['name']} : {e}")
        if role:
            R[spec["key"]] = role
            d["roles"][spec["key"]] = role.id
    # ordre des rôles (juste sous le rôle du bot)
    try:
        top = me.top_role.position
        positions = {}
        for i, spec in enumerate(C.ROLES):
            r = R.get(spec["key"])
            if r and r < me.top_role:
                positions[r] = max(1, top - 1 - i)
        await g.edit_role_positions(positions=positions)
    except discord.HTTPException:
        pass

    # 5. Catégories et salons
    for cat_spec in C.CATEGORIES:
        await progress(f"📁 {cat_spec['name']}")
        cat_ow = overwrites_for(g, R, cat_spec["access"], cat_spec["readonly"])
        cat = get_chan(g, cat_spec["key"])
        if cat is None:
            cat = await g.create_category(cat_spec["name"], overwrites=cat_ow, reason="math_023 /setup")
        else:
            await cat.edit(overwrites=cat_ow)
        d["channels"][cat_spec["key"]] = cat.id
        for c in cat_spec["channels"]:
            ow = overwrites_for(g, R, cat_spec["access"], cat_spec["readonly"], c)
            ch = get_chan(g, c["key"])
            try:
                if c.get("type") == "voice":
                    name = f"👥 Membres : {g.member_count}" if c["key"] == "stats" else c["name"]
                    if ch is None:
                        ch = await g.create_voice_channel(name, category=cat, overwrites=ow,
                                                          user_limit=c.get("limit", 0), reason="math_023 /setup")
                    else:
                        await ch.edit(category=cat, overwrites=ow, user_limit=c.get("limit", 0))
                else:
                    if ch is None:
                        ch = await g.create_text_channel(c["name"], category=cat, overwrites=ow, topic=c.get("topic"),
                                                         slowmode_delay=c.get("slowmode", 0), reason="math_023 /setup")
                    else:
                        await ch.edit(category=cat, overwrites=ow, topic=c.get("topic"),
                                      slowmode_delay=c.get("slowmode", 0))
                d["channels"][c["key"]] = ch.id
            except discord.HTTPException as e:
                await progress(f"⚠️ Salon {c['name']} : {e}")
    save_data()

    # 6. Salons système (bienvenue, AFK, mode Communauté)
    await progress("⚙️ Salon de bienvenue, AFK et mode Communauté...")
    try:
        await g.edit(system_channel=get_chan(g, "bienvenue"), afk_channel=get_chan(g, "afk"), afk_timeout=300)
    except discord.HTTPException:
        pass
    try:
        await g.edit(community=True, rules_channel=get_chan(g, "reglement"),
                     public_updates_channel=get_chan(g, "staff_chat"),
                     preferred_locale=discord.Locale.french)
    except Exception:
        pass  # le mode Communauté peut être refusé par Discord, ce n'est pas grave

    # 7. Messages
    await progress("📝 Règlement, vérification, rôles, réseaux, tickets...")
    await post_panels(g)

    # 8. Rôle Fondateur pour le propriétaire
    fondateur = R.get("fondateur")
    for m in {g.owner, inter.user}:
        if m and fondateur and isinstance(m, discord.Member):
            try:
                await m.add_roles(fondateur, R["membre"], reason="Fondateur")
            except discord.HTTPException:
                pass

    save_data()
    await update_stats(g)
    await progress("✅ **Serveur terminé !** Le bot modère maintenant le serveur 24h/24.")
    await log(g, "🛠️ Serveur construit", f"/setup lancé par {inter.user.mention}", C.COULEUR)
    staff = get_chan(g, "staff_chat")
    if staff:
        await staff.send(embed=embed("✅ Serveur prêt",
                                     f"Le serveur a été construit par **{C.PSEUDO}**.\n"
                                     "Commandes staff : `/warn` `/mute` `/unmute` `/kick` `/ban` `/unban` `/clear` "
                                     "`/lock` `/unlock` `/slowmode` `/warns` `/annonce` `/live` `/video` `/sondage`"))


async def post_panels(g):
    async def fresh(key):
        ch = get_chan(g, key)
        if ch:
            try:
                await ch.purge(limit=20, check=lambda m: m.author == g.me)
            except discord.HTTPException:
                pass
        return ch

    ch = await fresh("bienvenue")
    if ch:
        e = embed(f"👋 Bienvenue chez {C.PSEUDO} !",
                  f"Ici c'est le serveur officiel de la communauté **{C.PSEUDO}** "
                  "(TikTok • YouTube • Twitch • Kik).\n\n"
                  f"➡️ Lis le {mention(g, 'reglement')}\n"
                  f"➡️ Valide-le dans {mention(g, 'verif')}\n"
                  f"➡️ Choisis tes rôles dans {mention(g, 'roles')}")
        if g.icon:
            e.set_thumbnail(url=g.icon.url)
        if os.path.exists(C.BANNIERE_SERVEUR):     # ta bannière en grand dans le message d'accueil
            e.set_image(url="attachment://banner.png")
            await ch.send(embed=e, file=discord.File(C.BANNIERE_SERVEUR, filename="banner.png"))
        else:
            await ch.send(embed=e)

    ch = await fresh("reglement")
    if ch:
        await ch.send(embed=embed("📜 Règlement du serveur", "\n\n".join(C.REGLEMENT) +
                                  "\n\n⚠️ Le non-respect du règlement = avertissement, mute, kick ou ban."))

    ch = await fresh("verif")
    if ch:
        await ch.send(embed=embed("✅ Vérification",
                                  "Clique sur le bouton en dessous pour accepter le règlement "
                                  "et débloquer tout le serveur."), view=VerifView())

    ch = await fresh("roles")
    if ch:
        await ch.send(embed=embed("🎭 Choisis tes rôles",
                                  "**Ligne 1** — tu me suis sur quelle plateforme ?\n"
                                  "**Ligne 2** — quelles notifications tu veux recevoir ?\n\n"
                                  "Reclique sur un bouton pour retirer le rôle."), view=RoleView())

    ch = await fresh("reseaux")
    if ch:
        await ch.send(embed=reseaux_embed())

    ch = await fresh("tickets")
    if ch:
        await ch.send(embed=embed("🎫 Support",
                                  "Un souci avec un membre, une question, un signalement ?\n"
                                  "Clique sur le bouton : un salon privé avec le staff va s'ouvrir."), view=TicketView())


def mention(g, key):
    ch = get_chan(g, key)
    return ch.mention if ch else f"#{key}"


def reseaux_embed():
    e = embed(f"🔗 Tous les réseaux de {C.PSEUDO}", "Abonne-toi pour ne rien rater 🔥")
    for name, r in C.RESEAUX.items():
        val = f"[Clique ici]({r['lien']})" if r.get("lien") else r.get("texte", C.PSEUDO)
        e.add_field(name=f"{r['emoji']} {name}", value=val, inline=True)
    return e


class ConfirmSetup(discord.ui.View):
    def __init__(self, reset):
        super().__init__(timeout=60)
        self.reset = reset

    @discord.ui.button(label="Oui, construis le serveur", emoji="🛠️", style=discord.ButtonStyle.success)
    async def yes(self, inter: discord.Interaction, _):
        await inter.response.edit_message(content="🛠️ **Construction du serveur...**", embed=None, view=None)
        try:
            await build_server(inter, self.reset)
        except Exception as e:
            try:
                await inter.edit_original_response(content=f"❌ Erreur pendant /setup : `{e}`\n"
                                                           "Vérifie que le rôle du bot a **Administrateur** et est **tout en haut**.")
            except discord.HTTPException:
                pass
            raise

    @discord.ui.button(label="Annuler", style=discord.ButtonStyle.secondary)
    async def no(self, inter: discord.Interaction, _):
        await inter.response.edit_message(content="Annulé.", embed=None, view=None)


@bot.tree.command(name="setup", description="Construit tout le serveur de A à Z (nom, photo, rôles, salons, permissions)")
@app_commands.describe(reset="Oui = supprime TOUS les salons et rôles actuels avant de reconstruire")
@app_commands.default_permissions(administrator=True)
@app_commands.guild_only()
async def setup_cmd(inter: discord.Interaction, reset: bool = False):
    if not inter.user.guild_permissions.administrator:
        return await inter.response.send_message("Seul un administrateur peut faire ça.", ephemeral=True)
    if not inter.guild.me.guild_permissions.administrator:
        return await inter.response.send_message("❌ Le bot doit avoir la permission **Administrateur**.", ephemeral=True)
    txt = (f"Je vais renommer le serveur en **{C.NOM_SERVEUR}**, changer sa photo, créer "
           f"**{len(C.ROLES)} rôles**, **{len(C.CATEGORIES)} catégories** et "
           f"**{sum(len(c['channels']) for c in C.CATEGORIES)} salons** avec toutes les permissions.")
    if reset:
        txt += "\n\n⚠️ **reset = Oui** : tous les salons et rôles actuels vont être SUPPRIMÉS."
    await inter.response.send_message(embed=embed("🛠️ Construire le serveur ?", txt), view=ConfirmSetup(reset), ephemeral=True)


# ------------------------------------------------------------
# Avertissements et sanctions
# ------------------------------------------------------------
async def add_warn(guild, member, reason, by):
    d = gdata(guild.id)["warns"]
    lst = d.setdefault(str(member.id), [])
    lst.append({"raison": reason, "par": str(by), "date": int(time.time())})
    save_data()
    n = len(lst)
    try:
        await member.send(embed=embed(f"⚠️ Avertissement sur {guild.name}",
                                      f"Raison : **{reason}**\nTu as maintenant **{n}** avertissement(s).", 0xFFAA00))
    except discord.HTTPException:
        pass
    await log(guild, "⚠️ Avertissement", f"{member.mention} — {reason}\nPar : {by} • Total : **{n}**", 0xFFAA00)
    if n in C.SANCTIONS:
        action, minutes = C.SANCTIONS[n]
        try:
            if action == "timeout":
                await member.timeout(dt.timedelta(minutes=minutes), reason=f"{n} avertissements")
            elif action == "kick":
                await member.kick(reason=f"{n} avertissements")
            elif action == "ban":
                await member.ban(reason=f"{n} avertissements", delete_message_days=0)
            await log(guild, "🔨 Sanction automatique", f"{member.mention} → **{action}** ({n} avertissements)", 0xFF4D4D)
        except discord.HTTPException:
            pass
    return n


# ------------------------------------------------------------
# Modération automatique
# ------------------------------------------------------------
INVITE_RE = re.compile(r"(discord\.gg|discord(app)?\.com/invite)/\S+", re.I)
spam_tracker = defaultdict(lambda: deque(maxlen=20))


@bot.event
async def on_message(msg: discord.Message):
    if msg.author.bot or not msg.guild or not isinstance(msg.author, discord.Member):
        return
    g, m = msg.guild, msg.author

    # compteur de messages -> Membre actif
    if C.MESSAGES_MEMBRE_ACTIF:
        counts = gdata(g.id).setdefault("messages", {})
        counts[str(m.id)] = counts.get(str(m.id), 0) + 1
        if counts[str(m.id)] == C.MESSAGES_MEMBRE_ACTIF:
            r = get_role(g, "actif")
            if r:
                try:
                    await m.add_roles(r, reason="Membre actif")
                    await msg.channel.send(f"🔥 {m.mention} devient **Membre actif** ! GG")
                except discord.HTTPException:
                    pass
        if counts[str(m.id)] % 25 == 0:
            save_data()

    if is_staff(m):
        return
    A = C.AUTOMOD
    text = msg.content
    low = text.lower()

    async def punish(reason, timeout_min=None):
        try:
            await msg.delete()
        except discord.HTTPException:
            pass
        try:
            await msg.channel.send(f"🚫 {m.mention}, {reason}", delete_after=6)
        except discord.HTTPException:
            pass
        if timeout_min:
            try:
                await m.timeout(dt.timedelta(minutes=timeout_min), reason=reason)
            except discord.HTTPException:
                pass
        await add_warn(g, m, reason, bot.user)

    if A["bloquer_invitations"] and INVITE_RE.search(text):
        return await punish("pas de pub pour d'autres serveurs.")
    if any(w and w in low for w in A["mots_interdits"]):
        return await punish("ce mot est interdit ici.")
    if len(msg.mentions) + len(msg.role_mentions) >= A["max_mentions"]:
        return await punish("trop de mentions.", A["spam_timeout_minutes"])
    letters = [c for c in text if c.isalpha()]
    if len(letters) >= A["majuscules_min_longueur"] and \
            sum(c.isupper() for c in letters) * 100 / len(letters) >= A["majuscules_pourcent"]:
        return await punish("évite d'écrire tout en MAJUSCULES.")

    now = time.time()
    dq = spam_tracker[(g.id, m.id)]
    dq.append(now)
    if len([t for t in dq if now - t <= A["spam_secondes"]]) >= A["spam_messages"]:
        dq.clear()
        try:
            await msg.channel.purge(limit=15, check=lambda x: x.author.id == m.id, after=discord.utils.utcnow() - dt.timedelta(seconds=15))
        except discord.HTTPException:
            pass
        return await punish("stop le spam.", A["spam_timeout_minutes"])


# ------------------------------------------------------------
# Événements
# ------------------------------------------------------------
async def update_stats(g):
    ch = get_chan(g, "stats")
    if ch:
        humains = sum(1 for m in g.members if not m.bot) or g.member_count
        try:
            await ch.edit(name=f"👥 Membres : {humains}")
        except discord.HTTPException:
            pass


async def sync_guild(g):
    try:
        bot.tree.copy_global_to(guild=g)
        await bot.tree.sync(guild=g)
    except discord.HTTPException as e:
        print("Sync impossible :", g.name, e)


@bot.event
async def on_ready():
    print(f"✅ Connecté en tant que {bot.user} sur {len(bot.guilds)} serveur(s)")
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching,
                                                        name=f"la commu de {C.PSEUDO} 👀"))
    for g in bot.guilds:
        await sync_guild(g)
        await update_stats(g)


@bot.event
async def on_guild_join(g):
    await sync_guild(g)


@bot.event
async def on_member_join(m: discord.Member):
    g = m.guild
    ch = get_chan(g, "bienvenue")
    if ch and not m.bot:
        e = embed(f"🎉 Bienvenue {m.display_name} !",
                  f"{m.mention} vient de rejoindre la commu de **{C.PSEUDO}** !\n"
                  f"Tu es le membre n°**{g.member_count}**.\n\n"
                  f"➡️ Va dans {mention(g, 'verif')} pour débloquer le serveur.")
        e.set_thumbnail(url=m.display_avatar.url)
        try:
            await ch.send(content=m.mention, embed=e)
        except discord.HTTPException:
            pass
    age = (discord.utils.utcnow() - m.created_at).days
    await log(g, "📥 Arrivée", f"{m.mention} ({m}) • compte créé il y a **{age} jours**"
              + (" ⚠️ compte très récent" if age < 3 else ""), 0x43B581)
    await update_stats(g)


@bot.event
async def on_member_remove(m: discord.Member):
    await log(m.guild, "📤 Départ", f"{m} ({m.id}) a quitté le serveur.", 0x747F8D)
    await update_stats(m.guild)


@bot.event
async def on_message_delete(msg: discord.Message):
    if msg.guild and not msg.author.bot and msg.content:
        await log(msg.guild, "🗑️ Message supprimé",
                  f"**Auteur :** {msg.author.mention}\n**Salon :** {msg.channel.mention}\n>>> {msg.content[:1500]}", 0xFF4D4D)


@bot.event
async def on_message_edit(before: discord.Message, after: discord.Message):
    if before.guild and not before.author.bot and before.content != after.content:
        await log(before.guild, "✏️ Message modifié",
                  f"**Auteur :** {before.author.mention} • {after.channel.mention}\n"
                  f"**Avant :** {before.content[:700]}\n**Après :** {after.content[:700]}", 0xFFAA00)


# ------------------------------------------------------------
# Commandes du staff
# ------------------------------------------------------------
mod = app_commands.default_permissions(moderate_members=True)


async def staff_only(inter):
    if not is_staff(inter.user):
        await inter.response.send_message("Commande réservée au staff.", ephemeral=True)
        return False
    return True


@bot.tree.command(name="warn", description="Donner un avertissement")
@mod
@app_commands.guild_only()
async def warn_cmd(inter: discord.Interaction, membre: discord.Member, raison: str):
    if not await staff_only(inter):
        return
    n = await add_warn(inter.guild, membre, raison, inter.user)
    await inter.response.send_message(f"⚠️ {membre.mention} averti ({n} au total). Raison : {raison}")


@bot.tree.command(name="warns", description="Voir les avertissements d'un membre")
@mod
@app_commands.guild_only()
async def warns_cmd(inter: discord.Interaction, membre: discord.Member):
    if not await staff_only(inter):
        return
    lst = gdata(inter.guild.id)["warns"].get(str(membre.id), [])
    if not lst:
        return await inter.response.send_message(f"{membre.mention} n'a aucun avertissement ✅", ephemeral=True)
    txt = "\n".join(f"**{i+1}.** {w['raison']} — <t:{w['date']}:R> par {w['par']}" for i, w in enumerate(lst[-15:]))
    await inter.response.send_message(embed=embed(f"⚠️ Avertissements de {membre.display_name} ({len(lst)})", txt), ephemeral=True)


@bot.tree.command(name="clearwarns", description="Effacer les avertissements d'un membre")
@mod
@app_commands.guild_only()
async def clearwarns_cmd(inter: discord.Interaction, membre: discord.Member):
    if not await staff_only(inter):
        return
    gdata(inter.guild.id)["warns"].pop(str(membre.id), None)
    save_data()
    await inter.response.send_message(f"✅ Avertissements de {membre.mention} effacés.", ephemeral=True)
    await log(inter.guild, "🧽 Avertissements effacés", f"{membre.mention} par {inter.user.mention}")


@bot.tree.command(name="mute", description="Rendre un membre muet (timeout)")
@mod
@app_commands.guild_only()
@app_commands.describe(minutes="Durée en minutes (max 40320 = 28 jours)")
async def mute_cmd(inter: discord.Interaction, membre: discord.Member, minutes: app_commands.Range[int, 1, 40320],
                   raison: str = "Aucune raison"):
    if not await staff_only(inter):
        return
    await membre.timeout(dt.timedelta(minutes=minutes), reason=raison)
    await inter.response.send_message(f"🔇 {membre.mention} est muet pendant **{minutes} min**. Raison : {raison}")
    await log(inter.guild, "🔇 Mute", f"{membre.mention} • {minutes} min • {raison}\nPar {inter.user.mention}", 0xFFAA00)


@bot.tree.command(name="unmute", description="Enlever le mute d'un membre")
@mod
@app_commands.guild_only()
async def unmute_cmd(inter: discord.Interaction, membre: discord.Member):
    if not await staff_only(inter):
        return
    await membre.timeout(None)
    await inter.response.send_message(f"🔊 {membre.mention} peut de nouveau parler.")
    await log(inter.guild, "🔊 Unmute", f"{membre.mention} par {inter.user.mention}", 0x43B581)


@bot.tree.command(name="kick", description="Expulser un membre")
@mod
@app_commands.guild_only()
async def kick_cmd(inter: discord.Interaction, membre: discord.Member, raison: str = "Aucune raison"):
    if not await staff_only(inter):
        return
    if membre.top_role >= inter.user.top_role and inter.user != inter.guild.owner:
        return await inter.response.send_message("Tu ne peux pas expulser quelqu'un de ton rang ou au-dessus.", ephemeral=True)
    await membre.kick(reason=raison)
    await inter.response.send_message(f"👢 {membre} a été expulsé. Raison : {raison}")
    await log(inter.guild, "👢 Kick", f"{membre} • {raison}\nPar {inter.user.mention}", 0xFF4D4D)


@bot.tree.command(name="ban", description="Bannir un membre")
@mod
@app_commands.guild_only()
async def ban_cmd(inter: discord.Interaction, membre: discord.Member, raison: str = "Aucune raison"):
    if not await staff_only(inter):
        return
    if membre.top_role >= inter.user.top_role and inter.user != inter.guild.owner:
        return await inter.response.send_message("Tu ne peux pas bannir quelqu'un de ton rang ou au-dessus.", ephemeral=True)
    await membre.ban(reason=raison, delete_message_days=1)
    await inter.response.send_message(f"🔨 {membre} a été banni. Raison : {raison}")
    await log(inter.guild, "🔨 Ban", f"{membre} ({membre.id}) • {raison}\nPar {inter.user.mention}", 0xFF0000)


@bot.tree.command(name="unban", description="Débannir quelqu'un avec son ID")
@mod
@app_commands.guild_only()
async def unban_cmd(inter: discord.Interaction, user_id: str):
    if not await staff_only(inter):
        return
    try:
        user = await bot.fetch_user(int(user_id))
        await inter.guild.unban(user)
    except (ValueError, discord.HTTPException):
        return await inter.response.send_message("ID introuvable ou personne pas bannie.", ephemeral=True)
    await inter.response.send_message(f"✅ {user} a été débanni.")
    await log(inter.guild, "✅ Unban", f"{user} par {inter.user.mention}", 0x43B581)


@bot.tree.command(name="clear", description="Supprimer des messages dans ce salon")
@mod
@app_commands.guild_only()
async def clear_cmd(inter: discord.Interaction, nombre: app_commands.Range[int, 1, 200],
                    membre: discord.Member = None):
    if not await staff_only(inter):
        return
    await inter.response.defer(ephemeral=True)
    deleted = await inter.channel.purge(limit=nombre, check=(lambda m: m.author == membre) if membre else None)
    await inter.followup.send(f"🧹 {len(deleted)} message(s) supprimé(s).", ephemeral=True)
    await log(inter.guild, "🧹 Clear", f"{len(deleted)} messages dans {inter.channel.mention} par {inter.user.mention}")


@bot.tree.command(name="slowmode", description="Mode lent dans ce salon (0 = désactivé)")
@mod
@app_commands.guild_only()
async def slowmode_cmd(inter: discord.Interaction, secondes: app_commands.Range[int, 0, 21600]):
    if not await staff_only(inter):
        return
    await inter.channel.edit(slowmode_delay=secondes)
    await inter.response.send_message(f"🐢 Mode lent : **{secondes} s**." if secondes else "🐢 Mode lent désactivé.")


async def set_lock(inter, locked):
    if not await staff_only(inter):
        return
    for key in ("membre", "vip", "createur"):
        r = get_role(inter.guild, key)
        if r:
            ow = inter.channel.overwrites_for(r)
            ow.send_messages = not locked
            await inter.channel.set_permissions(r, overwrite=ow)
    await inter.response.send_message("🔒 Salon verrouillé." if locked else "🔓 Salon déverrouillé.")
    await log(inter.guild, "🔒 Lock" if locked else "🔓 Unlock", f"{inter.channel.mention} par {inter.user.mention}")


@bot.tree.command(name="lock", description="Verrouiller ce salon")
@mod
@app_commands.guild_only()
async def lock_cmd(inter: discord.Interaction):
    await set_lock(inter, True)


@bot.tree.command(name="unlock", description="Déverrouiller ce salon")
@mod
@app_commands.guild_only()
async def unlock_cmd(inter: discord.Interaction):
    await set_lock(inter, False)


# ------------------------------------------------------------
# Commandes pour la communauté (annonces, lives, vidéos)
# ------------------------------------------------------------
@bot.tree.command(name="annonce", description="Publier une annonce dans 📢・annonces")
@mod
@app_commands.guild_only()
async def annonce_cmd(inter: discord.Interaction, titre: str, message: str, ping_everyone: bool = False):
    if not await staff_only(inter):
        return
    ch = get_chan(inter.guild, "annonces")
    if not ch:
        return await inter.response.send_message("Salon annonces introuvable. Fais /setup.", ephemeral=True)
    await ch.send(content="@everyone" if ping_everyone else None, embed=embed(f"📢 {titre}", message.replace("\\n", "\n")),
                  allowed_mentions=discord.AllowedMentions(everyone=ping_everyone))
    await inter.response.send_message(f"✅ Annonce publiée dans {ch.mention}", ephemeral=True)


@bot.tree.command(name="live", description="Prévenir la commu que tu es en live")
@mod
@app_commands.guild_only()
@app_commands.choices(plateforme=[app_commands.Choice(name=n, value=n) for n in C.RESEAUX])
async def live_cmd(inter: discord.Interaction, plateforme: app_commands.Choice[str], titre: str):
    if not await staff_only(inter):
        return
    ch = get_chan(inter.guild, "lives")
    r = C.RESEAUX[plateforme.value]
    role = get_role(inter.guild, "notif_live")
    e = embed(f"🔴 {C.PSEUDO} est EN LIVE sur {plateforme.value} !", f"**{titre}**\n\n" +
              (f"👉 [Rejoindre le live]({r['lien']})" if r.get("lien") else r.get("texte", "")), 0xFF0000)
    await ch.send(content=role.mention if role else None, embed=e,
                  allowed_mentions=discord.AllowedMentions(roles=True))
    await inter.response.send_message("✅ Notification de live envoyée !", ephemeral=True)


@bot.tree.command(name="video", description="Annoncer une nouvelle vidéo")
@mod
@app_commands.guild_only()
@app_commands.choices(plateforme=[app_commands.Choice(name=n, value=n) for n in C.RESEAUX])
async def video_cmd(inter: discord.Interaction, plateforme: app_commands.Choice[str], lien: str, titre: str):
    if not await staff_only(inter):
        return
    ch = get_chan(inter.guild, "videos")
    role = get_role(inter.guild, "notif_video")
    await ch.send(content=f"{role.mention if role else ''} 🎬 **Nouvelle vidéo {plateforme.value} : {titre}**\n{lien}",
                  allowed_mentions=discord.AllowedMentions(roles=True))
    await inter.response.send_message("✅ Vidéo annoncée !", ephemeral=True)


@bot.tree.command(name="sondage", description="Créer un sondage (oui / non)")
@mod
@app_commands.guild_only()
async def sondage_cmd(inter: discord.Interaction, question: str):
    if not await staff_only(inter):
        return
    await inter.response.send_message(embed=embed("📊 Sondage", f"**{question}**\n\n👍 Oui  •  👎 Non"))
    msg = await inter.original_response()
    await msg.add_reaction("👍")
    await msg.add_reaction("👎")


@bot.tree.command(name="reseaux", description="Afficher les réseaux de math_023")
@app_commands.guild_only()
async def reseaux_cmd(inter: discord.Interaction):
    await inter.response.send_message(embed=reseaux_embed())


@bot.tree.command(name="aide", description="Liste des commandes du bot")
async def aide_cmd(inter: discord.Interaction):
    await inter.response.send_message(embed=embed(
        f"🤖 Commandes de {C.PSEUDO}",
        "**Tout le monde :** `/reseaux` `/aide`\n\n"
        "**Staff :** `/warn` `/warns` `/clearwarns` `/mute` `/unmute` `/kick` `/ban` `/unban` "
        "`/clear` `/slowmode` `/lock` `/unlock`\n\n"
        "**Contenu :** `/annonce` `/live` `/video` `/sondage`\n\n"
        "**Admin :** `/setup` — construit tout le serveur de A à Z"), ephemeral=True)


@bot.tree.error
async def on_app_error(inter: discord.Interaction, error):
    txt = "❌ Je n'ai pas la permission de faire ça (mon rôle doit être tout en haut)." \
        if isinstance(getattr(error, "original", error), discord.Forbidden) else f"❌ Erreur : `{error}`"
    try:
        if inter.response.is_done():
            await inter.followup.send(txt, ephemeral=True)
        else:
            await inter.response.send_message(txt, ephemeral=True)
    except discord.HTTPException:
        pass
    print("Erreur commande :", error)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("❌ Il manque le token : ajoute la variable DISCORD_TOKEN (sur Render) ou crée token.txt (en local).")
    bot.run(TOKEN)
