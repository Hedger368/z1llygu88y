# gubby games functions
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

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
conn_info = os.getenv("DB_CONNECTION")

conn=psycopg.connect(conn_info)
cur=conn.cursor()

from other_functions import *

def check_for_user(username: str, create_records=False):
    cur.execute(f"SELECT * FROM users u WHERE u.username = %s", (username,))
    user_exists = cur.fetchone()

    if not user_exists:
        if not create_records:
            return False
        cur.execute(f"INSERT INTO users (username) VALUES (%s)", (username,))
        conn.commit()

    return True

def get_user_id(username: str):
    check_for_user(username, True)
    cur.execute(f"SELECT u.id FROM users u WHERE username = %s", (username,))
    user_id = cur.fetchone()
    return user_id[0]

def check_for_gubby(name: str):
    cur.execute(f"SELECT * FROM gubbies g WHERE g.name ILIKE %s", (name,))
    gubby_exists = cur.fetchone()
    
    if not gubby_exists:
        return False

    return True

def get_user_balance(username: str, create_records=False):

    if not check_for_user(username, create_records):
        return False

    cur.execute(f"SELECT c.coin_amount FROM coins c INNER JOIN users u ON u.id=c.user_id WHERE u.username = %s", (username,))
    coin_balance = cur.fetchone()

    if not coin_balance:
        cur.execute(f"INSERT INTO coins (coin_amount, user_id) SELECT 0, u.id FROM users u WHERE u.username = %s", (username,))
        conn.commit()
        return 0

    return coin_balance[0]

def change_balance(username: str, amount: int, cooldown=False):
    coin_balance = get_user_balance(username, True)
    user_id = get_user_id(username)
    cur.execute(f"SELECT c.last_changed FROM coins c WHERE c.user_id = %s", (user_id,))
    last_changed = cur.fetchone()

    delay_delta = datetime.now(timezone.utc) - last_changed[0]

    if cooldown and delay_delta.total_seconds() < 20:
        return

    cur.execute(f"UPDATE coins SET coin_amount = %s, last_changed = NOW() FROM users u WHERE coins.user_id = u.id AND u.username = %s", (coin_balance + amount, username))
    conn.commit()

def get_stats_from_gubby_name(name: str, fields=['name', 'rarity', 'type', 'type2', 'base_cost', 'gen_hourly', 'maxhp', 'attack', 'defense', 'agility', 'luck', 'morale', 'emoji', 'emoji_name']):

    if not check_for_gubby(name):
        return False

    gubby_stats = []

    for field in fields:
        cur.execute(f"SELECT {field} FROM gubbies g WHERE g.name ILIKE %s", (name,))
        gubby_stats.append(cur.fetchone()[0])

    if not gubby_stats:
        return False

    return gubby_stats

def get_all_stats_from_gubby_id(id: int, username: str):
    user_id = get_user_id(username)
    cur.execute(f'SELECT ug.gubby_id FROM users_gubbies ug INNER JOIN users u ON u.id = ug.user_id WHERE ug.id = %s AND u.id = %s', (id, user_id))
    gubby_id = cur.fetchone()

    if not gubby_id:
        return False

    cur.execute(f'SELECT name, rarity, type, type2, base_cost, gen_hourly, maxhp, attack, defense, agility, luck, morale, emoji, emoji_name FROM gubbies WHERE id = %s', (gubby_id[0],))
    base_stats = cur.fetchone()

    cur.execute(f'SELECT hp, level, xp, atk_inc, def_inc, agl_inc, lck_inc, hp_inc rate_inc FROM users_gubbies WHERE id = %s', (id,))
    additional_stats = cur.fetchone()

    return base_stats + additional_stats

def get_unique_stats_from_gubby_id(id: int, username: str, fields=['hp'], need_user=True):
    if need_user:
        user_id = get_user_id(username)
        cur.execute(f'SELECT ug.gubby_id FROM users_gubbies ug INNER JOIN users u ON u.id = ug.user_id WHERE ug.id = %s AND u.id = %s', (id, user_id))
    else:
        cur.execute(f'SELECT ug.gubby_id FROM users_gubbies ug WHERE ug.id = %s', (id,))
    gubby_id = cur.fetchone()

    if not gubby_id:
        return False

    values = []
    for field in fields:
        cur.execute(f'SELECT {field} FROM users_gubbies WHERE id = %s', (id,))
        values.append(cur.fetchone()[0])

    return values

