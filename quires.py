import sqlite3
import pandas as pd
db_path='game_analytics.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()


#this addes a character with a cloud ID as if it got pulled down by the cloud 
#and then deleteds that from the db showcasing the D in CURD
def delete_character():
    cloud_id = 31

   
    cursor.execute(
        "INSERT INTO Character (CloudID) VALUES (?)",
        (f"Character_{cloud_id:03d}",)
    )

    character_id = cursor.lastrowid
    conn.commit()

    print(f"\nInserted Character with idCharacter = {character_id}")


    cursor.execute("SELECT idCharacter, CloudID FROM Character WHERE idCharacter = ?", (character_id,))
    row = cursor.fetchone()
    print("Row just inserted:", row)


    cursor.execute(
        "DELETE FROM Character WHERE idCharacter = ?",
        (character_id,)
    )
    conn.commit()

    print(f"Deleted Character with idCharacter = {character_id}")

 
    cursor.execute("SELECT idCharacter, CloudID FROM Character WHERE idCharacter = ?", (character_id,))
    row = cursor.fetchone()

    if row is None:
        print("Confirmed: Row no longer exists in table.")
    else:
        print("Row still exists:", row)

#the next set of code is what I call Soft Delet where I remove something from the db and then filter the info and display only that in the code.
def soft_delete_spell(spell_name):
   cursor.execute(
      "UPDATE Spells SET IsDeleted = 1 WHERE name = ?",
        (spell_name,)
        )
   conn.commit()
   print(f"Soft deleted spell: {spell_name}")

def soft_delete_ability(ability_name):
   cursor.execute(
      "UPDATE Abilities SET IsDeleted = 1 WHERE Name = ?",
        (ability_name,)
        )
   conn.commit()
   print(f"Soft deleted ability: {ability_name}")

def restore_spell(spell_name):
   cursor.execute(
      "UPDATE Spells SET IsDeleted = 0 WHERE name = ?",
        (spell_name,)
        )
   conn.commit()
   print(f"Restored spell: {spell_name}")

def restore_ability(ability_name):
   cursor.execute(
      "UPDATE Abilities SET IsDeleted = 0 WHERE Name = ?",
        (ability_name,)
        )
   conn.commit()
   print(f"Restored ability: {ability_name}")

def active_spells():
   query = "SELECT name FROM Spells WHERE IsDeleted = 0"
   df = pd.read_sql_query(query, conn)
   print("Active Spells:")
   print(df.to_string(index=False))

def active_abilities():
   query = "SELECT name FROM abilities WHERE  IsDeleted = 0"
   df = pd.read_sql_query(query, conn)
   print("Active Abilities:")
   print(df.to_string(index=False))

def deleted_spells():
   query = "SELECT name FROM Spells WHERE IsDeleted = 1"
   df = pd.read_sql_query(query, conn)
   print("Deleted Spells:")
   print(df.to_string(index=False))

def deleted_abilities():
   query = "SELECT name FROM abilities WHERE  IsDeleted = 1"
   df = pd.read_sql_query(query, conn)
   print("Deleted Abilities:")
   print(df.to_string(index=False))


#This here is showing all deaths that happened at a location 
def death_by_locatoin():
   query = """SELECT 
   l.name AS location,
   r.idRoom AS room,
   COUNT(*) AS total
   FROM Death AS d
   LEFT JOIN Location AS l on d.idLocation = l.idLocation
   LEFT JOIN Room AS r ON d.idRoom = r.idRoom
   GROUP BY l.name, r.idRoom
    """
   df = pd.read_sql_query(query, conn)
   return df
#This is showing all death that happened by monsters
def death_by_Monsters():
    query = """SELECT
    l.name,
    d.idRoom,
    m.name
    FROM Death AS d
    LEFT JOIN DeathByMonsters AS dm ON d.idDeath = dm.idDeath
    LEFT JOIN Monsters AS m ON dm.idMonsters = m.idMonsters
    LEFT JOIN Location as l on d.idLocation = l.idLocation
    WHERE m.name IS NOT NULL
    """
    df = pd.read_sql_query(query, conn)
    return df
#this is showing all death that happened by Traps
def Death_by_Traps():
   query = """SELECT
   l.name,
   d.idRoom,
   t.name
   FROM Death as d
   LEFT JOIN DeathByTraps AS dt on d.idDeath = dt.idDeath
   LEFT JOIN Traps AS t ON dt.idTraps = t.idTraps
   LEFT JOIN Location AS l on d.idLocation = l.idLocation
   WHERE t.name IS NOT NULL
   """
   df = pd.read_sql_query(query, conn)
   return df

