import os
import asyncio
import socket
import discord
import psycopg
import math
from datetime import datetime, timezone, date
from random import randint, choice
from discord.ext import commands
from dotenv import load_dotenv
from typing import Optional

from buttons import *
from button_functions import *
from gubby_games_functions_simple import *
from gubby_games_functions_complex import *
from battle import *
from other_functions import *

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
conn_info = os.getenv("DB_CONNECTION")
print(conn_info)

conn=psycopg.connect(conn_info)
cur=conn.cursor()

intents = discord.Intents.default()
intents.message_content = True

word_accepted_endings = [" ", ".", ":", ";", ",", "?", "!", "-", ")", '"', "'", "}", "]", "~", "=", "+"]
word_accepted_prefixes = [" ", "-", "~", "(", "[", "{", "=", "+", ]

ver = "z1.0.7"

# cur.execute("SELECT u.username, MIN(g.attack) FROM users_gubbies ug JOIN users u ON u.id=ug.user_id JOIN gubbies g ON g.id=ug.gubby_id GROUP BY u.username")
# all_rows = cur.fetchall()
# for user in all_rows:
#    print(user)

# MAKE SURE TO REMOVE THIS COMMENT PLEASE WHEN YOU PUBLISH
"""
cur.execute("UPDATE battle_status SET status = 'not battle'")
conn.commit()
cur.execute("DELETE FROM battle_effects")
conn.commit()
cur.execute("DELETE FROM ongoing_battles")
conn.commit()
"""

# help message
class Help(commands.HelpCommand):
    def __init__(self):
        super().__init__()
        self.command_attrs = {'help': 'zh0wz d1z m3zz4g3!!!'}
    async def send_bot_help(self, mapping):
        embed = discord.Embed(title="c0mm4nd h3lp!!!", color=gubbycolour)
        commands_list = sorted(self.context.bot.commands, key=lambda cmd: cmd.name)
        for command in commands_list:
            if command.hidden:
                continue
            embed.add_field(name="z!"+command.name, value=command.short_doc or "n0 g1v3n d3zcr1pt10n...", inline=False)
        await self.context.message.reply(embed=embed)

    async def send_command_help(self, command):
        embed = discord.Embed(title=f"z!{command.name}", description=command.help or "n0 g1v3n d3zcr1pt10n...", color=gubbycolour)
        await self.context.message.reply(embed=embed)

    async def send_cog_help(self, cog):
        return

    async def send_group_help(self, group):
        return

# bot stuff
bot = commands.Bot(command_prefix="z!", intents=intents, help_command=Help())

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}", flush=True)
    # Let systemd count a deployment as started only after Discord is ready.
    notify_socket = os.getenv("NOTIFY_SOCKET")
    if notify_socket:
        if notify_socket.startswith("@"):
            notify_socket = "\0" + notify_socket[1:]
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as client:
            client.connect(notify_socket)
            client.sendall(b"READY=1")

    await bot.change_presence(status=discord.Status.online, activity=discord.CustomActivity(name=f'<3 {get_username(get_loyalty())} ^_^'))

# z!trans functions
def check_for_word(message, index, word, allow_s=False):
    message = message.lower()
    word = word.lower()
    is_seperate = True
    if index > len(message) - len(word):
        is_seperate = False
    if message[index:index+len(word)] == word:
        if index == len(message) - len(word):
            is_seperate = True
        elif message[index+len(word)] in word_accepted_endings:
            is_seperate = True
        elif allow_s and message[index+len(word)] == "s":
            if index == (len(message) - len(word)) - 1:
                is_seperate = True
            elif message[index+len(word)+1] in word_accepted_endings:
                is_seperate = True
            else:
                is_seperate = False
        else:
            is_seperate = False
    else:
        is_seperate = False
    if is_seperate:
        if index != 0:
            if message[index-1] not in word_accepted_prefixes:
                is_seperate = False
    return is_seperate

