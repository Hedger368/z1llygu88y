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

from gubby_games_functions_simple import *
from other_functions import clamp, gubbycolour, type_order

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
conn_info = os.getenv("DB_CONNECTION")

conn=psycopg.connect(conn_info)
cur=conn.cursor()

def icon_emoji(name):
    icon_name = f'icon_{name}'
    icon_id = get_icon_id(icon_name)
    return f'<:{icon_name}:{icon_id}>'

def get_gubby_hp_stats(gubby_id):
    gubby_hp = get_unique_stats_from_gubby_id(gubby_id, '', ['hp', 'hp_inc', 'gubby_id'], False)
    hp = gubby_hp[0]
    hp_inc = gubby_hp[1]
    max_hp = get_stats_from_gubby_baseid(gubby_hp[2], ['maxhp'])[0]
    return (hp, max_hp+hp_inc)

def change_hp_gubby(gubby_id, amount):
    hp_stats = get_gubby_hp_stats(gubby_id)
    hp = hp_stats[0]
    maxhp = hp_stats[1]
    hp += amount
    hp = clamp(hp, 0, maxhp)

    cur.execute(f"UPDATE users_gubbies SET hp = %s WHERE id = %s", (hp, gubby_id))
    conn.commit()

async def xp_inc(gubby_id, xp, user):

    levelstats = get_unique_stats_from_gubby_id(gubby_id, '', ['level', 'xp', 'gubby_id'], False)
    level = levelstats[0]
    currentxp = levelstats[1]
    morale = get_stats_from_gubby_baseid(levelstats[2], ['morale'])[0]

    xp_for_levelup = get_xp_for_levelup(level, morale)

    xp_returning = currentxp + xp
    level_returning = level

    while xp_returning > xp_for_levelup and level_returning < 10:
        xp_returning -= xp_for_levelup
        level_returning += 1
        xp_for_levelup = get_xp_for_levelup(level_returning, morale)

    if level_returning == 10:
        xp_returning = 0

    if level_returning != level:
        await level_up_gubby(gubby_id, level, level_returning, user)

    cur.execute("UPDATE users_gubbies SET xp = %s WHERE id = %s", (xp_returning, gubby_id))
    conn.commit()

async def level_up_gubby(gubby_id, fromlevel, level, user):

    increments = get_unique_stats_from_gubby_id(gubby_id, '', ['hp_inc', 'atk_inc', 'def_inc', 'agl_inc', 'lck_inc', 'rate_inc', 'gubby_id', 'hp'], False)
    hp_inc = increments[0]
    atk_inc = increments[1]
    def_inc = increments[2]
    agl_inc = increments[3]
    lck_inc = increments[4]
    rate_inc = increments[5]
    current_hp = increments[7]

    new_hp_inc = math.floor((level / 0.75) - 1)
    new_atk_inc = math.floor(level / 5)
    new_def_inc = math.floor(level / 4)
    new_agl_inc = math.floor(level / 8)
    new_lck_inc = math.floor(level / 9)
    new_rate_inc = math.floor(level / 10)

    stats = get_stats_from_gubby_baseid(increments[6], ['maxhp', 'attack', 'defense', 'agility', 'luck', 'gen_hourly', 'name', 'emoji_name', 'emoji'])
    hp = stats[0]
    atk = stats[1]
    defc = stats[2]
    agl = stats[3]
    lck = stats[4]
    rate = stats[5]
    name = stats[6]
    e_name = stats[7]
    e_id = stats[8]

    cur.execute("UPDATE users_gubbies SET level = %s, hp_inc = %s, atk_inc = %s, def_inc = %s, agl_inc = %s, lck_inc = %s, rate_inc = %s WHERE id = %s", (level, new_hp_inc, new_atk_inc, new_def_inc, new_agl_inc, new_lck_inc, new_rate_inc, gubby_id))
    conn.commit()

    if current_hp == hp+hp_inc:
        change_hp_gubby(gubby_id, 99999)

    embed_desc = f"l3v3l: {fromlevel} -> {level}"
    if hp_inc != new_hp_inc:
        embed_desc += f"\nm4x hp: {hp+hp_inc} -> {hp+new_hp_inc}"
    if atk_inc != new_atk_inc:
        embed_desc += f"\n4tt4ck: {atk+atk_inc} -> {atk+new_atk_inc}"
    if def_inc != new_def_inc:
        embed_desc += f"\nd3f3nz3: {defc+def_inc} -> {defc+new_def_inc}"
    if agl_inc != new_agl_inc:
        embed_desc += f"\n4g1l1ty: {agl+agl_inc} -> {agl+new_agl_inc}"
    if lck_inc != new_lck_inc:
        embed_desc += f"\nluck: {lck+lck_inc} -> {lck+new_lck_inc}"
    if rate_inc != new_rate_inc:
        embed_desc += f"\nh0urly ƶ r4t3: {rate+rate_inc} -> {rate+new_rate_inc}"
    embed = discord.Embed(title=f"y0ur <:{e_name}:{e_id}> {name} l3v3l3d up!!!", description=embed_desc, color=gubbycolour)
    await user.send(embed=embed)