def get_stats_from_gubby_baseid(id: int, fields=['name']):
    values = []
    for field in fields:
        cur.execute(f"SELECT {field} FROM gubbies WHERE id = %s", (id,))
        values.append(cur.fetchone()[0])
    return values

def grant_gubby(gubby_name, username):
    if not check_for_gubby(gubby_name):
        return
    
    cur.execute(f"SELECT g.id, g.maxhp FROM gubbies g WHERE g.name ILIKE %s", (gubby_name,))
    gubby_data = cur.fetchone()
    user_id = get_user_id(username)

    cur.execute(f"INSERT INTO users_gubbies (user_id, gubby_id, hp, last_harvested) VALUES (%s, %s, %s, NOW())", (user_id, gubby_data[0], gubby_data[1]))
    conn.commit()

def get_shop_gubby_ids():
    cur.execute("SELECT s.gubby_id, s.slot FROM daily_shop s WHERE s.gubby_id IS NOT NULL ORDER BY s.slot ASC")
    return cur.fetchall()

def get_gubby_name(id: int):
    cur.execute(f"SELECT g.name FROM gubbies g WHERE g.id = %s", (id,))
    return cur.fetchone()

def get_type_emoji(type):
    if type == None:
        return False
    cur.execute(f"SELECT t.emoji_name, t.emoji_id FROM types t WHERE t.name ILIKE %s", (type,))
    return cur.fetchone()

def refresh_shop():
    cur.execute(f"SELECT last_changed FROM daily_shop s")
    last_changed = cur.fetchone()[0]
    current_date = date.today()
    if current_date == last_changed:
        return
    cur.execute('TRUNCATE TABLE daily_shop')
    conn.commit()
    cur.execute('TRUNCATE TABLE purchases')
    conn.commit()
    for i in range(4):
        num = randint(1,100)
        match num:
            case num if 1 <= num < 51:
                cur.execute(f"SELECT g.id FROM gubbies g WHERE g.rarity ILIKE 'Common' AND g.hidden = false")
            case num if 51 <= num < 76:
                cur.execute(f"SELECT g.id FROM gubbies g WHERE g.rarity ILIKE 'Rare' AND g.hidden = false")
            case num if 76 <= num < 91:
                cur.execute(f"SELECT g.id FROM gubbies g WHERE g.rarity ILIKE 'Epic' AND g.hidden = false")
            case num if 91 <= num < 100:
                cur.execute(f"SELECT g.id FROM gubbies g WHERE g.rarity ILIKE 'Legendary' AND g.hidden = false")
            case 100:
                cur.execute(f"SELECT g.id FROM gubbies g WHERE g.rarity ILIKE 'Gubbyous' AND g.hidden = false")
        list_of_gubbies = cur.fetchall()
        selected_gubby = choice(list_of_gubbies)[0]
        cur.execute(f"INSERT INTO daily_shop (gubby_id, last_changed, slot) VALUES (%s, %s, %s)", (selected_gubby, current_date, i))
        conn.commit()
    g_gummies_amt = randint(10, 12)
    b_gummies_amt = randint(0, 20 - g_gummies_amt)
    s_gummies_amt = 20 - (g_gummies_amt + b_gummies_amt)
    gummies = [("Gubby Gummies", g_gummies_amt),
               ("Blackcurrant Gummies", b_gummies_amt),
               ("Strawberry Gummies", s_gummies_amt)]
    cur.executemany(f"INSERT INTO daily_shop (gummy_name, gummy_amount, last_changed) VALUES (%s, %s, CURRENT_DATE)", gummies)
    conn.commit()

def get_user_gubbies(username, alive=False):
    if not alive:
        cur.execute('SELECT ug.id FROM users_gubbies ug JOIN users u ON u.id = ug.user_id WHERE u.username = %s ORDER BY ug.id ASC', (username,))
    else:
        cur.execute('SELECT ug.id FROM users_gubbies ug JOIN users u ON u.id = ug.user_id WHERE u.username = %s AND ug.hp > 0 ORDER BY ug.id ASC', (username,))
    return cur.fetchall()