def z1ll1fy(m3zz4g3, add_flair=True):
    z1ll1f13d = ""
    r4nd0m_numb3rr = randint(1, 15)
    match r4nd0m_numb3rr:
        case 1:
            fl41r = ":3"
        case 2:
            fl41r = ":p"
        case 3:
            fl41r = ">_<"
        case 4:
            fl41r = "^_^"
        case 5:
            fl41r = ">:3"
        case 6:
            fl41r = "XP"
        case 7:
            fl41r = "X3"
        case 8:
            fl41r = ">:P"
        case 9:
            fl41r = ":P"
        case 10:
            fl41r = ">:p"
        case 11:
            r4nd0m_numb3rr_2 = randint(1, 4)
            match r4nd0m_numb3rr_2:
                case 1:
                    fl41r = "o_o"
                case 2:
                    fl41r = "o_O"
                case 3:
                    fl41r = "O_o"
                case 4:
                    fl41r = "O_O"
        case 12:
            fl41r = ";3"
        case 13:
            fl41r = "> ~ <"
        case 14:
            fl41r = "> - <"
        case 15:
            fl41r = "^ ~ ^"
        case 15:
            fl41r = "^ - ^"
    i = 0
    while i < len(m3zz4g3):
        ch4r4ct3rr = m3zz4g3[i].lower()
        match ch4r4ct3rr:
            case "a":
                ch4r4ct3rr = "4"
            case "e":
                ch4r4ct3rr = "3"
            case "i":
                ch4r4ct3rr = "1"
            case "o":
                ch4r4ct3rr = "0"
            case "s":
                ch4r4ct3rr = "z"
        if check_for_word(m3zz4g3, i, "to"):
            ch4r4ct3rr = "2"
            i += 1
        if check_for_word(m3zz4g3, i, "too"):
            ch4r4ct3rr = "2"
            i += 2
        if check_for_word(m3zz4g3, i, "the"):
            ch4r4ct3rr = "d4"
            i += 2
        if check_for_word(m3zz4g3, i, "gubby", True):
            ch4r4ct3rr = "gubb3h"
            i += 4
        if check_for_word(m3zz4g3, i, "that", True):
            ch4r4ct3rr = "d4t"
            i += 3
        if check_for_word(m3zz4g3, i, "this", True):
            ch4r4ct3rr = "d1z"
            i += 3
        if check_for_word(m3zz4g3, i, "baby", True):
            ch4r4ct3rr = "b3b3h"
            i += 3
        if check_for_word(m3zz4g3, i, "what", True):
            ch4r4ct3rr = "w4t"
            i += 3 
        if check_for_word(m3zz4g3, i, "me", True):
            ch4r4ct3rr = "m3h"
            i += 1           
        z1ll1f13d = z1ll1f13d + ch4r4ct3rr
        i += 1
    if add_flair:
        z1ll1f13d = z1ll1f13d + " " + fl41r
    return(z1ll1f13d)

# commands
@bot.command()
async def trans(msg):
    """1 w1ll tr4nzl4t3 n*rm4l t3xt 1nt0 z1lly t3xt!!
    
    `z!trans` (m4k3 zur3 t0 r3ply t0 4 m3zz4g3!)"""

    if msg.message.reference and msg.message.reference.message_id:
        try:
            replied_message = await msg.channel.fetch_message(msg.message.reference.message_id)
            z1llyt3xt = z1ll1fy(str(replied_message.content))
            await msg.reply(z1llyt3xt)
            if msg.message.reference.resolved.author.name not in [msg.author.name, bot.user.name]:
                change_balance(msg.author.name, 2)
        except discord.NotFound:
            print("d3l3t3d...")
        except discord.HTTPException:
            print("f41l3d t0 f3tch m3zz4g3...")
    else:
        await msg.reply("y0u d1dn't r3ply t0 4nyth1ng... :p")

@bot.command()
async def sing(msg, *args):
    """1 w1ll z1ng 4 z0ng f0r y0u!!!
    
    `z!sing [song]`/`z!sing [song] [verse]` (uz3 opt10n 1 t0 z1ng 4 rand0m v3rz3 fr0m 4 z0ng,
    4nd uz3 opt10n 2 t0 z1ng 4 z3l3ct v3rze!!!)"""
    if len(args) == 0:
        await msg.reply("r3m3mb3r, z!sing g03z l1k3 `z!sing [song] [verse]` 0r `z!sing [song]`...")
        return
    valid_verses = set()
    cur.execute('SELECT verse FROM songs')
    for verse in cur.fetchall():
        valid_verses.add(verse[0])
    valid_verses.add('random')
    try:
        if args[-1].lower() in valid_verses:
            verse = args[-1].lower()
            song = " ".join(args[0:-1]).lower()
        elif " ".join([args[-2], args[-1]]).lower() in valid_verses:
            verse = " ".join([args[-2], args[-1]]).lower()
            song = " ".join(args[0:-2]).lower()
        else:
            verse = 'random'
            song = " ".join(args).lower()
    except IndexError:
        verse = 'random'
        song = " ".join(args).lower()

    cur.execute('SELECT id FROM songs WHERE name = %s', (song,))
    if not cur.fetchone():
        await msg.reply("z0rry, but 1 d0n't kn0w d4t z0ng... O_o")
        return

    if verse == 'random':
        cur.execute('SELECT verse FROM songs WHERE name = %s', (song,))
        verse = choice(cur.fetchall())[0]
    
    cur.execute('SELECT lyrics FROM songs WHERE name = %s AND verse = %s', (song, verse))
    lyrics = cur.fetchone()

    if not lyrics:
        lyrics = f"z0rry, 1 kn0w {song} but 1 d0nt kn0w d4t v3rz3... o_O"
    else:
        lyrics = lyrics[0]
    
    await msg.reply(lyrics)
    change_balance(msg.author.name, 1, True)

