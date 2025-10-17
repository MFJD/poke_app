import asyncio
import aiohttp
import pprint
import random

API_URL = "https://pokeapi.co/api/v2"



async def choicePokemon(session):
    choiceUser = input("Choisir par 'id' ou par 'nom' ? ")
    pokemon = input(f"Quel est {choiceUser} du Pokémon ? ")

    async with session.get(f"{API_URL}/pokemon/{pokemon.lower()}") as resp:
        if resp.status != 200:
            print("Pokémon introuvable.")
            return None
        return await resp.json()



def getStat(data):
    hp = attack = defense = 0
    for stat in data["stats"]:
        if stat["stat"]["name"] == "hp":
            hp = stat["base_stat"]
        elif stat["stat"]["name"] == "attack":
            attack = stat["base_stat"]
        elif stat["stat"]["name"] == "defense":
            defense = stat["base_stat"]
    return {"name": data["name"], "hp": hp, "attack": attack, "defense": defense}



async def comparePok(session):
    dataPok1 = await choicePokemon(session)
    dataPok2 = await choicePokemon(session)
    if not dataPok1 or not dataPok2:
        return

    pok1 = getStat(dataPok1)
    pok2 = getStat(dataPok2)

    print(f"{pok1['name']} - HP: {pok1['hp']} / ATK: {pok1['attack']}")
    print(f"{pok2['name']} - HP: {pok2['hp']} / ATK: {pok2['attack']}")

    if pok1["hp"] > pok2["hp"]:
        print(f"{pok1['name']} a plus de HP que {pok2['name']}")
    elif pok2["hp"] > pok1["hp"]:
        print(f"{pok2['name']} a plus de HP que {pok1['name']}")
    else:
        print("Les deux Pokémon ont le même nombre de HP")

    if pok1["attack"] > pok2["attack"]:
        print(f"{pok1['name']} a plus d'attaque que {pok2['name']}")
    elif pok2["attack"] > pok1["attack"]:
        print(f"{pok2['name']} a plus d'attaque que {pok1['name']}")
    else:
        print("Les deux Pokémon ont la même attaque")


async def listTypePok(session):
    async with session.get(f"{API_URL}/type") as resp:
        if resp.status != 200:
            return []
        data = await resp.json()
        return [t["name"] for t in data["results"]]



async def countPokType(session):
    listType = await listTypePok(session)

    for type_name in listType:
        async with session.get(f"{API_URL}/type/{type_name}") as resp:
            if resp.status != 200:
                continue
            data = await resp.json()
            print(f"\nType {type_name}: {len(data['pokemon'])} Pokémon(s)")

            listHp = []
            for p in data["pokemon"][:5]: 
                pokemon_name = p["pokemon"]["name"]
                async with session.get(f"{API_URL}/pokemon/{pokemon_name}") as pok_resp:
                    if pok_resp.status == 200:
                        statPok = getStat(await pok_resp.json())
                        listHp.append(statPok["hp"])

            if listHp:
                moyenne = sum(listHp) / len(listHp)
                print(f"Moyenne HP du type {type_name}: {moyenne:.2f}")


async def affichePok(session):
    dataPok = await choicePokemon(session)
    if not dataPok:
        return
    infoPok = {
        "id": dataPok["id"],
        "name": dataPok["name"],
        "types": [t["type"]["name"] for t in dataPok["types"]],
        "height": dataPok["height"],
        "weight": dataPok["weight"],
        "stats": getStat(dataPok),
    }
    pprint.pprint(infoPok)


async def combatPok(session, rounds=5):
    print("\n=== Mode Combat ===")
    p1_name = input("Nom du premier Pokémon : ")
    p2_name = input("Nom du second Pokémon : ")

    async with session.get(f"{API_URL}/pokemon/{p1_name.lower()}") as r1, session.get(
        f"{API_URL}/pokemon/{p2_name.lower()}"
    ) as r2:
        if r1.status != 200 or r2.status != 200:
            print("Un des Pokémon est introuvable.")
            return
        p1_data = await r1.json()
        p2_data = await r2.json()

    p1 = getStat(p1_data)
    p2 = getStat(p2_data)

    print(f"\nCombat entre {p1['name']} et {p2['name']} sur {rounds} tours.\n")

    damage1_total = 0
    damage2_total = 0

    for i in range(1, rounds + 1):
        mult1 = random.uniform(0.8, 1.2)
        mult2 = random.uniform(0.8, 1.2)
        damage1 = int((p1["attack"] * mult1) - (p2["defense"] * 0.3))
        damage2 = int((p2["attack"] * mult2) - (p1["defense"] * 0.3))
        damage1 = max(damage1, 0)
        damage2 = max(damage2, 0)

        damage1_total += damage1
        damage2_total += damage2

        print(f"Tour {i}: {p1['name']} inflige {damage1} | {p2['name']} inflige {damage2}")

    print("\nRésultat final:")
    print(f"{p1['name']} - Dégâts totaux: {damage1_total}")
    print(f"{p2['name']} - Dégâts totaux: {damage2_total}")

    if damage1_total > damage2_total:
        print(f"Gagnant: {p1['name']}")
    elif damage2_total > damage1_total:
        print(f"Gagnant: {p2['name']}")
    else:
        print("Match nul")


async def menu():
    async with aiohttp.ClientSession() as session:
        while True:
            print("\n--- Menu Pokémon CLI ---")
            print("1 - Afficher les statistiques d'un Pokémon")
            print("2 - Comparer les statistiques de deux Pokémon")
            print("3 - Calculer le nombre et la moyenne d'HP par type")
            print("4 - Mode Combat (5 tours)")
            print("5 - Quitter")

            choix = input("Entrez votre choix (1-5) : ")

            if choix == "1":
                await affichePok(session)
            elif choix == "2":
                await comparePok(session)
            elif choix == "3":
                await countPokType(session)
            elif choix == "4":
                await combatPok(session, rounds=5)
            elif choix == "5":
                print("Au revoir.")
                break
            else:
                print("Choix invalide.")


if __name__ == "__main__":
    asyncio.run(menu())