def get_xp_for_levelup(level, morale):
    return round((1100 / (morale + 1)) * math.pow(level, 2))

def get_xp_for_max(level, morale):
    total = 0
    _level = level
    while _level != 10:
        total += get_xp_for_levelup(_level, morale)
        _level += 1
    return total

def remove_gubby(id: int, username: str):
    user_id = get_user_id(username)
    cur.execute(f"DELETE FROM users_gubbies WHERE user_id = %s AND id = %s RETURNING id", (user_id, id))
    _successful = cur.fetchone()
    conn.commit()
    if len(_successful) == 0:
        return False
    return True

def get_user_gummies_amount(user_id: int, gummy_name: str):
    cur.execute(f"SELECT ugm.gummy_amount FROM users_gummies ugm WHERE ugm.user_id = %s AND ugm.gummy_name ILIKE %s", (user_id, gummy_name))
    gummy_amount = cur.fetchone()
    if not gummy_amount:
        cur.execute(f"INSERT INTO users_gummies (user_id, gummy_amount, gummy_name) VALUES (%s, 0, %s)", (user_id, gummy_name))
        conn.commit()
        return 0
    return gummy_amount[0]

def get_user_gummies_bought(user_id: int, gummy_name: str):

    cur.execute(f"SELECT p.gummy_amount FROM purchases p WHERE p.gummy_name ILIKE %s AND p.user_id = %s", (gummy_name, user_id))
    amounts = cur.fetchall()

    total = 0

    for purchase in amounts:
        total += purchase[0]

    return total

def change_gummies(user_id: int, amount: int, gummy_name: str):
    gummy_amount = get_user_gummies_amount(user_id, gummy_name)
    gummy_changed = gummy_amount + amount
    cur.execute(f"UPDATE users_gummies SET gummy_amount = %s WHERE user_id = %s AND gummy_name ILIKE %s", (gummy_changed, user_id, gummy_name))
    conn.commit()

def get_gummy_stats(gummy_name: str, fields=['cost', 'hp_heal', 'xp_heal', 'emoji_name', 'emoji_id']):
    values = []
    for field in fields:
        cur.execute(f"SELECT {field} FROM gummies WHERE name = %s", (gummy_name,))
        values.append(cur.fetchone()[0])
    return values

def get_gummies_max_onsale(gummy_name: str):
    cur.execute(f"SELECT s.gummy_amount FROM daily_shop s WHERE s.gummy_name ILIKE %s", (gummy_name,))
    return cur.fetchone()[0]

def get_battle_status(user_id):
    cur.execute("SELECT bs.status FROM battle_status bs WHERE bs.user_id = %s", (user_id,))
    status = cur.fetchone()
    if not status:
        cur.execute("INSERT INTO battle_status (user_id, status) VALUES (%s, 'not battle')", (user_id,))
        conn.commit()
        return 'not battle'

    return status[0]

def get_username(user_id):
    cur.execute('SELECT u.username FROM users u WHERE u.id = %s', (user_id,))
    return cur.fetchone()[0]

def get_icon_id(icon_name):
    cur.execute('SELECT i.id FROM icons i WHERE i.name ILIKE %s', (icon_name,))
    return cur.fetchone()[0]

def get_elo(user_id, create_records=True):
    cur.execute("SELECT e.glo FROM elo e WHERE e.user_id = %s", (user_id,))
    elo = cur.fetchone()

    if not elo:
        if create_records:
            cur.execute("INSERT INTO elo (user_id, glo) VALUES (%s, 400)", (user_id,))
            conn.commit()
        return 400
    
    return elo[0]

def change_elo(user_id, amount):

    current_elo = get_elo(user_id)

    new_elo = clamp(current_elo+amount, 100, 4000)

    cur.execute('UPDATE elo SET glo = %s WHERE user_id = %s', (new_elo, user_id))
    conn.commit()

def get_loyalty():
    cur.execute('SELECT user_id FROM loyalty')
    return cur.fetchone()[0]