@bot.command()
async def pet(msg):
    """p3t m3h!!!!
    
    `z!pet` (d4tz 1t!)"""
    choice = randint(1, 13)
    match choice:
        case 1:
            reply = ":3"
        case 2:
            reply = "m3w :3"
        case 3:
            reply = "1 l1k3 g3tt1ng p3t ^_^"
        case 4:
            reply = "ny4h :3"
        case 5:
            reply = "th4nkz > ~ <"
        case 6:
            reply = "m30w :p"
        case 7:
            reply = "mrrp :3"
        case 8:
            reply = "m3w! >:3"
        case 9:
            reply = "th4nkz f0r d4 p3tz!! ^_^"
        case 10:
            reply = "my4h.. ;3"
        case 11:
            reply = "gubb3h l0v3z y0u!! <3 :D"
        case 12:
            reply = ":D"
        case 13:
            reply = "purrr :3"
    await msg.reply(reply)
    change_balance(msg.author.name, 3, True)

@bot.command()
async def version(msg):
    """zhowz d4 curr3nt v3rz10n!!
    
    `z!version` (d4tz 1t!)"""
    await msg.reply(f'curr3tly 0n v3rz10n {ver}, m3w! :3')

@bot.command()
async def changelog(msg, *args):
    """zh0wz d4 ch4ng3l0g f0r 4 g1v3n upd4t3!!!
    
    `z!changelog [version]` (v3rz10n d3f4ultz t0 d4 curr3nt v3rz10n 1f n0t z3t!!)"""
    if len(args) == 0:
        requested_version = ver
    else:
        requested_version = args[0].strip().lower()
    reply = f'ch4ng3l0g f0r upd4t3 {requested_version}:\n'
    cur.execute('SELECT changelog FROM changelogs WHERE update = %s', (requested_version,))
    changelog = cur.fetchone()
    if not changelog:
        reply = "1nv4l1d v3rz10n, z0rry..."
    else:
        reply += changelog[0]
    if len(reply) <= 650:
        await msg.reply(reply)
    else:
        await msg.author.send(reply)

@bot.command(hidden=True, name="9xomer")
async def xomer(msg):
    """z9xomer"""
    user_sent = msg.author.name
    if user_sent == "z9xomer":
        reply = "h3ll0 z9, m3w! :3"
        change_balance("z9xomer", 67)
    else:
        reply = "l4rp."
    await msg.reply(reply)

@bot.command()
async def balance(msg, *args):
    """ch3ckz 4 uz3rz b4l4nc3!!
    
    `z!balance [user]` (uz3r d3f4ultz t0 y0u 1f y0u d0nt z3t 1t!!)"""
    if not args:
        target = msg.author.name
    else:
        target = " ".join(args)
    balance = get_user_balance(target)
    if not balance:
        balance = 0
    if target == msg.author.name:
        reply = f"y0u h4v3 {balance}ƶ 1n y0ur w4ll3t :3"
    else:
        reply = f"{target} h4z {balance}ƶ 1n th31r w4ll3t :3"
    await msg.reply(reply)

