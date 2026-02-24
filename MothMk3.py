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
from yt_dlp import YoutubeDL
import asyncio
import json
import os

dirname = os.path.dirname(__file__)


MY_GUILD = discord.Object(id = 697578267032420473)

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
            cur.execute("""
            SELECT charname, item_name, item_qty FROM chars 
            INNER JOIN inventory ON chars.char_id = inventory.char_id 
            INNER JOIN items ON inventory.item_id = items.item_id 
            WHERE charname = %s
            """, (character, ))
            return cur.fetchall()

ydl_opts = {
    'format': 'm4a/bestaudio/best',
    'outtmpl': 'music',
    'overwrites': True,
    'postprocessors': [{  # Extract audio using ffmpeg
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'm4a',
    }]
}

def downloadYT(URL):
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download(URL)

def savePlayer():
    pass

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
    dice_input="Input dice using standard format",
    exploding="Does the dice explode on a max roll?",
    secret="Do you want your roll to be secret?",

)
async def roll(interaction:discord.Interaction, dice_input: str = "1d20", exploding: bool = True, secret: bool = False):
    print(f"{interaction.user} has used the roll command with the following inputs {dice_input=} {exploding=} {secret=}")
    outList = []
    totalValue = []
    try:
        input_list = dice_input.split("+")
        for item in input_list:
            if "d" in item:
                number_of_sides = item.split("d")[1]
                number_of_dice = item.split("d")[0]
                outDict = rolldice(n=number_of_sides,d=number_of_dice,e=exploding)
                keys = list(outDict.keys())
                values = list(outDict.values())
                for i in range(len(keys)):
                    if values[i][0] == int(number_of_sides):
                        lineList = [keys[i], f"CRIT! *{sum(values[i])}*", (sum(totalValue)+sum(values[i]))] 
                    else:
                        lineList = [keys[i], f"{sum(values[i])}", (sum(totalValue)+sum(values[i]))] 
                    totalValue.append(sum(values[i]))
                    outList.append(lineList)

            else:
                keys = "Constant"
                values = [int(item)]
                lineList = [keys, f"{sum(values)}", (sum(totalValue)+sum(values))] 
                totalValue.append(sum(values))
                outList.append(lineList)

        table = t2a(
            header = ["Dice", "Total", "Cumulative Total"],
            body = outList,
            footer = ["GRAND TOTAL", sum(totalValue), Merge.LEFT],
            #column_widths=[15, 15, 20],
            style=PresetStyle.double_thin_box
        )
        if len(str(table)) > 2000:
            table = "\n".join(map(str,outList))


    except Exception as inst:
        table=str(inst)
        print(table)
        pass
    finally:
        await interaction.response.send_message(f'```{table}```', ephemeral = secret)

@client.tree.command()
@app_commands.describe(
    character_name="What is your character name",
    stealthdc="Input character StealthDC",
    meleedefencedc="Input character MeleeDefenceDC",
    rangeddefencedc="Input character RangedDefenceDC",
    magicresistancedc="Input character MagicResistanceDC",
    mentalresistancedc="Input character MentalResistanceDC",
    meleeskillability="Input character MeleeSkillAbility",
    rangedskillability="Input character RangedSkillAbility",
    castingskillability="Input character CastingSkillAbility",
    swiftnessability="Input character SwiftnessAbility",
    slightofhandability="Input character SlightOfHandAbility",
    arkanaability="Input character ArkanaAbility",
    historyability="Input character HistoryAbility",
    religionability="Input character ReligionAbility",
    perceptionability="Input character PerceptionAbility",
    insightability="Input character InsightAbility",
    medicineability="Input character MedicineAbility",
    intimidationability="Input character IntimidationAbility",
    deceptionability="Input character DeceptionAbility",
    persuasionability="Input character PersuasionAbility",
    performanceability="Input character PerformanceAbility",
    species="Input character species",
    secret="Do you want your roll to be secret?",

)
async def new_character(interaction:discord.Interaction,character_name:str ,stealthdc: int, meleedefencedc: int, rangeddefencedc: int, magicresistancedc: int, mentalresistancedc: int, meleeskillability: int, rangedskillability: int, castingskillability: int, swiftnessability: int, slightofhandability: int, arkanaability: int, historyability: int, religionability: int, perceptionability: int, insightability: int, medicineability: int, intimidationability: int, deceptionability: int, persuasionability: int, performanceability: int, species: str, secret: bool = False):
    chardict = {
        "stealthdc" : stealthdc,
        "meleedefencedc" : meleedefencedc,
        "rangeddefencedc" : rangeddefencedc,
        "magicresistancedc" : magicresistancedc,
        "meleeskillability" : meleeskillability,
        "rangedskillability" : rangedskillability,
        "castingskillability" : castingskillability,
        "swiftnessability" : swiftnessability,
        "slightofhandability" : slightofhandability,
        "arkanaability" : arkanaability,
        "historyability" : historyability,
        "religionability" : religionability,
        "perceptionability" : perceptionability,
        "insightability" : insightability,
        "medicineability" : medicineability,
        "intimidationability" : intimidationability,
        "deceptionability" : deceptionability,
        "persuasionability" : persuasionability,
        "performanceability" : performanceability,
        "species" : species.upper()
    }
    filename = os.path.join(dirname, f'characters/{character_name}.json')
    with open(filename,"w") as f:
        json.dump(chardict,f)
        
    await interaction.response.send_message(f'Created character {character_name}', ephemeral = secret)

