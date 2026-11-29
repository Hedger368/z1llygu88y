# button functions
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

from gubby_games_functions_simple import *
from gubby_games_functions_complex import *

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
conn_info = os.getenv("DB_CONNECTION")

conn=psycopg.connect(conn_info)
cur=conn.cursor()

async def ephemeral(interaction: discord.Interaction, message):
    await interaction.response.send_message(message, ephemeral=True)

async def purchase_gubby(interaction: discord.Interaction, args: tuple):
    username = interaction.user.name
    user_id = get_user_id(username)
    slot = args[0]
    balance = get_user_balance(username, True)
    cur.execute(f"SELECT g.base_cost FROM gubbies g JOIN daily_shop s ON s.gubby_id = g.id WHERE s.slot = %s", (slot,))
    cost = cur.fetchone()[0]
    if cost > balance:
        await ephemeral(interaction, "y0u d0n't h4v3 3n0ugh m0n3y, z0rry...")
        return

    cur.execute(f"SELECT g.name FROM gubbies g JOIN daily_shop s ON s.gubby_id = g.id WHERE s.slot = %s", (slot,))
    gubby_name = cur.fetchone()[0]

    cur.execute(f"SELECT * FROM purchases p WHERE slot = %s AND user_id = %s", (slot, user_id))
    if cur.fetchone():
        await ephemeral(interaction, f"y0u h4v3 4lr34dy b0ught {gubby_name}...")
        return

    cur.execute(f"SELECT * FROM users_gubbies ug WHERE ug.user_id = %s", (user_id,))
    if len(cur.fetchall()) >= 5:
        await ephemeral(interaction, "y0ur gubb3h 1nv3nt0ry 1z full!! :p\ntry z3ll1ng z0m3 gubb3hz f1rzt...")
        return
    
    change_balance(username, -1 * cost)

    grant_gubby(gubby_name, username)

    cur.execute(f"INSERT INTO purchases (slot, user_id) VALUES (%s, %s)", (slot, user_id))
    conn.commit()

    await ephemeral(interaction, f"zucc3zzfully b0ught {gubby_name}!! :3")

async def purchase_gummies(interaction: discord.Interaction, args: tuple):

    username = interaction.user.name
    user_id = get_user_id(username)
    gummy_name = args[0]
    gummies_requested = args[1]
    balance = get_user_balance(username, True)

    cur.execute(f"SELECT gm.cost FROM gummies gm JOIN daily_shop s ON s.gummy_name = gm.name WHERE s.gummy_name ILIKE %s", (gummy_name,))
    gummy_cost = cur.fetchone()[0] * gummies_requested

    if gummy_cost > balance:
        await ephemeral(interaction, "y0u d0n't h4v3 3n0ugh m0n3y, z0rry...")
        return

    gummies_bought = get_user_gummies_bought(user_id, gummy_name)

    max_gummies = get_gummies_max_onsale(gummy_name)

    if gummies_bought + gummies_requested > max_gummies:
         await ephemeral(interaction, "y0u'v3 4lr34dy b0ught t00 m4ny 0f th3z3 gumm3hz, z0rry...")
         return

    change_gummies(user_id, gummies_requested, gummy_name)
    change_balance(username, -1 * gummy_cost)

    cur.execute(f"INSERT INTO purchases (user_id, gummy_amount, gummy_name) VALUES (%s, %s, %s)", (user_id, gummies_requested, gummy_name))
    conn.commit()

    await ephemeral(interaction, f"zucc3zfully b0ught {gummies_requested} {gummy_name}!!! ^ _ ^")