@bot.command()
async def stats(msg, *args):
    """ch3ckz zt4tz 0f 4 gubb3h!!! :P
    
    `z!stats [gubby_id]/[gubby_name]` (gubby 1d c4n b3 f0und n3xt t0 4 gubb3h wh3n uz1ng z!gubbies!!!)"""
    gubby_name = " ".join(args).lower()
    _id = is_int(gubby_name)
    if not _id:
        stats = get_stats_from_gubby_name(gubby_name)
    else:
        stats = get_all_stats_from_gubby_id(gubby_name, msg.author.name)
    if stats == False:
        await msg.reply("z0rry, 1 d0nt kn0w d4t gubb3h...")
        return

    emoji1 = get_type_emoji(stats[2])
    emoji2 = get_type_emoji(stats[3])

    if not emoji2:
        emojis = f"<:{emoji1[0]}:{emoji1[1]}>"
    else:
        emojis = f"<:{emoji1[0]}:{emoji1[1]}><:{emoji2[0]}:{emoji2[1]}>"

    embed = discord.Embed(title=f"zt4tz 0f <:{stats[13]}:{stats[12]}> {stats[0]}", color=gubbycolour)
    embed.add_field(name="typ3", value=emojis, inline=False)
    embed.add_field(name="r4r1ty", value=f"{icon_emoji(stats[1].lower())} {stats[1]}", inline=False)
    embed.add_field(name="b4z3 c0zt", value=f"{stats[4]}ƶ", inline=False)
    if not _id:
        embed.add_field(name="ƶ pr0duct10n r4t3", value=f"{stats[5]}ƶ/h", inline=False)
        embed.add_field(name=f"{icon_emoji('hp')} hp", value=stats[6], inline=False)
        embed.add_field(name=f"{icon_emoji('atk')} 4tt4ck", value=stats[7], inline=False)
        embed.add_field(name=f"{icon_emoji('def')} d3f3nz3", value=stats[8], inline=False)
        embed.add_field(name=f"{icon_emoji('agl')} 4g1l1ty", value=stats[9], inline=False)
        embed.add_field(name=f"{icon_emoji('lck')} luck", value=stats[10], inline=False)
    else:
        embed.add_field(name="ƶ pr0duct10n r4t3", value=f"{stats[5]} (+{stats[21]})", inline=False)
        embed.add_field(name="l3v3l", value=f"l3v3l {stats[15]}", inline=False)
        embed.add_field(name=f"{icon_emoji('xp')} xp", value=f"{stats[16]}", inline=False)
        embed.add_field(name=f"{icon_emoji('hp')} hp", value=f"{stats[14]}/{stats[6]} (+{stats[21]})", inline=False)
        embed.add_field(name=f"{icon_emoji('atk')} 4tt4ck", value=f"{stats[7]} (+{stats[17]})", inline=False)
        embed.add_field(name=f"{icon_emoji('def')} d3f3nz3", value=f"{stats[8]} (+{stats[18]})", inline=False)
        embed.add_field(name=f"{icon_emoji('agl')} 4g1l1ty", value=f"{stats[9]} (+{stats[19]})", inline=False)
        embed.add_field(name=f"{icon_emoji('lck')} luck", value=f"{stats[10]} (+{stats[20]})", inline=False)         
    embed.add_field(name=f"{icon_emoji('mrl')} m0r4l3", value=stats[11], inline=False)

    await msg.author.send(embed=embed)

@bot.command()
async def shop(msg):
    """purch4z3 gubb3hz!!!
    
    `z!shop` (d4tz 1t!)"""
    user_id = get_user_id(msg.author.name)
    if get_battle_status(user_id) != 'not battle':
        await msg.reply("d1z comm4nd c4n't b3 uz3d 1n b4ttl3! :3")
        return
    refresh_shop()
    gubbies = get_shop_gubby_ids()
    embed = discord.Embed(title=f"d41ly zh0p f0r {z1ll1fy(datetime.now().strftime('%B'), False)} {datetime.now().day}:", color=gubbycolour)

    button_list = []
    disabled_button_list = []

    for gubby in gubbies:
        gubby_name = get_gubby_name(gubby[0])
        data = get_stats_from_gubby_name(gubby_name[0])

        type1_emoji = get_type_emoji(data[2])
        type2_emoji = get_type_emoji(data[3])

        if not data[3]:
            emojis = f"<:{type1_emoji[0]}:{type1_emoji[1]}>"
        else:
            emojis = f"<:{type1_emoji[0]}:{type1_emoji[1]}><:{type2_emoji[0]}:{type2_emoji[1]}>"

        field_title = f"<:{data[13]}:{data[12]}> {data[0]} {emojis} ({icon_emoji(data[1].lower())} {data[1]})" # emoji, name, type, rarity
        field_desc = f"{data[4]}ƶ"

        embed.add_field(name=field_title, value=field_desc, inline=False)

        button_list.append({"label":gubby_name[0],"style":discord.ButtonStyle.green,"func":purchase_gubby,"args":(gubby[1],)})
        disabled_button_list.append({"label":gubby_name[0],"style":discord.ButtonStyle.green,"func":purchase_gubby,"args":(gubby[1],),"disabled":True})

    for gummy, colour in {"Gubby Gummies":discord.ButtonStyle.grey, "Blackcurrant Gummies":discord.ButtonStyle.blurple, "Strawberry Gummies":discord.ButtonStyle.red}.items():
        
        data = get_gummy_stats(gummy, ['cost', 'emoji_id', 'emoji_name'])

        gummy_cost = data[0]
        emoji_id = data[1]
        emoji_name = data[2]
        
        gummy_max = get_gummies_max_onsale(gummy)

        embed.add_field(name=f"<:{emoji_name}:{emoji_id}> {gummy}",value=f"{gummy_max}x | 1 f0r {gummy_cost}",inline=False)

        button_list.append({"label":gummy,"style":colour,"func":purchase_gummies,"args":(gummy,1)})
        disabled_button_list.append({"label":gummy,"style":colour,"func":purchase_gummies,"args":(gummy,1),"disabled":True})

    view = View(button_list)
    viewdisabled = View(disabled_button_list)

    reply = await msg.reply(embed=embed, view=view)
    await timeout_edit(message=reply, time=120, embed=embed, view=viewdisabled)

