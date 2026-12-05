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
from other_functions import gubbycolour
from buttons import *

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
conn_info = os.getenv("DB_CONNECTION")

conn=psycopg.connect(conn_info)
cur=conn.cursor()

class BattleInviteMenu(View):
    def __init__(self, author, sender, share, disabled=False):
        super().__init__([{"label":"4cc3pt","style":discord.ButtonStyle.green,"func":initiate_battle,"args":(sender, author, share),"disabled":disabled},
                          {"label":"d3cl1n3","style":discord.ButtonStyle.red,"func":decline_battle_request,"args":(sender, author),"disabled":disabled}])
        self.author = author

    def custom_callback(self, func, args):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.author.id:
                await interaction.response.send_message("d1z butt0n 1znt f0r y0u!", ephemeral=True)
                return

            # disables the other buttons after you press one, disables tam spamming
            for button in self.children:
                if isinstance(button, discord.ui.Button):
                    button.disabled = True

            await interaction.response.edit_message(view=self)

            await func(interaction, args)

        return callback

class BattleWaveMenu(View):
    def __init__(self, battle_id, message, sender, opponent):
        cur.execute('SELECT ob.blue_userid, ob.red_userid, ob.blue_combatant, ob.red_combatant, ob.turn, ob.blue_sp, ob.red_sp FROM ongoing_battles ob WHERE ob.id = %s', (battle_id,))
        battle_stats = cur.fetchone()
        turn = battle_stats[4]
        self.message = message
        self.battle_id = battle_id
        self.tomove = sender
        self.opponent = opponent
        if turn % 2 == 0:
            self.gubby_id = battle_stats[3]
            self.sp = battle_stats[6]
            self.colour = 'red'
        else:
            self.gubby_id = battle_stats[2]
            self.sp = battle_stats[5]
            self.colour = 'blue'
        combatant = BattleGubby(self.gubby_id)
        buttons_list = []
        moves = combatant.get_attacks(turn)
        for move in moves:
            cur.execute('SELECT a.sp_cost FROM attacks a WHERE a.name ILIKE %s', (move[0],))
            move_sp = cur.fetchone()[0]
            buttons_list.append({"label":f'{move[0]} ({move_sp} SP)',"style":discord.ButtonStyle.green,"func":battle_attack,"args":(self.gubby_id,battle_id,move[0],self.colour),'disabled':(move_sp > self.sp)})
        buttons_list.append({'label':'Resign','style':discord.ButtonStyle.red,'func':resign_battle,'args':(battle_id,self.tomove,self.message,self.opponent)})
        super().__init__(buttons_list)

    def custom_callback(self, func, args):
        async def callback(interaction: discord.Interaction):
            id = get_user_id(interaction.user.name)
            if id != self.tomove:
                print(f"{datetime.now()} | {self.battle_id} - button pressed by wrong user")
                await interaction.response.send_message("d1z butt0n 1znt f0r y0u!", ephemeral=True)
                await defer(interaction)
                return
            
            # disables the other buttons after you press one, disables robert spamming
            for button in self.children:
                if isinstance(button, discord.ui.Button):
                    button.disabled = True

            print(f"{datetime.now()} | {self.battle_id} - disabling buttons")
            await interaction.response.edit_message(view=self)

            print(f"{datetime.now()} | {self.battle_id} - calling function {func}")
            returning = await func(interaction, args)

            if func != resign_battle:
                print(f"{datetime.now()} | {self.battle_id} - calling function wave_battle")
                await wave_battle(self.message, self.battle_id, returning)
        return callback

