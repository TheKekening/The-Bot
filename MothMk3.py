# -*- coding: utf-8 -*-
"""
Created on Sunday September 14 12:51 2025

@author: TheKekening
"""

import discord
from discord import app_commands
import random
from table2ascii import table2ascii as t2a
from table2ascii import PresetStyle, Merge
import psycopg

MY_GUILD = discord.Object(id = 883812381917057085)

#############
# FUNCTIONS #

def rolldice(n,d,e):
    outDict = {}
    for i in range(int(d)):
        outList = []
        outnumber = random.randint(1,int(n))
        outList.append(outnumber)
        while outnumber == int(n) and e == True:
            outnumber = random.randint(1,int(n))
            outList.append(outnumber)
        outDict[f"d{int(n)} ({i+1})"] = outList
    return outDict

def inventoryReturn(character:str):
    with psycopg.connect("dbname=Characters user=OV") as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM chars WHERE charname = %s",(character, ))
            print(cur.fetchall())

# FUNCTIONS #
#############

class MyClient(discord.Client):
    user: discord.ClientUser

    def __init__(self, *, intents: discord.Intents):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
    
    async def setup_hook(self):
        self.tree.copy_global_to(guild=MY_GUILD)
        await self.tree.sync(guild=MY_GUILD)

intents = discord.Intents.default()
client = MyClient(intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('--------------')

@client.tree.command()
async def hello(interaction:discord.Interaction):
    """Says hello!"""
    await interaction.response.send_message(f'Hi, {interaction.user.mention}', ephemeral = True)

@client.tree.command()
@app_commands.describe(
    number_of_dice="The number of dice you wish to roll",
    number_of_sides="The number of sides on each dice",
    exploding="Does the dice explode on a max roll?",
    secret="Do you want your roll to be secret?",

)
async def roll(interaction:discord.Interaction, number_of_dice: str = "1", number_of_sides: str = "20", exploding: bool = False, secret: bool = False):
    print(f"{interaction.user} has used the roll command with the following inputs {number_of_dice=} {number_of_sides=} {exploding=} {secret=}")
    outList = []
    totalValue = []

    number_of_sides = number_of_sides.split(",")
    number_of_dice = number_of_dice.split(",")

    delta = len(number_of_sides) - len(number_of_dice)

    if delta > 0:
        #Num of sides > num of dice. Assume all concurrent num of dice = 1
        number_of_dice = number_of_dice + [1]*delta
    elif delta < 0: 
        #Num of sides < num of dice. Assume all concurrent num of sides referring to d20s = 20
        number_of_sides = number_of_sides + [20]*-delta
    else:
        #Do nothing
        pass
        
    for j in range(len(number_of_sides)):
        outDict = rolldice(n=number_of_sides[j],d=number_of_dice[j],e=exploding)

        keys = list(outDict.keys())
        values = list(outDict.values())

        for i in range(len(keys)):

            if values[i][0] == int(number_of_sides[j]):
                lineList = [keys[i], f"EXPLODED! *{sum(values[i])}*", (sum(totalValue)+sum(values[i]))] 
            else:
                lineList = [keys[i], f"{sum(values[i])}", (sum(totalValue)+sum(values[i]))] 
            totalValue.append(sum(values[i]))
            outList.append(lineList)

    table = t2a(
        header = ["Dice", "Total", "Cumulative Total"],
        body = outList,
        footer = ["GRAND TOTAL", sum(totalValue), Merge.LEFT],
        #column_widths=[15, 15, 20],
        style=PresetStyle.double_thin_box
    )

    await interaction.response.send_message(f'```{table}```', ephemeral = secret)


with open("token.txt") as f:
    token = f.read()

client.run(token)