@bot.command()
async def gubbies(msg):
    """z33 y0ur gubb3hz!!! :D
    
    `z!gubbies` (d4tz 1t!)"""
    embed = discord.Embed(title="y0ur gubb3hz!!", color=gubbycolour)
    gubbies = get_user_gubbies(msg.author.name)

    if not gubbies:
        embed.add_field(name="y0u h4v3 n0 gubb3hz... T-T", value="", inline=False)
    else:
        for gubby in gubbies:

            gubby_data = get_unique_stats_from_gubby_id(gubby[0], msg.author.name, ['hp', 'level', 'xp', 'hp_inc'])
            hp = gubby_data[0]
            level = gubby_data[1]
            xp = gubby_data[2]
            hp_inc = gubby_data[3]

            cur.execute("SELECT g.name, g.maxhp, g.morale FROM gubbies g INNER JOIN users_gubbies ug ON ug.gubby_id = g.id WHERE ug.id = %s", (gubby[0],))
            other_data = cur.fetchone()
            gubby_name = other_data[0]
            maxhp = other_data[1]
            morale = other_data[2]

            xp_to_levelup = get_xp_for_levelup(level, morale)

            embed_desc = f"{icon_emoji('hp')} {hp}/{maxhp + hp_inc}HP | l3v3l {level} ({icon_emoji('xp')} {xp}/{xp_to_levelup})"
            embed.add_field(name=f"{gubby_name} `{gubby[0]}`", value=embed_desc, inline=False)

    await msg.reply(embed=embed)

@bot.command()
async def sell(msg, *args):
    """z3ll 4 gubb3h T-T
    
    `z!sell [gubby_id]` (gubby 1d c4n b3 f0und n3xt t0 4 gubb3hz n4m3 wh3n y0u uz3 z!gubbies!)"""
    if not (len(args) > 0 and is_int(args[0])):
        await msg.reply("y0u n33d t0 put d4 gubb3hz 1d 4ft3r z!sell...")
        return
    id = args[0]
    cur.execute(f"SELECT g.base_cost, g.name FROM gubbies g JOIN users_gubbies ug ON g.id = ug.gubby_id WHERE ug.id = %s", (id,))
    data = cur.fetchone()

    if not data:
        await msg.reply("y0u d0nt 0wn d4t gubb3h, z0rry...")
        return

    base_cost = data[0]
    gubby_name = data[1]

    remove_gubby(id, msg.author.name)
        
    profit = math.floor(base_cost * 0.8)
    change_balance(msg.author.name, profit)
    await msg.reply(f"zucc3zzfully z0ld {gubby_name} f0r {profit}ƶ!!! ^ - ^")

@bot.command()
async def gummies(msg):
    """z33 y0ur gubb3h gumm13z t0 f33d m3h!!! > ~ <
    
    `z!gummies` (d4tz 1t!)"""
    embed = discord.Embed(title="y0ur gumm3hz!!", color=gubbycolour)
    user_id = get_user_id(msg.author.name)
    for gummy in ["Gubby Gummies", "Blackcurrant Gummies", "Strawberry Gummies"]:
        amount = get_user_gummies_amount(user_id, gummy)
        emojis = get_gummy_stats(gummy, ['emoji_name', 'emoji_id'])
        emoji_name = emojis[0]
        emoji_id = emojis[1]
        embed.add_field(name=f"<:{emoji_name}:{emoji_id}> {gummy}", value=amount, inline=False)
    await msg.reply(embed=embed)