async def battle_attack(interaction, args):
    gubby_id = args[0]
    battle_id = args[1]
    move = args[2]
    colour = args[3]
    battle_gubby = BattleGubby(gubby_id)
    cur.execute('SELECT a.id, a.sp_cost, a.xp_gained, a.damage_increase FROM attacks a WHERE a.name = %s', (move,))
    attack_attrs = cur.fetchone()
    attack_id = attack_attrs[0]
    attack_spcost = attack_attrs[1]
    attack_xp = attack_attrs[2]
    attack_dmg_inc = attack_attrs[3]

    cur.execute('SELECT a.id FROM attacks a WHERE a.name ILIKE %s', (move,))
    move_id = cur.fetchone()[0]

    if colour.lower().strip() == 'blue':

        cur.execute('SELECT red_combatant FROM ongoing_battles ob WHERE ob.id = %s', (battle_id,))
        enemy_gubbyid = cur.fetchone()[0]
        cur.execute('UPDATE ongoing_battles SET blue_xpgained = blue_xpgained + %s, blue_sp = blue_sp - %s WHERE id = %s', (attack_xp, attack_spcost, battle_id))
        
    else:

        cur.execute('SELECT blue_combatant FROM ongoing_battles ob WHERE ob.id = %s', (battle_id,))
        enemy_gubbyid = cur.fetchone()[0]
        cur.execute('UPDATE ongoing_battles SET red_xpgained = red_xpgained + %s, red_sp = red_sp - %s WHERE id = %s', (attack_xp, attack_spcost, battle_id))

    conn.commit()

    enemy = BattleGubby(enemy_gubbyid)

    owner_name = get_username(battle_gubby.owner_id)
    damage_dealt = 0

    output = 'unset'

    cur.execute("SELECT be.id FROM battle_effects be WHERE be.gubby_id = %s AND be.status_type = 'invincibility'", (enemy_gubbyid,))
    if cur.fetchone():
        output = f"{battle_gubby.name} uz3d **{move}** 0n {enemy.name}!!\nBut, {enemy.name} h4d {icon_emoji('invincibility')} 1nv1nc1b1l1ty!!"
        attack_dmg_inc = -1

    if attack_dmg_inc > -1:
        
        output = f'{battle_gubby.name} uz3d **{move}** 0n {enemy.name}!!'

        cur.execute("SELECT ae.id FROM attacks_effects ae WHERE ae.attack_id = %s AND ae.type ILIKE 'pierce'", (move_id,))
        piercing = False
        if cur.fetchone():
            piercing = True

        cur.execute("SELECT a.undodgeable FROM attacks a WHERE a.id = %s", (move_id,))
        undodgeable = cur.fetchone()[0]

        total_damage = battle_gubby.get_damage(enemy, 1+attack_dmg_inc, piercing, undodgeable)
        damage_dealt = total_damage[0]

        hp_after = clamp(enemy.hp - damage_dealt, 0, 676767676767)
        if hp_after <= 0 and get_death_immunity(enemy_gubbyid):
            output += f"\nBut, {enemy.name} w4z z4v3d by {icon_emoji('deathimmunity')} d34th 1mmun1ty!!!"
            hp_after = 1
            total_damage[0] = enemy.hp - 1

        cur.execute('UPDATE users_gubbies SET hp = %s WHERE id = %s', (hp_after, enemy_gubbyid))
        conn.commit()

        if total_damage[2]:
            output += f'\nBut, {enemy.name} {icon_emoji('agl')} d0dg3d!!!'

        else:
            if total_damage[1]:
                output += f'\n{battle_gubby.name} l4nd3d 4 {icon_emoji('lck')} cr1t1c4l h1t!!!'

            output += f'\n{enemy.name} t00k {total_damage[0]} d4m4g3!!'

        if hp_after == 0:
            output += f'\n{owner_name} w0n d4 b4ttl3!!!! X3'
            await defer(interaction)
            print(f"{datetime.now()} | {battle_id} - leaving battle_attack early")
            return output

    elif output == 'unset':
        output = f'{battle_gubby.name} uz3d **{move}**!!'

    cur.execute('SELECT ae.type, ae.length, ae.strength, ae.delay, ae.to_enemy FROM attacks_effects ae WHERE ae.attack_id = %s', (attack_id,))
    attack_effects = cur.fetchall()

    if not attack_effects:
        attack_effects = []

    for effect in attack_effects:

        effect_name = get_effect_name(effect[0], effect[2])
        if effect[4] == True:
            target = enemy_gubbyid
        else:
            target = gubby_id
        
        target_gubby = BattleGubby(target)

        match effect[0]:
            case 'lifesteal':
                lifesteal = math.ceil(float(effect[2]) * float(damage_dealt))
                cur.execute("INSERT INTO battle_effects (gubby_id, strength, status_type, remaining_duration, dormancy_remaining) VALUES (%s, %s, 'hp', 1, 0)", (target,lifesteal))
                conn.commit()
                effect_name = get_effect_name('hp', lifesteal)
                output += f"\n{move} 1nfl1ct3d {int(float(effect[2]) * 100.0)}% {icon_emoji('lifesteal')} l1f3zt34l!!"
                continue

            case 'pierce':
                output += f'\n{move} p13rc3d 4ll {icon_emoji('def')} d3f3nz3!'
                continue

            case 'hp_half':
                cur.execute("UPDATE users_gubbies SET hp = CEIL(hp::numeric / 2)::int WHERE id = %s", (target,))
                conn.commit()
                output += f"\n{target_gubby.name}'z {icon_emoji('hp')} HP w4z cut 1n h4lf!"
                continue

            case 'replicate':
                cur.execute("INSERT INTO battle_effects (gubby_id, strength, status_type, remaining_duration, dormancy_remaining) VALUES (%s, %s, 'replicate', 1, 1)", (target,damage_dealt))
                conn.commit()
                output += f"\n{target_gubby.name} w1ll f4c3 th1z {icon_emoji('replicate')} 4tt4ck 4g41n 1n 0n3 turn!!"
                continue

            case 'drain_cancel':
                cur.execute("DELETE FROM battle_effects WHERE gubby_id = %s AND status_type = 'hp' AND strength < 0", (target,))
                conn.commit()
                output += f"\n{target_gubby.name} w4z cl34nz3d fr0m {icon_emoji('burning')} burn1ng!!"
                continue

            case 'finisher':
                percentage = target_gubby.hp / target_gubby.maxhp
                if percentage < 0.25:
                    change_hp_gubby(target, -1 * target_gubby.hp)
                    output += f"\n{move} f1n1zh3d 0ff d4 l4zt 0f {target_gubby.name}'z HP!\n{owner_name} w0n d4 b4ttl3!!!! X3"
                    await defer(interaction)
                    print(f"{datetime.now()} | {battle_id} - leaving battle_attack early")
                    return output
        
        if get_status_strength(target,'permafrost') > 0:
            if get_effect_positivity(effect[0], effect[2]):
                output += f'\n{effect_name} tr13d t0 b3 4ppl13d t0 {target_gubby.name}, but {icon_emoji('permafrost')} p3rm4fr0zt pr3v3nt3d 1t!!'
                continue
        cur.execute('INSERT INTO battle_effects (gubby_id, strength, status_type, remaining_duration, dormancy_remaining) VALUES (%s, %s, %s, %s, %s)', (target, effect[2], effect[0], effect[1], effect[3]))
        conn.commit()

        if effect[0] == 'hp_1':
            output += f"\n{target_gubby.name}'z {icon_emoji('hp')} HP w1ll dr0p t0 0n3 1n {effect[3]} turnz!!!!"
            continue

        if effect[3] == 0:
            output += f'\n{effect_name} w4z 4ppl13d t0 {target_gubby.name} f0r {effect[1]} turn(z)!!!'
        else:
            output += f'\n{effect_name} w1ll b3 4ppl13d t0 {target_gubby.name} f0r {effect[1]} turn(z) 1n {effect[3]} turn(z)!!!!'

    await defer(interaction)
    return output

