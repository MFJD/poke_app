import requests
import json
import pprint
 
 
def choicePokemon() :
    choiceUser = input("Choisir par 'id' ou par 'nom' ? ")
    pokemon = input(f"Quel est {choiceUser} du pokemon ? ")
 
    response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon}")
    data = response.json()
    with open("data.json", "w") as f:
        json.dump(data, f, indent=4)
    return data

def getStat(data) :
    for stat in data["stats"]:
        if stat["stat"]["name"] == "hp":
            hp = stat["base_stat"]
        elif stat["stat"]["name"] == "attack":
            attack = stat["base_stat"]
    return {
        "name": data["name"],
        "hp": hp,
        "attack": attack
    }
 
def comparePok(dataPok1, dataPok2) :
    pok1 = getStat(dataPok1)
    pok2 = getStat(dataPok2)
 
    if pok1['hp'] > pok2['hp'] :
        print(f"{pok1['name']} à plus de HP que {pok2['name']}")
    else :
        print(f"{pok2['name']} à plus de HP que {pok1['name']}")
 
    if pok1['attack'] > pok2['attack'] :
        print(f"{pok1['name']} à plus d'attack que {pok2['name']}")
    else :
        print(f"{pok2['name']} à plus d'attack que {pok1['name']}")
 
def listTypePok():
    response = requests.get("https://pokeapi.co/api/v2/type")
    data = response.json()
 
    listType = []
    for type in data["results"]:
        listType.append(type["name"])
    return listType
 
# dataPok1 = choicePokemon()
# infoPok =  {
#     "id": dataPok1["id"],
#     "name": dataPok1["name"],
#     "types": dataPok1["types"],
#     # "height": data["height"],
#     # "weight": data["weight"],
#     "stats": dataPok1["stats"]
# }
# pprint.pprint(infoPok)
 
# dataPok2 = choicePokemon()
# comparePok(dataPok1, dataPok2)
 
def countPokType() :
    listType = listTypePok()
 
    nbPokType = []
    for type in listType:
        response = requests.get(f"https://pokeapi.co/api/v2/type/{type}")
        data = response.json()
        for p in data["pokemon"]:
            print(p["pokemon"]["name"])
 
countPokType()
 