def get_effect_positivity(name, strength):
    negative_effects = ['finisher', 'permafrost', 'hp_half', 'hp_1']

    if name in negative_effects:
        return False

    if strength < 0:
        return False

    return True

def get_effect_name(name, strength):
    strength = int(strength)
    match name.lower().strip():

        case 'hp':

            if get_effect_positivity(name, strength):
                return f'{icon_emoji('healing')} H34l1ng {strength}'
            
            return f'{icon_emoji('burning')} Burn1ng {-1 * strength}'

        case 'def':

            if get_effect_positivity(name, strength):
                return f'{icon_emoji('defup')} D3fc up {strength}'
            
            return f'{icon_emoji('defdown')} D3fc d0wn {-1 * strength}'

        case 'atk':

            if get_effect_positivity(name, strength):
                return f'{icon_emoji('atkup')} 4tk up {strength}'
            
            return f'{icon_emoji('atkdown')} 4tk d0wn {-1 * strength}'

        case 'lck':

            if get_effect_positivity(name, strength):
                return f'{icon_emoji('lckup')} Luck up {strength}'
            
            return f'{icon_emoji('lckdown')} Luck d0wn {-1 * strength}'

        case 'agl':

            if get_effect_positivity(name, strength):
                return f'{icon_emoji('aglup')} 4g1l1ty up {strength}'
            
            return f'{icon_emoji('agldown')} 4g1l1ty d0wn {-1 * strength}'

        case 'hp_half':

            return f'{icon_emoji('hphalf')} HP h4lv1ng'

        case 'hp_1':

            return f'{icon_emoji('hp1')} HP cr1t1c4l'

        case 'permafrost':

            return f'{icon_emoji('permafrost')} P3rm4fr0zt'

        case 'pierce':

            return 'P13rc1ng'

        case 'maxhp':
        
            if get_effect_positivity(name, strength):
                return f'{icon_emoji('maxhpup')} M4x HP up {strength}'
            
            return f'{icon_emoji('maxhpdown')} M4x HP d0wn {-1 * strength}'

        case 'healability':

            if get_effect_positivity(name, strength):
                return f'{icon_emoji('healabilityup')} H34l4b1l1ty up {strength}'
            
            return f'{icon_emoji('healabilitydown')} H34l4b1l1ty d0wn {-1 * strength}'

        case 'invincibility':

            return f'{icon_emoji('invincibility')} 1nv1nc1b1l1ty'

        case 'drain_cancel':

            return f'{icon_emoji('hpdraincancel')} HP dr41n c4nc3l'

        case 'death_immunity':

            return f'{icon_emoji('deathimmunity')} D34th 1mmun1ty'

        case 'replicate':
        
            return f'{icon_emoji('replicate')} R3pl1c4t10n'

def get_status_strength(gubby_id, type):
    cur.execute('SELECT be.strength FROM battle_effects be WHERE be.gubby_id = %s AND be.status_type ILIKE %s AND be.dormancy_remaining = 0', (gubby_id, type))
    _all = cur.fetchall()
    total = 0
    if not _all:
        return 0
    for effect in _all:
        total += effect[0]
    return int(total)

def get_death_immunity(gubby_id):
    cur.execute("SELECT be.id FROM battle_effects be WHERE be.status_type = 'death_immunity' AND be.gubby_id = %s", (gubby_id,))
    if cur.fetchone():
        return True
    return False