async def resign_battle(interaction: discord.Interaction, args: tuple):
    print(f"{datetime.now()} | {battle_id} - resigning")
    battle_id = args[0]
    resigner_id = args[1]
    message = args[2]
    winner_id = args[3]
    await conclude_battle(message, battle_id, winner_id, f"{get_username(resigner_id)} r3z1gn3d!!\n{get_username(winner_id)} w0n d4 b4ttl3!!!!")
    await defer(interaction)

async def conclude_battle(msg, battle_id, winner, input):
    print(f"{datetime.now()} | {battle_id} - concluding battle")
    cur.execute('SELECT red_userid, blue_userid, red_xpgained, blue_xpgained, red_combatant, blue_combatant, share FROM ongoing_battles WHERE id = %s', (battle_id,))
    battle_stats = cur.fetchone()
    red_userid = battle_stats[0]
    blue_userid = battle_stats[1]
    red_username = get_username(red_userid)
    blue_username = get_username(blue_userid)


    if winner == blue_userid:
        loser = red_userid
    else:
        loser = blue_userid

    red_xp = battle_stats[2]
    blue_xp = battle_stats[3]
    red_gubby = battle_stats[4]
    blue_gubby = battle_stats[5]

    share = battle_stats[6]

    red_user = msg.guild.get_member_named(red_username)
    blue_user = msg.guild.get_member_named(blue_username)

    input += f"\n{blue_username} g41n3d {icon_emoji('xp')} {blue_xp}XP!!!\n{red_username} g41n3d {icon_emoji('xp')} {red_xp}XP!!!"

    try:
        await xp_inc(red_gubby, red_xp, red_user)
    except AttributeError:
        pass

    try:
        await xp_inc(blue_gubby, blue_xp, blue_user)
    except AttributeError:
        pass

    winning_share = math.ceil(get_user_balance(get_username(loser)) * (share / 100))

    change_balance(get_username(loser), -1 * winning_share)
    change_balance(get_username(winner), winning_share)

    input += f"\n{get_username(winner)} w0n {winning_share}ƶ!!!\n{get_username(loser)} l0zt {winning_share}ƶ..."

    w_elo = get_elo(winner)
    l_elo = get_elo(loser)
    
    elo_won = math.ceil(float( ( ( 20 * l_elo ) / w_elo ) ) * ( ( -0.0001 * float( w_elo - 100 ) ) + 1 ))
    elo_lost = math.ceil(elo_won / 5)

    change_elo(winner, elo_won)
    change_elo(loser, elo_lost * -1)

    input += f"\n{get_username(winner)} g41n3d {elo_won} 3l0!!!\n{get_username(loser)} l0zt {elo_lost} 3l0..."

    embed = discord.Embed(title=f"b4ttl3 b3tw33n {blue_username} 4nd {red_username}", color=gubbycolour)
    embed.add_field(name='l4zt turn:', value=input)
    await msg.edit(content=f'c0ngr4tul4t10nz, {get_username(winner)}!!! :D', embed=embed, view=None)

    cur.execute('DELETE FROM ongoing_battles WHERE id = %s', (battle_id,))
    conn.commit()

    cur.executemany('DELETE FROM battle_effects WHERE gubby_id = %s', ((red_gubby,), (blue_gubby,)))
    conn.commit()

    cur.executemany("UPDATE battle_status SET status = 'not battle' WHERE user_id = %s", ((red_userid,), (blue_userid,)))
    conn.commit()

