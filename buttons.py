# buttons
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

from gubby_games_functions_simple import get_gummy_stats
from button_functions import *

async def defer(interaction: discord.Interaction):
    try:
        await interaction.response.defer()
    except discord.errors.InteractionResponded:
        pass

class View(discord.ui.View):
    def __init__(self, buttons: list[dict]):
        super().__init__(timeout=None)
        for button_data in buttons:
            button = discord.ui.Button(label=button_data["label"],
                                       style=button_data["style"])
            button_callback = self.custom_callback(button_data["func"], button_data["args"])
            button.callback = button_callback
            if not "disabled" in button_data:
                button.disabled = False
            else:
                button.disabled = button_data["disabled"]
            self.add_item(button)

    def custom_callback(self, func, args):
        async def callback(interaction: discord.Interaction):
            await func(interaction, args)
        return callback

async def timeout_edit(message, time: int, content=None, embed=None, view=None):
    await asyncio.sleep(time)
    await message.edit(content=content, embed=embed, view=view)

# dropdown menu
class MultiDropdown(discord.ui.View):
    def __init__(self, dropdowns: list, submit_text: str, func: function, args: tuple, author, disabled=False):
        super().__init__()

        self.dropdown_list = []
        self.author = author

        for dropdown in dropdowns:

            self.dropdown_list.append(dropdown)
            self.add_item(dropdown)

        submit = discord.ui.Button(label=submit_text,style=discord.ButtonStyle.green)
        submit_callback = self.custom_callback(func, args)
        submit.callback = submit_callback
        submit.disabled = disabled
        self.add_item(submit)

    def custom_callback(self, func, args):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.author.id:
                await interaction.response.send_message("d1z m3nu 1znt f0r y0u!", ephemeral=True)
                return
            fully_filled = True
            results = []
            for dropdown in self.dropdown_list:
                if not dropdown.values:
                    fully_filled = False
                else:
                    results.append(dropdown.values)
            if not fully_filled:
                await interaction.response.send_message("y0u h4v3 t0 f1ll 3v3ryth1ng 1n f1rzt...", ephemeral=True)
                return
            await func(interaction, args, results)
            for item in self.children:
                item.disabled = True
            await interaction.message.edit(view=self)
            self.stop()
        return callback

class GummySelect(discord.ui.Select):
    def __init__(self):
        g_emojis = get_gummy_stats("Gubby Gummies", ['emoji_name', 'emoji_id'])
        b_emojis = get_gummy_stats("Blackcurrant Gummies", ['emoji_name', 'emoji_id'])
        s_emojis = get_gummy_stats("Strawberry Gummies", ['emoji_name', 'emoji_id'])
        super().__init__(placeholder = "ch00z3 wh4t typ3 0f gumm3h t0 f33d m3h!!! :3",
                    options = [discord.SelectOption(label="Gubby Gummies",emoji=f"<:{g_emojis[0]}:{g_emojis[1]}>"),
                    discord.SelectOption(label="Blackcurrant Gummies",emoji=f"<:{b_emojis[0]}:{b_emojis[1]}>"),
                    discord.SelectOption(label="Strawberry Gummies",emoji=f"<:{s_emojis[0]}:{s_emojis[1]}>")])

    async def callback(self, interaction):
        await interaction.response.defer()

class GummyAmountSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(placeholder = "ch00z3 h0w m4ny gumm3hz y0u w4nt t0 f33d m3h!! :3",
                    options = [discord.SelectOption(label="1"),
                    discord.SelectOption(label="5"),
                    discord.SelectOption(label="10"),
                    discord.SelectOption(label="Until Next Level"),
                    discord.SelectOption(label="Max"),
                    discord.SelectOption(label="Until Fully Healed")])


    async def callback(self, interaction):
        await interaction.response.defer()