#this here is all Death by monsters and Traps
def Death_By_All():
   query = """SELECT
        l.name AS location,
        d.idRoom AS room,
        m.name AS cause,
        'Monster' AS type,
        COUNT (*) AS Total
    FROM Death AS d
    LEFT JOIN DeathByMonsters AS dm ON d.idDeath = dm.idDeath
    LEFT JOIN Monsters AS m ON dm.idMonsters = m.idMonsters
    LEFT JOIN Location AS l ON d.idLocation = l.idLocation
    WHERE m.name IS NOT NULL
    GROUP BY l.name, d.idRoom, cause

    UNION ALL

    SELECT
        l.name AS location,
        d.idRoom AS room,
        t.name AS cause,
        'Trap' AS type,
        COUNT (*) AS Total
    FROM Death AS d
    LEFT JOIN DeathByTraps AS dt ON d.idDeath = dt.idDeath
    LEFT JOIN Traps AS t ON dt.idTraps = t.idTraps
    LEFT JOIN Location AS l ON d.idLocation = l.idLocation
    WHERE t.name IS NOT NULL
    GROUP BY l.name, d.idRoom, cause

    ORDER BY location, room
    """
   df = pd.read_sql_query(query, conn)
   return df
# this here is just just getting death that happened by bosses 
def Boss_fight_deaths():
   query = """SELECT
   Name
   FROM Boss
   WHERE Outcome = 'Defeat'
   """
   df = pd.read_sql_query(query, conn)
   return df

#This is adding boss deaths to the Death by all quire
def All_Deaths():
   query = """SELECT
        l.name AS location,
        d.idRoom AS room,
        m.name AS cause,
        'Monster' AS type
    FROM Death AS d
    LEFT JOIN DeathByMonsters AS dm ON d.idDeath = dm.idDeath
    LEFT JOIN Monsters AS m ON dm.idMonsters = m.idMonsters
    LEFT JOIN Location AS l ON d.idLocation = l.idLocation
    WHERE m.name IS NOT NULL

    UNION ALL

    SELECT
        l.name AS location,
        d.idRoom AS room,
        t.name AS cause,
        'Trap' AS type
    FROM Death AS d
    LEFT JOIN DeathByTraps AS dt ON d.idDeath = dt.idDeath
    LEFT JOIN Traps AS t ON dt.idTraps = t.idTraps
    LEFT JOIN Location AS l ON d.idLocation = l.idLocation
    WHERE t.name IS NOT NULL

    UNION ALL

    SELECT
        'Boss Room' AS location,
        'Boss Areana' AS room,
        Name AS couse,
        'Boss' AS type
    FROM Boss
    WHERE Outcome = 'Defeat'

    ORDER BY location, room
    """
   df = pd.read_sql_query(query,conn)
   return df

#I wanted to do more with this quries but have nto learned how to use CTS tables ext to make the quire I watned to do.
def Boss_Fight(outcome,AbilitName,SpellName):
   query = """SELECT
   b.Name
   FROM boss b
   JOIN AbilitiesUsedBoss AS ab ON ab.idBoss = b.idBoss
   JOIN Abilities AS a ON a.idAbilities = ab.idAbilities
   JOIN SpellsUsedBoss AS sb ON ab.idBoss = b.idBoss
   JOIN Spells AS s on s.idSpells = sb.idSpells
   Where b.Outcome =  ?
   AND a.name = ?
   AND s.name = ?
   ORDER BY RANDOM()
   """
   df = pd.read_sql_query(query, conn, params=(outcome, AbilitName, SpellName))
   return df

def Boss_Fight_List():
   query = """SELECT
   b.Name AS Boss,
   a.Name AS Abbilty_Name,
   s.Name AS Spell_Name,
   b.Outcome AS Outcome,
   COUNT (*) AS Total
   FROM Boss as b
   
   JOIN AbilitiesUsedBoss AS ab ON ab.idBoss = b.idBoss
   JOIN Abilities AS a ON a.idAbilities = ab.idAbilities
   JOIN SpellsUsedBoss AS sb ON ab.idBoss = b.idBoss
   JOIN Spells AS s on s.idSpells = sb.idSpells
   GROUP BY a.Name, s.Name, b.Name, b.Outcome
   ORDER BY a.Name, s.Name, b.Name, b.Outcome
   """
   df = pd.read_sql_query(query, conn)
   return df