async def feed_gubby(interaction: discord.Interaction, args: tuple, results):

    gummy_name = results[0][0]
    amount_given = results[1][0]

    username = interaction.user.name
    user_id = get_user_id(username)
    gubby_id = args[0]

    localstats = get_unique_stats_from_gubby_id(gubby_id, username, ['hp', 'hp_inc', 'gubby_id', 'xp', 'level'])
    currenthp = localstats[0]
    hpinc = localstats[1]
    gubby_base_id = localstats[2]
    xp = localstats[3]
    level = localstats[4]

    basestats = get_stats_from_gubby_baseid(gubby_base_id, ['maxhp', 'morale'])
    basemaxhp = basestats[0]
    morale = basestats[1]

    maxhp = basemaxhp + hpinc
    xp_for_levelup = get_xp_for_levelup(level, morale) - xp

    gummy_stats = get_gummy_stats(gummy_name, ['hp_heal', 'xp_heal'])
    hp_heal = gummy_stats[0]
    xp_heal = gummy_stats[1]

    gummy_amount = get_user_gummies_amount(user_id, gummy_name)

    match str(amount_given).lower().strip():

        case "until next level":
            if level == 10:
                await ephemeral(interaction, "y0ur gubb3h 1z 4lr34dy m4x l3v3l!!! :p")
                return
            if xp_heal == 0:
                await ephemeral(interaction, "d1z gumm3h d03zn't h34l xp!!!")
                return
            feed_amt = math.ceil(xp_for_levelup / xp_heal)
            if feed_amt > gummy_amount:
                await ephemeral(interaction, "y0u d0nt h4v3 3n0ugh gumm3hz f0r d4t, z0rry... T-T")
                return
            
        case "max":
            if xp_heal != 0:
                xp_for_max = get_xp_for_max(level, morale) - xp
                feed_amt = math.ceil(xp_for_max / xp_heal)
            else:
                heal_needed = maxhp - currenthp
                if heal_needed == 0:
                    await ephemeral(interaction, "y0ur gubb3h 1z 4lr34dy full hp 4nd m4x l3v3l!!! > ~ <")
                    return
                feed_amt = math.ceil(heal_needed / hp_heal)

            if feed_amt > gummy_amount:
                feed_amt = gummy_amount

        case "until fully healed":
            heal_needed = maxhp - currenthp
            if hp_heal == 0:
                await ephemeral(interaction, "d1z gumm3h d03zn't h34l hp!!! :3")
                return
            if heal_needed == 0:
                await ephemeral(interaction, "y0ur gubb3h 1z 4lr34dy full hp!!! :3")
                return
            feed_amt = math.ceil(heal_needed / hp_heal)
            if feed_amt > gummy_amount:
                await ephemeral(interaction, "y0u d0nt h4v3 3n0ugh gumm3hz f0r d4t, z0rry... T-T")
                return

        case _:
            feed_amt = int(amount_given)
            if feed_amt > gummy_amount:
                await ephemeral(interaction, "y0u d0nt h4v3 3n0ugh gumm3hz f0r d4t, z0rry... T-T")
                return

    change_gummies(user_id, -1 * feed_amt, gummy_name)
    
    change_hp_gubby(gubby_id, hp_heal * feed_amt)
    await xp_inc(gubby_id, xp_heal * feed_amt, interaction.user)

    await ephemeral(interaction, f"zucc3zfully f3d {feed_amt} {gummy_name} t0 {get_gubby_name(gubby_base_id)[0]}!!! :D")

async def cancel_battle_request(interaction: discord.Interaction, args: tuple):

    username = args[0]
    user_id = get_user_id(username)
    if get_battle_status(user_id) == 'in battle':
        await ephemeral(interaction, "y0u'v3 4lr34dy zt4rt3d d4 b4ttl3!! :p")
        return
    cur.execute("UPDATE battle_status SET status = 'not battle' WHERE user_id = %s", (user_id,))
    conn.commit()
    await ephemeral(interaction, "c4nc3ll1ng b4ttl3 r3qu3zt...")

async def decline_battle_request(interaction: discord.Interaction, args: tuple):
    red_user = args[0]
    blue_user = args[1]
    red_id = get_user_id(red_user.name)
    if get_battle_status(red_id) != 'outgoing':
        await ephemeral(interaction, "z0rry, but y0u 4r3 un4bl3 t0 d0 th1z!")
        return
    cur.execute("UPDATE battle_status SET status = 'not battle' WHERE user_id = %s", (red_id,))
    conn.commit()
    await ephemeral(interaction, "zucc3zfully d3cl1n3d r3qu3zt!! :3")
    await red_user.send(f"z0rry {red_user.mention}, but {blue_user.name} d3cl1n3d y0ur b4ttl3 r3qu3zt... T-T")