@client.tree.command()
@app_commands.describe(
    character_name="What is your character name",
    secret="Do you want your action to be secret?",

)
async def set_default_character(interaction:discord.Interaction,character_name:str,secret: bool = False):
    with open(f"defaultchars.json","r") as f:
        charsdict = json.load(f)
        charsdict[interaction.user.id] = character_name
    with open(f"defaultchars.json","w") as f:   
        json.dump(charsdict,f)
    await interaction.response.send_message(f'Set user {interaction.user} default character to {character_name}', ephemeral = secret)

"""
@client.tree.command()
@app_commands.describe(
    character_name="What is your character name",
    secret="Do you want your action to be secret?",

)
async def initialise(interaction:discord.Interaction,character_name:str,secret: bool = False):
    charsdict = {}
    charsdict[interaction.user.id] = character_name
    with open(f"defaultchars.json","w") as f:   
        json.dump(charsdict,f)
    await interaction.response.send_message(f'Set user {interaction.user.id} default character to {character_name}', ephemeral = secret)
"""
@client.tree.command()
@app_commands.describe(skill="Which skill are you checking")
@app_commands.choices(skill=[
    app_commands.Choice(name="Melee Skill Ability",value="meleeskillability"),
    app_commands.Choice(name="Ranged Skill Ability",value="rangedskillability"),
    app_commands.Choice(name="Casting Skill Ability",value="castingskillability"),
    app_commands.Choice(name="Swiftness Ability",value="swiftnessability"),
    app_commands.Choice(name="Slight Of Hand Ability",value="slightofhandability"),
    app_commands.Choice(name="Arkana Ability",value="arkanaability"),
    app_commands.Choice(name="History Ability",value="historyability"),
    app_commands.Choice(name="Religion Ability",value="religionability"),
    app_commands.Choice(name="Perception Ability",value="perceptionability"),
    app_commands.Choice(name="Insight Ability",value="insightability"),
    app_commands.Choice(name="Medicine Ability",value="medicineability"),
    app_commands.Choice(name="Intimidation Ability",value="intimidationability"),
    app_commands.Choice(name="Deception Ability",value="deceptionability"),
    app_commands.Choice(name="Persuasion Ability",value="persuasionability"),
    app_commands.Choice(name="Performance Ability",value="performanceability")
])
@app_commands.describe(secret="Do you want your action to be secret?")
@app_commands.describe(modifier="Is there a modifier to this roll?")
async def action(interaction:discord.Interaction,skill: app_commands.Choice[str], modifier:int = 0,secret: bool = False):
    with open(f"defaultchars.json","r") as f:
        charsdict = json.load(f)
        print(charsdict)
        character = charsdict[str(interaction.user.id)]
    print("step 2")
    filename = os.path.join(dirname, f'characters/{character}.json')
    with open(filename,"r") as f:
        skillsdict = json.load(f)
    print(skillsdict)
    skillvalue = int(skillsdict[skill.value])
    skillvalue = skillvalue + modifier
    print(f"{skillvalue=}")
    overflow = ((skillvalue//10))
    if overflow < 0:
        overflow = 0
    rollout = rolldice((20+overflow),1,False)
    result = sum(list(rollout.values())[0])
    if result >= 20:
        crit = "***CRIT SUCCESS***"
    elif result == 1:
        crit = "***CRITICAL COCKUP!***"
    else:
        crit = ""
    output = f"""
    Rolling for {skill.name}\nRolled 1d{20+overflow} : **{result}** {crit} \nDice + Skill + Modifier : **{result}** + {skillvalue-modifier} + {modifier} = **{result + skillvalue}**
    """

    await interaction.response.send_message(output, ephemeral = secret)

@client.tree.command()
@app_commands.describe(skill="Which defence stat are you checking")
@app_commands.choices(skill=[
    app_commands.Choice(name="Stealth DC",value="stealthdc"),
    app_commands.Choice(name="Melee Defence DC",value="meleedefencedc"),
    app_commands.Choice(name="Ranged Defence DC",value="rangeddefencedc"),
    app_commands.Choice(name="Magic Resistance DC",value="magicresistancedc"),
])
@app_commands.describe(secret="Do you want your action to be secret?")
@app_commands.describe(modifier="Is there a modifier to this roll?")
async def defence(interaction:discord.Interaction,skill: app_commands.Choice[str], modifier:int = 0,secret: bool = False):
    with open(f"defaultchars.json","r") as f:
        charsdict = json.load(f)
        character = charsdict[str(interaction.user.id)]
    filename = os.path.join(dirname, f'characters/{character}.json')
    with open(filename,"r") as f:
        skillsdict = json.load(f)
    skillvalue = int(skillsdict[skill.value])
    skillvalue = (skillvalue-10)//2
    skillvalue = skillvalue + modifier
    overflow = ((skillvalue//10))
    if overflow < 0:
        overflow = 0
    rollout = rolldice((20+overflow),1,False)
    result = sum(list(rollout.values())[0])
    if result >= 20:
        crit = "***CRIT SUCCESS***"
    elif result == 1:
        crit = "***CRITICAL COCKUP!***"
    else:
        crit = ""
    output = f"""
    Rolling for {skill.name}\nRolled 1d{20+overflow} : **{result}** {crit} \nDice + Skill derived from DC + Modifier : **{result}** + {skillvalue-modifier} + {modifier} = **{result + skillvalue}**
    """

    await interaction.response.send_message(output, ephemeral = secret)

    
@client.tree.command()
@app_commands.describe(

    secret="Do you want your roll to be secret?",

)
async def body(interaction:discord.Interaction,secret: bool = False):
    rollout = rolldice(20,1,False)
    result = sum(list(rollout.values())[0])
    with open(f"defaultchars.json","r") as f:
        charsdict = json.load(f)
        character = charsdict[str(interaction.user.id)]
    filename = os.path.join(dirname, f'characters/{character}.json')
    with open(filename,"r") as f:
        skillsdict = json.load(f)
    speciesvalue = str(skillsdict["species"])
    filename = os.path.join(dirname, f'species/{speciesvalue}.json')
    with open(filename,"r") as f:
        bodydict = json.load(f)
    output = bodydict[str(result)]
    response = f"Rolled {result} \n{character} has been hit in the **{output.upper()}**"
    await interaction.response.send_message(response, ephemeral = secret)
""" 
@client.tree.command()
@app_commands.describe(
    url="Input URL of video",
    secret = "Do you want the response to be a secret?"
)
async def play(interaction:discord.Interaction, url:str, secret:bool = True):
    try:
        #try: await vc.disconnect()
        #except: pass
        print(f"{interaction.user} has used the play command with the following inputs {url=}, {secret=}")
        await interaction.response.defer()
        downloadYT(url)
        voice_channel = interaction.user.voice.channel
        global vc
        vc = await voice_channel.connect()
        vc.play(discord.FFmpegPCMAudio(source="music.m4a"))
        if not secret:
            await interaction.followup.send(f'playing {url}')
        else:
            await interaction.followup.send(f'playing ***TOP SNEAKY***')
    except Exception as inst:
        print("FUCK!")
        await interaction.response.send_message(f"FUCK!")

@client.tree.command()
@app_commands.describe()
async def disconnectvc(interaction:discord.Interaction):
    print(f"{interaction.user} has used the disconnectvc command")
    await vc.disconnect()
    await interaction.response.send_message(f'disconnected')
 """

""" @client.tree.command()
@app_commands.describe(
    character="Input name of character (case sensitive)",
)
async def inventory(interaction:discord.Interaction, character:str):
    print(f"{interaction.user} has used the inventory command with the following inputs {character=}")
    pageDict = {}
    try:
        outList = inventoryReturn(character=character)

        count = (len(str(outList)) // 200)+1
        num_of_responses = len(outList) // count
        beginning = 0
        Escape = False
        for i in range(num_of_responses):
            n=beginning+num_of_responses
            if n > len(outList):
                n=len(outList)
                escape = True
            print(f"{beginning=} {n=}")
            item = outList[beginning:n]
            if item == []:
                break
            table = t2a(
                header = ["Name", "Item", "Quantity"],
                body = item,
                style=PresetStyle.double_thin_box
                )
            beginning=n
            if Escape == True:
                break
            
            pageDict[i]=table
    
        pages = len(pageDict)-1
        cur_page = 0

        await interaction.response.send_message(f'```{pageDict[cur_page]}```')

        message = await interaction.original_response()
        await message.add_reaction("◀️")
        await message.add_reaction("▶️")
        def check(reaction, user):
            return user == interaction.user and str(reaction.emoji) in ["◀️", "▶️"]
            # This makes sure nobody except the command sender can interact with the "menu"
        
        #print(f"{pageDict=}")

        while True:
            try:
                reaction, user = await client.wait_for("reaction_add", timeout=60, check=check)
                # waiting for a reaction to be added - times out after x seconds, 60 in this
                # example

                if str(reaction.emoji) == "▶️" and cur_page != pages:
                    cur_page += 1
                    await message.edit(content=f'```{pageDict[cur_page]}```')
                    await message.remove_reaction(reaction, user)

                elif str(reaction.emoji) == "◀️" and cur_page > 0:
                    cur_page -= 1
                    await message.edit(content=f'```{pageDict[cur_page]}```')
                    await message.remove_reaction(reaction, user)

                else:
                    await message.remove_reaction(reaction, user)
                    # removes reactions if the user tries to go forward on the last page or
                    # backwards on the first page
            except asyncio.TimeoutError:
                await message.delete()
                break
                # ending the loop if user doesn't react after x seconds

    except Exception as inst:
        await interaction.response.send_message(f'```{str(inst)}```') """

with open("token.txt") as f:
    token = f.read()

client.run(token)