@bot.command()
async def leaderboard(msg, *args):
    """zh0ws d4 b3zt uz3rz 0f d1z b0t!!! <3
    
    `z!leaderboard [type]` (c4n b3 balance 0r rank)"""
    if not args:
        await msg.reply("m4k3 zur3 t0 4dd wh4t l34d3rb04rd y0u w4nt t0 z33...")
        return
    field = args[0].lower().strip()
    if field not in ["balance", "rank", "z", "ƶ", "elo"]:
        await msg.reply("1 c4n 0nly zh0w l34d3rb04rdz f0r r4nk 4nd b4l4nc3, z0rry...")
        return
    match field:
        case "balance" | "z" | "ƶ":
            embed = discord.Embed(title="t0p 5 r1ch3zt p30pl3!!!", color=gubbycolour)
            cur.execute(f"SELECT u.username FROM users u JOIN coins c ON c.user_id = u.id WHERE u.username <> 'z9xomer' AND u.username <> 'hedger368' ORDER BY c.coin_amount DESC")
            users = cur.fetchmany(5)
            ordinal = 0
            for user in users:
                if not user:
                    break
                ordinal += 1
                username = user[0]
                balance = get_user_balance(username)
                embed.add_field(name=f"numb3r {ordinal}:",value=f"{username} ({balance}ƶ)", inline=False)
            await msg.reply(embed=embed)
        
        case "elo" | "rank":
            embed = discord.Embed(title="t0p 5 h1gh3zt 3l0!!!", color=gubbycolour)
            cur.execute(f"SELECT u.username FROM users u JOIN elo e ON e.user_id = u.id WHERE u.username <> 'z9xomer' AND u.username <> 'hedger368' ORDER BY e.glo DESC")
            users = cur.fetchmany(5)
            ordinal = 0
            for user in users:
                if not user:
                    break
                ordinal += 1
                username = user[0]
                balance = get_elo(get_user_id(username))
                embed.add_field(name=f"numb3r {ordinal}:",value=f"{username} ({balance} 3l0)", inline=False)
            await msg.reply(embed=embed)

@bot.command()
async def feed(msg, *args):
    """f33d gumm3hz t0 4 gubb3h!!!
    
    `z!feed [gubby_id]` (gubby 1d c4n b3 f0und n3xt t0 4 gubb3hz n4m3 wh3n y0u uz3 z!gubbies!)"""
    user_id = get_user_id(msg.author.name)
    if get_battle_status(user_id) != 'not battle':
        await msg.reply("d1z comm4nd c4n't b3 uz3d 1n b4ttl3! :3")
        return
    if len(args) == 0:
        await msg.reply("r3m3mb3r, y0u n33d t0 put 4 gubb3h 1d...")
        return
    gubby_id = args[0]
    if not is_int(gubby_id):
        await msg.reply("th4tz n0t 4 gubb3h 1d...")
        return
    users_gubbies = get_user_gubbies(msg.author.name)
    if not (int(gubby_id),) in users_gubbies:
        await msg.reply("y0u d0nt 0wn d4t gubb3h...")
        return
    cur.execute(f"SELECT g.name FROM gubbies g JOIN users_gubbies ug ON ug.gubby_id = g.id WHERE ug.id = %s", (gubby_id,))
    gubby_name = cur.fetchone()[0]
    dropdown = MultiDropdown([GummySelect(), GummyAmountSelect()],"feed",feed_gubby,(int(gubby_id),),msg.author)
    disabled_dropdown = MultiDropdown([GummySelect(), GummyAmountSelect()],"feed",feed_gubby,(int(gubby_id),),msg.author,disabled=True)
    reply = await msg.reply(f"f33d1ng {gubby_name}... :3",view=dropdown)
    await timeout_edit(message=reply, time=120, view=disabled_dropdown, content=f"f33d1ng {gubby_name}... :3")