async def send_battle_request(msg, username, user_obj: discord.Member, share: int):
    server_name = msg.guild.name
    channel_name = msg.channel.name

    await user_obj.send(f"{user_obj.mention}, {username} juzt s3nt y0u 4 b4ttl3 r3qu3zt!!\ny0u c4n g0 4cc3pt 0r d3cl1n3 1t 1n d4 z3rv3r `{server_name}` 1n ch4nn3l `{channel_name}`!!!")

    embed = discord.Embed(title=f"{user_obj.name}, {username} 1z ch4ll3ng1ng y0u t0 4 b4ttl3!! >:3", color=gubbycolour)
    embed.add_field(name="b3t:",value=f"{share}% 0f y0ur b4l4nc3!!")
    view = BattleInviteMenu(user_obj, msg.author, share)
    disabled_view = BattleInviteMenu(user_obj, msg.author, share, True)
    message = await msg.send(embed=embed,view=view)

    user_id = get_user_id(username)

    get_battle_status(user_id)

    cur.execute("UPDATE battle_status SET status = 'outgoing' WHERE user_id = %s", (user_id,))
    conn.commit()

    await timeout_edit(message, embed=embed, view=disabled_view, time=300)

    cur.execute('SELECT bs.status FROM battle_status bs WHERE bs.user_id = %s', (user_id,))
    afterstatus = cur.fetchone()[0]
    if afterstatus != 'ongoing':
        return

    cur.execute("UPDATE battle_status SET status = 'not battle' WHERE user_id = %s", (user_id,))
    conn.commit()

    await msg.author.send(f"z0rry {msg.author.mention}, but {user_obj.name} d1dn't z33 y0ur b4ttl3 r3qu3zt...")