class BattleGubby():
    def __init__(self, gubby_id):

        localstats = get_unique_stats_from_gubby_id(gubby_id, '', ['hp', 'hp_inc', 'atk_inc', 'def_inc', 'agl_inc', 'lck_inc', 'gubby_id', 'user_id'], False)

        self.baseid = localstats[6]

        basestats = get_stats_from_gubby_baseid(self.baseid, ['maxhp', 'attack', 'defense', 'agility', 'luck', 'morale', 'name', 'type', 'type2', 'emoji', 'emoji_name'])

        self.hp = localstats[0]
        self.maxhp = clamp((basestats[0] + localstats[1] + get_status_strength(gubby_id,'maxhp')), 1, 999999)
        self.atk = clamp((basestats[1] + localstats[2] + get_status_strength(gubby_id, 'atk')), 0, 999999)
        self.defc = clamp((basestats[2] + localstats[3] + get_status_strength(gubby_id, 'def')), 0, 999999)
        self.agl = clamp((basestats[3] + localstats[4] + get_status_strength(gubby_id, 'agl')), 0, 20)
        self.lck = clamp((basestats[4] + localstats[5] + get_status_strength(gubby_id, 'lck')), 0, 20)
        self.mrl = basestats[5]
        self.name = basestats[6]
        self.type = basestats[7]
        self.type2 = basestats[8]
        self.emoji_id = basestats[9]
        self.emoji_name = basestats[10]

        self.owner_id = localstats[7]

        cur.execute("SELECT t.strength1, t.strength2 FROM types t WHERE t.name ILIKE %s", (self.type,))
        strengths = cur.fetchone()
        cur.execute('SELECT t.name FROM types t WHERE t.strength1 ILIKE %s OR t.strength2 ILIKE %s', (self.type, self.type))
        weaknesses = cur.fetchall()
        self.strengths = [strengths[0], strengths[1]]
        self.weaknesses = [weaknesses[0][0], weaknesses[1][0]]

        if self.type2:
            cur.execute("SELECT t.strength1, t.strength2 FROM types t WHERE t.name ILIKE %s", (self.type2,))
            strengths = cur.fetchone()
            cur.execute('SELECT t.name FROM types t WHERE t.strength1 ILIKE %s OR t.strength2 ILIKE %s', (self.type2, self.type2))
            weaknesses = cur.fetchall()
            self.strengths.extend([strengths[0], strengths[1]])
            self.weaknesses.extend([weaknesses[0][0], weaknesses[1][0]])

    def get_damage(self, enemy, damage_multiplier=1, pierce=False, undodgeable=False) -> list:

        damage_multiplier *= 2

        for strength in self.strengths:
            if strength == enemy.type or strength == enemy.type2:
                damage_multiplier += 0.4

        base_damage = self.atk

        critical = False
        critical_roll = randint(1, 20)
        if critical_roll <= self.lck:
            critical = True
            damage_multiplier += 0.4

        enemy_agility_roll = randint(1, 20)
        if enemy_agility_roll <= enemy.agl and not critical and not undodgeable:
            return [0, False, True]

        enemy_defc_multipler = 1 / ((enemy.defc + 2) / 2)

        damage_multiplier += self.get_rage(enemy)

        damage = math.ceil(base_damage * damage_multiplier * enemy_defc_multipler)

        if critical or pierce:
            damage = math.ceil(base_damage * damage_multiplier)

        return [damage, critical, False]

    def get_rage(self, enemy) -> float:
        rage_multiplier = 0

        if self.hp > self.maxhp / 4:
            return 0

        if enemy.type in self.weaknesses:
            rage_multiplier += 0.2

        if enemy.type2 in self.weaknesses:
            rage_mutiplier += 0.2

        health_past_25 = 1 - (self.hp / (self.maxhp / 4))

        rage_multiplier += health_past_25

        return rage_multiplier

    def get_attacks(self, turn):

        cur.execute('SELECT a.name FROM attacks a WHERE a.turn_minimum <= %s AND a.type1 IS NULL AND a.type2 IS NULL ORDER BY a.sp_cost ASC', (turn,))
        moves_shared = cur.fetchall()

        cur.execute('SELECT a.name FROM attacks a WHERE a.turn_minimum <= %s AND a.type1 ILIKE %s AND a.type2 IS NULL ORDER BY a.sp_cost ASC', (turn, self.type))
        moves_single_1 = cur.fetchall()

        if self.type2:

            types = [self.type, self.type2]
            types_sorted = sorted(types, key=type_order.get)

            cur.execute('SELECT a.name FROM attacks a WHERE a.turn_minimum <= %s AND a.type1 ILIKE %s AND a.type2 IS NULL ORDER BY a.sp_cost ASC', (turn, self.type2))
            moves_single_2 = cur.fetchall()

            cur.execute('SELECT a.name FROM attacks a WHERE a.turn_minimum <= %s AND a.type1 ILIKE %s AND a.type2 ILIKE %s ORDER BY a.sp_cost ASC', (turn, types_sorted[0], types_sorted[1]))
            moves_double = cur.fetchall()

            return list(dict.fromkeys(moves_shared + moves_single_1 + moves_single_2 + moves_double))

        return list(dict.fromkeys(moves_shared + moves_single_1))