@bot.command()
async def harvest(msg, *args):
    """c0ll3ct ƶ fr0m y0ur gubb3hz!!!
    
    `z!harvest [gubby_id]` or `z!harvest all` (gubby 1d c4n b3 f0und n3xt t0 4 gubb3hz n4m3 wh3n y0u uz3 z!gubbies!)"""
    if len(args) == 0:
        await msg.reply("r3m3mb3r, y0u n33d t0 put 4 gubb3h 1d...")
        return
    gubby_id = args[0]
    all = (gubby_id.strip().lower() == "all")
    if not is_int(gubby_id) and not all:
        await msg.reply("th4tz n0t 4 gubb3h 1d...")
        return
    users_gubbies = get_user_gubbies(msg.author.name)
    if not all:
        if not (int(gubby_id),) in users_gubbies:
            await msg.reply("y0u d0nt 0wn d4t gubb3h...")
            return

    gubby_ids = [(gubby_id,)]
    if all:
        gubby_ids = get_user_gubbies(msg.author.name)

    total_changed = 0

    for gubby in gubby_ids:
        localstats = get_unique_stats_from_gubby_id(gubby[0], '', ['rate_inc', 'last_harvested', 'gubby_id'], False)
        last_harvested = localstats[1]

        basestats = get_stats_from_gubby_baseid(localstats[2], ['gen_hourly', 'name'])
        rate = basestats[0] + localstats[0]

        harvest_delta = datetime.now(timezone.utc) - last_harvested

        hours = math.floor(harvest_delta.total_seconds() / 3600)

        if hours == 0:
            if not all:
                await msg.reply("d1z gubb3h h4z n0th1ng t0 h4rv3zt... X3")
            continue

        amount_given = hours * rate
        total_changed += amount_given

        cur.execute('UPDATE users_gubbies SET last_harvested = NOW() where id = %s', (gubby[0],))
        conn.commit()

        change_balance(msg.author.name, amount_given)
        if not all:
            await msg.reply(f"y0u h4rv3zt3d {basestats[1]} 4nd g0t {amount_given}ƶ!! XP")

    if all:
        await msg.reply(f"y0u h4rv3zt3d 4ll y0ur gubb3hz f0r {total_changed}ƶ!! X3")

@bot.command(hidden=True)
async def meow(msg):
    sfx = discord.File("meow.ogg")
    await msg.reply(file=sfx)

@bot.command()
async def battle(msg, member: Optional[discord.Member] = None, *args):
    """b4ttl3 0th3rz w1th y0ur gubb3hz!!!
    
    `z!battle [username] [share]` (d4 zh4r3 1z wh4t p3rc3nt4g3 0f y0ur m0n3y y0u w1ll l0z3 1f y0u l0z3, 4nd wh4t p3rc3nt4g3 0f y0ur 0pp0n3ntz m0n3y y0u w1ll w1n 1f y0u w1n!)"""

    user_id = get_user_id(msg.author.name)

    status = get_battle_status(user_id)

    if status == 'outgoing':
        await msg.reply("y0u 4lr34dy h4v3 4n 0utg01ng b4ttl3 r3qu3zt!! >:3")
        return

    if status == 'in battle':
        await msg.reply("y0u 4r3 curr3ntly 1n 4 b4ttl3!!! >:3")
        return

    if not get_user_gubbies(msg.author.name):
        await msg.reply("y0u d0n't h4v3 4ny gubb3hz!!!")
        return

    if not get_user_gubbies(msg.author.name, True):
        await msg.reply("z0rry, but y0ur gubb3hz 4r3 4ll 4zl33p...")
        return

    if not msg.guild:
        await msg.reply("z0rry, but y0u c4n 0nly uz3 d1z c0mm4nd 1n 4 z3rv3r... > ~ <")
        return

    if not member:
        await msg.reply("d4t uz3r 1zn't 1n d1z z3rv3r...")
        return

    if len(args) < 1:
        await msg.reply("y0u n33d t0 put h0w much m0n3y y0u w4nt t0 b3t...")
        return

    username = member.name
    share = args[0]

    if msg.author.name == username:
        await msg.reply("y0u c4n't b4ttl3 y0urz3lf, z1lly!! :3")
        return

    if not check_for_user(username):
        await msg.reply("d4t uz3r 31th3r d03zn't 3x1zt, 0r h4zn't uz3d d1z b0t, z0rry...")
        return

    if not get_user_gubbies(username):
        await msg.reply("d1z uz3r d03zn't 0wn 4ny gubb3hz, z0rry...")
        return

    if not get_user_gubbies(username, True):
        await msg.reply("d1z uz3rz gubb3hz 4r3 4ll 4zl33p, z0rry...")
        return

    if not is_int(share):
        await msg.reply("zh4r3 muzt b3 4 numb3r!! :p")
        return

    if not int(share) in range (1, 101):
        await msg.reply("zh4r3 muzt b3 b3tw33n 1 4nd 100!! :p")
        return

    embed = discord.Embed(title=f"z3nd1ng b4ttl3 r3qu3zt t0 {username}!! :3", description="1'll p1ng y0u 1f th3y 4cc3pt y0ur r3qu3zt!!", colour=gubbycolour)

    view = View([{"label":"c4nc3l","style":discord.ButtonStyle.red,"func":cancel_battle_request,"args":(msg.author.name,)}])
    disabledview = View([{"label":"c4nc3l","style":discord.ButtonStyle.red,"func":cancel_battle_request,"args":(msg.author.name,), "disabled":True}])

    message = await msg.reply(embed=embed, view=view)
    await send_battle_request(msg, msg.author.name, member, int(share))
    await timeout_edit(message=message, time=300, embed=embed, view=disabledview)