async def wave_battle(message, battle_id, input):

    cur.execute('UPDATE ongoing_battles SET turn = turn + 1 WHERE id = %s', (battle_id,))
    conn.commit()

    cur.execute('SELECT ob.red_userid, ob.blue_userid, ob.red_combatant, ob.blue_combatant, ob.turn, ob.red_xpgained, ob.blue_xpgained, ob.red_sp, ob.blue_sp FROM ongoing_battles ob WHERE ob.id = %s', (battle_id,))
    battle_stats = cur.fetchone()
    red_userid = battle_stats[0]
    blue_userid = battle_stats[1]
    red_gubbyid = battle_stats[2]
    blue_gubbyid = battle_stats[3]
    turn = battle_stats[4]
    red_xpgained = battle_stats[5]
    blue_xpgained = battle_stats[6]
    red_sp = clamp(battle_stats[7] + (1 * (turn % 2 == 0)), 0, 10)
    blue_sp = clamp(battle_stats[8] + (1 * (turn % 2 == 1)), 0, 10)

    red_username = get_username(red_userid)
    blue_username = get_username(blue_userid)

    if not await message.guild.query_members(query=red_username):
        try:
            input += f"\nw4t!? {red_username} l3ft!?!? d4t c0w4rd!!!"
        except TypeError:
            input = f"\nw4t!? {red_username} l3ft!?!? d4t c0w4rd!!!"
        print(f"{datetime.now()} | {battle_id} - leaving battle due to user leaving")
        await conclude_battle(message, battle_id, blue_userid, input)
        return

    if not await message.guild.query_members(query=blue_username):
        try:
            input += f"\nw4t!? {blue_username} l3ft!?!? d4t c0w4rd!!!"
        except TypeError:
            input = f"\nw4t!? {blue_username} l3ft!?!? d4t c0w4rd!!!"
        print(f"{datetime.now()} | {battle_id} - leaving battle due to user leaving")
        await conclude_battle(message, battle_id, red_userid, input)
        return
    
    if turn % 2 == 1:
        turn_username = blue_username
        turn_id = blue_userid
        opponent = red_userid
        cur.execute('UPDATE ongoing_battles SET blue_sp = %s WHERE id = %s', (blue_sp, battle_id))
    else:
        turn_username = red_username
        turn_id = red_userid
        opponent = blue_userid
        cur.execute('UPDATE ongoing_battles SET red_sp = %s WHERE id = %s', (red_sp, battle_id))

    conn.commit()

    cur.execute('SELECT hp FROM users_gubbies WHERE id = %s', (red_gubbyid,))
    red_hp = cur.fetchone()[0]
    cur.execute('SELECT hp FROM users_gubbies WHERE id = %s', (blue_gubbyid,))
    blue_hp = cur.fetchone()[0]

    if red_hp <= 0:
        print(f"{datetime.now()} | {battle_id} - leaving battle due to red gubby dying")
        await conclude_battle(message, battle_id, blue_userid, input)
        return

    if blue_hp <= 0:
        print(f"{datetime.now()} | {battle_id} - leaving battle due to blue gubby dying")
        await conclude_battle(message, battle_id, red_userid, input)
        return

    # status effects
    for gubby, enemy in [(blue_gubbyid,red_gubbyid), (red_gubbyid,blue_gubbyid)]:
        cur.execute('SELECT be.id, be.status_type, be.strength, be.remaining_duration, be.dormancy_remaining FROM battle_effects be WHERE be.gubby_id = %s', (gubby,))
        effects = cur.fetchall()
        for effect in effects:

            battle_gubby = BattleGubby(gubby)
            enemy_gubby = BattleGubby(enemy)

            if effect[4] > 0:
                cur.execute('UPDATE battle_effects SET dormancy_remaining = dormancy_remaining - 1 WHERE id = %s', (effect[0],))
                conn.commit()
                continue

            match effect[1]:
                case 'hp':

                    if effect[2] > 0:
                        input += f'\n{battle_gubby.name} w4z h34l3d by {icon_emoji('hp')} {int(effect[2])}HP fr0m {icon_emoji('healing')} h34l1ng!!'
                    else:
                        input += f'\n{battle_gubby.name} t00k {-1 * int(effect[2])} d4m4g3 fr0m {icon_emoji('burning')} burn1ng!!!'
                    battle_gubby = BattleGubby(gubby)

                    if effect[2] >= 0:
                        change_hp_gubby(gubby, clamp((effect[2] + get_status_strength(gubby, 'healability')), 0, 999999))
                    else:
                        hp_down = effect[2]
                        if battle_gubby.hp + hp_down <= 0 and get_death_immunity(gubby):
                            output += f"\n{gubby.name}'z {icon_emoji('deathimmunity')} d34th 1mmun1ty n3g4t3d {icon_emoji('burning')} burn1ng!!!"
                            hp_down = -1 * (battle_gubby.hp - 1)
                        change_hp_gubby(gubby, hp_down)

                    if battle_gubby.hp <= 0:
                        input += f'\n{battle_gubby.name} f41nt3d!\n{get_username(enemy_gubby.owner_id)} w0n d4 b4ttl3!!!'
                        print(f"{datetime.now()} | {battle_id} - leaving battle due to gubby dying from burning")
                        await conclude_battle(message, battle_id, enemy_gubby.owner_id, input)
                        return

                case 'hp_1':
                    cur.execute("UPDATE users_gubbies SET hp = 1 WHERE id = %s", (gubby,))
                    conn.commit()
                    input += f"\n{battle_gubby.name}'z {icon_emoji('hp')} HP g0t z3t t0 1!!!!"

                case 'replicate':
                    input += f"\n{battle_gubby.name} f4c3d 4 {icon_emoji('replicate')} sh4d0w 0f 4 pr3v10uz 4tt4ck, t4k1ng {int(effect[2])} d4m4g3!!"
                    hp_down = effect[2]
                    if battle_gubby.hp - hp_down <= 0 and get_death_immunity(gubby):
                        output += f"\nBut, {gubby.name} w4z z4v3d by {icon_emoji('deathimmunity')} d34th 1mmun1ty!!!"
                        hp_down = battle_gubby.hp - 1
                    change_hp_gubby(gubby, (-1 * hp_down))
                    battle_gubby = BattleGubby(gubby)
                    if battle_gubby.hp <= 0:
                        input += f'\n{battle_gubby.name} f41nt3d!\n{get_username(enemy_gubby.owner_id)} w0n d4 b4ttl3!!!'
                        print(f"{datetime.now()} | {battle_id} - leaving battle due to gubby dying from replicate")
                        await conclude_battle(message, battle_id, enemy_gubby.owner_id, input)
                        return
                
            cur.execute('UPDATE battle_effects SET remaining_duration = remaining_duration - 1 WHERE id = %s RETURNING remaining_duration', (effect[0],))
            time_left = cur.fetchone()[0]
            conn.commit()
            if time_left == 0:
                cur.execute('DELETE FROM battle_effects WHERE id = %s', (effect[0],))
                conn.commit()
                if effect[1] == 'hp_1':
                    continue
                input += f"\n{battle_gubby.name}'z {get_effect_name(effect[1], effect[2])} r4n 0ut!!"

    red_gubby = BattleGubby(red_gubbyid)
    blue_gubby = BattleGubby(blue_gubbyid)

    # embed
    embed = discord.Embed(title=f'b4ttl3 b3tw33n {blue_username} 4nd {red_username}!!',color=gubbycolour,description=f"1t 1z curr3ntly {turn_username}'z turn!!")
    embed.add_field(name=f"{blue_username}'z gubb3h:",value=f'{blue_gubby.name} ({icon_emoji('hp')} {blue_gubby.hp}/{blue_gubby.maxhp}HP)', inline=False)
    embed.add_field(name=f"{red_username}'z gubb3h:",value=f'{red_gubby.name} ({icon_emoji('hp')} {red_gubby.hp}/{red_gubby.maxhp}HP)')
    embed.add_field(name=blue_username,value=f'{icon_emoji('sp')} {blue_sp}/10 SP', inline=False)
    embed.add_field(name=red_username,value=f'{icon_emoji('sp')} {red_sp}/10 SP')
    if input:
        embed.add_field(name="l4zt turn!!!:",value=input,inline=False)

    view = BattleWaveMenu(battle_id, message, turn_id, opponent)
    await message.edit(content='',embed=embed, view=view)
    await asyncio.sleep(3600)
    if get_battle_status(red_userid) == 'in battle':
        new_embed = discord.Embed(title='z0rry, but d1z b4ttl3 h4z b33n g01ng 0n f0r t00 l0ng...', color=gubbycolour)
        await message.edit(content='',embed=new_embed, view=None)
        cur.execute('DELETE FROM ongoing_battles WHERE id = %s', (battle_id,))
        conn.commit()
        cur.executemany("UPDATE battle_status SET status = 'not battle' WHERE user_id = %s", ((red_userid,), (blue_userid,)))
        conn.commit()

async def initiate_battle(interaction: discord.Interaction, args: tuple):
    message = await interaction.channel.send('1n1t14l1z1ng b4ttl3...')
    share = args[2]
    if get_loyalty() == get_user_id(args[0].name):
        red_user = args[1]
        blue_user = args[0]
    else:
        red_user = args[0]
        blue_user = args[1]
    red_id = get_user_id(red_user.name)
    blue_id = get_user_id(blue_user.name)
    await args[0].send(f"{args[0].mention}, d4 b4ttl3 1z b3g1nn1ng!!! :3")
    cur.executemany("UPDATE battle_status SET status = 'in battle' WHERE user_id = %s", [(red_id,),(blue_id,)])
    conn.commit()
    red_gubby = choice(get_user_gubbies(red_user.name, True))[0]
    blue_gubby = choice(get_user_gubbies(blue_user.name, True))[0]
    cur.execute('INSERT INTO ongoing_battles (red_userid, blue_userid, red_combatant, blue_combatant, turn, share) VALUES (%s, %s, %s, %s, 0, %s) RETURNING id;', (red_id, blue_id, red_gubby, blue_gubby, share))
    conn.commit()
    battle_id = cur.fetchone()[0]
    await defer(interaction)
    await wave_battle(message, battle_id, None)