@bot.command()
async def credit(msg):
    """zh0wz d4 cr3d1tz f0r d1z b0t!!
    
    `z!credit` (d4t'z 1t!!!)"""
    emoji_fw = get_stats_from_gubby_baseid(38, ['emoji', 'emoji_name'])
    emoji_fj = get_stats_from_gubby_baseid(39, ['emoji', 'emoji_name'])
    emoji_nw = get_stats_from_gubby_baseid(40, ['emoji', 'emoji_name'])
    embed = discord.Embed(title="cr3d1tz!!!", color=gubbycolour)
    embed.add_field(name="cr34t1ng m3h!!",value="z9xomer", inline=False)
    embed.add_field(name=f"<:{emoji_fw[1]}:{emoji_fw[0]}> Gladiator Gubby", value="flaws_in_the_world", inline=False)
    embed.add_field(name=f"<:{emoji_fj[1]}:{emoji_fj[0]}> Lava Gubby", value="diskspace.", inline=False)
    embed.add_field(name=f"<:{emoji_nw[1]}:{emoji_nw[0]}> Shogun Gubby",value="alliquidbackup", inline=False)

    await msg.reply(embed=embed)

@bot.command()
async def elo(msg, *args):
    """ch3ckz 4 uz3rz 3l0!!
    
    `z!elo [user]` (uz3r d3f4ultz t0 y0u 1f y0u d0nt z3t 1t!!)"""
    if not args:
        target = msg.author.name
    else:
        target = " ".join(args)
    target_id = get_user_id(target)
    elo = get_elo(target_id, False)
    if target == msg.author.name:
        reply = f"y0u 4r3 r4nk3d {elo} 3l0 :P"
    else:
        reply = f"{target} 1z r4nk3d {elo} 3l0 :P"
    await msg.reply(reply)

@bot.command()
async def loyal(msg):
    user_id = get_user_id(msg.author.name)
    elo = get_elo(user_id)
    balance = get_user_balance(msg.author.name)
    factor = elo*balance
    cur.execute('SELECT factor FROM loyalty')
    current_factor = cur.fetchone()[0]
    loyal_id = get_loyalty()
    loyal_name = get_username(loyal_id)
    if loyal_id == user_id:
        await msg.reply(f"1'm curr3ntly l0y4l t0 y0u, {msg.author.name}!!! <3")
        cur.execute('UPDATE loyalty SET factor = %s', (factor,))
        conn.commit()
        return
    if msg.author.name == 'z9xomer' or msg.author.name == 'hedger368':
        factor = -1
    if current_factor > factor:
        await msg.reply(f"1'm curr3ntly l0y4l t0 {loyal_name}!!! th3y'r3 d4 b3zt!! :3")
    else:
        cur.execute('DELETE FROM loyalty')
        conn.commit()
        cur.execute('INSERT INTO loyalty (user_id, factor) VALUES (%s, %s)', (user_id, factor))
        conn.commit()
        await msg.reply(f"1'm curr3ntly l0y4l t0 {loyal_name} :3!!! but, 1'v3 b33n m34n1ng t0 t3ll y0u d1z, {msg.author.name}... 1 th1nk y0u'r3 much c00l3r th4n {loyal_name}!!! <3")
        await bot.change_presence(status=discord.Status.online, activity=discord.CustomActivity(name=f'<3 {msg.author.name} ^_^'))

@bot.command()
async def catalogue(msg):
    '''z33 3v3ry gubb3h y0u'v3 c0ll3ct3d!!!'''

# @bot.command(hidden=True)
# async def button(msg):
#     view = BattleInviteMenu(msg.author)
#     await msg.reply(view=view)

if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Set DISCORD_TOKEN in the environment or a .env file.")
    bot.run(TOKEN)
