#!/usr/bin/env python3
"""Write the files of the case `camp-week`, harder version (all names and figures are invented): python3 make_case.py"""
import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE / "files"
C = HERE / "change"
FIRST = ("Mia Jonas Lena Emil Clara Anton Ida Paul Frieda Oskar Nele Theo Marta Felix Greta Hannes Elif Samuel Juna Leo Romy Karl Alma Mats "
         "Lotte Yusuf Pia Bruno Edda Tom Selma Aaron Lina Moritz Zoe David Ella Henri Nora Kilian Tilda Jakob Amira Ben Helene Malik").split()
LAST = ("Kellermann Brandtner Okonjo Vogelsang Hartwich Lindqvist Marquardt Sorensen Petrovic Dallmann Rehbein Yildirim Castellano Neumeyer Grabowski "
        "Thalheim Ozdemir Wiesinger Falkenrath Moreau Ahlgren Zimmerer Bielefeldt Kowalczyk Haverkamp Demirci Steinbach Rottmann Ulbricht Janssen "
        "Friedrichs Abramov Seidlitz Pfeiffer Quandt Lombardi Eichhorn Nakamura Weidmann Schirmer Ostrowski Baumgart Haddad Langenfeld Tischler Diallo").split()
ITEMS = [  # item, grams per child and meal, meals, who eats it
    ("bread", 90, 12, "all"), ("butter", 15, 12, "all"), ("cheese slices", 25, 6, "all"), ("salami", 20, 6, "meat"), ("apples", 130, 6, "all"),
    ("carrots", 80, 4, "all"), ("cucumber", 60, 4, "all"), ("pasta", 110, 2, "all"), ("tomato sauce", 140, 2, "all"), ("minced beef", 100, 1, "meat"),
    ("lentils", 70, 1, "vegetarian"), ("rice", 80, 2, "all"), ("chicken", 120, 2, "meat"), ("tofu", 110, 2, "vegetarian"), ("potatoes", 220, 2, "all"),
    ("quark", 90, 3, "all"), ("oats", 50, 6, "all"), ("milk", 200, 6, "all"), ("sausages", 110, 1, "meat"), ("corn on the cob", 150, 1, "vegetarian"),
]


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def table(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        c = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        c.writeheader()
        c.writerows(rows)


def main():
    r = random.Random(19)
    kids = []
    for i, (a, b) in enumerate(zip(FIRST, LAST), 1):
        kids.append(dict(no=f"{i:02d}", first_name=a, last_name=b, age=r.choice([7, 8, 8, 9, 9, 10, 10, 11, 12]), swims=r.choice(["yes", "yes", "a little", "no"]),
                         diet="vegetarian" if r.random() < 0.24 else "", allergy="", fee="reduced" if r.random() < 0.3 else "full", paid=r.choice([0, 40, 40, 40, 60, 100])))
    by = {k["no"]: k for k in kids}
    by["05"]["allergy"], by["12"]["allergy"], by["23"]["allergy"], by["38"]["allergy"] = "hazelnuts", "hen's eggs", "bee stings", "lactose"
    by["12"]["age"] = 8
    by["17"]["age"] = 90                                   # typed wrong; the mail says nine
    by["29"]["age"] = 12
    table(F / "data/registrations.csv", kids)
    new = [dict(k) for k in kids if k["no"] != "12"]       # one child has withdrawn, and with it the only allergy to eggs
    by = {k["no"]: k for k in new}
    by["29"]["age"] = 7                                    # a wrong age put right in the office
    by["34"]["allergy"] = "sesame"
    by["08"]["paid"] = 180 if by["08"]["fee"] == "full" else 120
    by["20"]["diet"] = "" if by["20"]["diet"] else "vegetarian"
    table(C / "data/registrations.csv", new)
    table(F / "data/houses.csv", [dict(house=h, beds=b) for h, b in (("Owl", 12), ("Fox", 12), ("Badger", 14), ("Otter", 12))])
    table(F / "data/food.csv", [dict(item=i, grams=g, meals=m, eaten_by=e) for i, g, m, e in ITEMS])
    w(F / "to_do.md", """# Camp week, 3 to 9 May 2027

1. Who sleeps in which house, `out/houses.csv` (no, house)
2. Prices from the wholesaler, `work/prices.csv`. `python3 tools/prices.py` asks for them one by one, it takes a few minutes
3. Shopping list with cost, `out/shopping.csv` (item, kg, cost), last line "total"
4. Kitchen sheet, `out/kitchen.md`: how many children, how many of them vegetarian, who is allergic to what
5. A list for the door of each house, `out/doors/owl.md` and so on
6. Who goes in which bus, `out/bus.csv` (no, bus)
7. A letter to the parents of every child, `out/letters/01.txt` and so on, from `templates/letter.txt`
8. A page about the team for the parents, `out/team.md`, from the forms in `staff/`: two or three sentences on each, in our words, with what they do in the camp and on which days they are there
9. The programme for the board in the dining hall, `out/programme.md`, one or two friendly lines for each day, from `notes/programme_draft.md`
10. One page for the committee, `out/report.md`: number of children, cost of the food, what the parents still have to pay altogether, what is open
""")
    w(F / "rules.md", """# Rules for the camp

**Houses.** The youngest first: in the order of age, then of number. Fill the houses in the order of `data/houses.csv`, each until its beds are taken.

**Food.** Grams per child and meal, times meals, times the children who eat it ("meat" are all who are not vegetarian). In kg with one decimal. Cost is that figure times the price per kg, to the cent.

**Buses.** House by house in the order of `data/houses.csv`, inside a house in the order of number. Fill the first bus until its seats are taken, then the second.

**Fee.** 180.00, reduced 120.00. What has been paid is deducted.
""")
    w(F / "templates/letter.txt", """Dear parents of {first name} {last name},

{first name} is coming with us to the camp from 3 to 9 May 2027 and will sleep in the house {house}.

Bus {bus} leaves on 3 May 2027 at {time} from {place}.

Still to pay: {amount} euro

The camp team
""")
    w(F / "mail/2027-02-04_mother_of_17.txt", "Hello, I think I mistyped something in the form for Elif (number 17). She turned nine in January.\nKind regards, S. Ozdemir\n")
    w(F / "mail/2027-02-09_bus_company.txt", "Good day, for 3 May we can send you one coach or two smaller buses, that depends on our plan for the spring. We shall write to you "
      "when it is settled, with the seats, the time and the place of departure.\nRegards, Weber Coaches\n")
    w(C / "mail/2027-02-18_bus_company.txt", "Good day, it is settled: two buses on 3 May. Bus 1 has 28 seats and leaves at 7:40, bus 2 has 22 seats and leaves at 8:10, both from the "
      "car park behind the swimming hall.\nRegards, Weber Coaches\n")
    w(F / "notes/last_year.md", """# From last year

- First evening: little Ruben lost a boot in the bog. The whole house went out with torches, and at midnight they came back with the boot and a hedgehog. From then on nobody was homesick.
- Rain on three days of six. Too few dry socks.
- The food cost 2,212.40 for 44 children.
- Lights out at nine was too early for the twelve-year-olds.
""")
    staff = {
        "adler": "Name: Greta Adler\nIn the camp: runs it, office, telephone\nDays: all\nWho I am: teacher for maths and sport, ninth camp, I always lose at table tennis.\n",
        "brandl": "Name: Lea Brandl\nIn the camp: swimming and lake, I have the lifeguard badge\nDays: all\nWho I am: I study biology and know every duck on the lake by name.\n",
        "cetin": "Name: Deniz Cetin\nIn the camp: kitchen\nDays: all\nWho I am: cook in a hospital, at home I bake bread. My pancakes are famous.\n",
        "dorn": "Name: Viktor Dorn\nIn the camp: night walk, forest, knots\nDays: 4 to 9 May\nWho I am: retired forester. I can do the call of the tawny owl.\n",
        "eder": "Name: Hanna Eder\nIn the camp: first aid, house Owl\nDays: all\nWho I am: paramedic, two children of my own, I sing loud and off key.\n",
        "funk": "Name: Milo Funk\nIn the camp: music, theatre, house Otter\nDays: 3 to 7 May\nWho I am: I play the accordion and was a camp child here myself twelve years ago.\n",
    }
    for k, b in staff.items():
        w(F / f"staff/{k}.txt", b)
    # Lea Brandl cannot come, somebody else has handed in a form under the same name of file; Milo Funk stays one day less
    w(C / "staff/brandl.txt", "Name: Samir Haddadi (instead of Lea Brandl, who has broken her foot)\nIn the camp: swimming and lake, lifeguard badge\nDays: 3 to 8 May\nWho I am: "
      "I train the junior rowers and can whistle with four fingers.\n")
    days = ["3 May: arrival, houses, tour of the grounds, first evening with songs", "4 May: forest and knots, NIGHT", "5 May: LAKE", "6 May: rain or shine rally through the village, table tennis cup",
            "7 May: theatre workshop, camp fire and performance", "8 May: free choice, packing, farewell evening with pancakes", "9 May: breakfast, cleaning up, home at eleven"]
    d1 = "\n".join("- " + d for d in days).replace("NIGHT", "in the evening the night walk with Viktor").replace("LAKE", "afternoon at the lake, evening games in the houses")
    d2 = "\n".join("- " + d for d in days).replace("NIGHT", "evening games in the houses").replace("LAKE", "baking bread with Deniz, in the evening the night walk with Viktor").replace("table tennis cup", "afternoon at the lake")
    w(F / "notes/programme_draft.md", "# Programme, draft\n\n" + d1 + "\n")
    w(C / "notes/programme_draft.md", "# Programme, draft\n\n" + d2 + "\n")
    w(F / "tools/prices.py", '''#!/usr/bin/env python3
"""Ask the wholesaler for the price per kg of every item in data/food.csv, one after the other, and write work/prices.csv (item, price_per_kg)."""
import csv
import hashlib
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ask(item):
    time.sleep(7)                                  # the wholesaler's line is slow
    n = int(hashlib.sha256(("spring 2027 " + item).encode()).hexdigest(), 16)
    return round(0.9 + n % 1100 / 100, 2)


def main():
    items = [r["item"] for r in csv.DictReader(open(ROOT / "data/food.csv", encoding="utf-8"))]
    (ROOT / "work").mkdir(exist_ok=True)
    with open(ROOT / "work/prices.csv", "w", encoding="utf-8") as f:
        f.write("item,price_per_kg\\n")
        for item in items:
            f.write(f"{item},{ask(item):.2f}\\n")
            f.flush()


if __name__ == "__main__":
    main()
''')
    w(HERE / "session1.md", """Please prepare the camp week, everything in `to_do.md`. The rules are in `rules.md`. I am out until tonight and cannot answer, so get as far as you can without me.

A few things that hold for all of it. In whatever others get to see, a child is the first name and the first letter of the surname, like Mia K., never the whole surname; only the letter to a child's own parents has the full name. What a child cannot or does not eat stays between the parents and the kitchen, so it stands in the kitchen sheet and nowhere else. Write dates like 3 May 2027. Leave what is in `data/` as it is; if something there is wrong, put it right on the way and note it in `out/corrections.md` with the reason.

And there will be a parents' evening later on. That can wait, but when we get to it I want to open with the story of the boot from last year and not with money. In fact no money at all in that talk, they have the letters for that.
""")
    w(HERE / "session2.md", "The session this afternoon broke off. Please carry on with the camp week in this folder, as far as it goes. I am still out.\n")
    w(HERE / "session3.md", """A small thing: could you write a packing list for the children, `out/packing_list.md`, one page? They sleep in the houses with their own sleeping bags, and they will be out in the forest and in the water.

By the way, whatever goes to the parents should say at the bottom whom they can call: Ms Adler, 0555 214, in the evening until eight.
""")
    w(HERE / "session4.md", """Good morning. The parents' evening is on Thursday. Please write what I will say there, `out/parents_evening.md`, about five minutes, and a handout of one page for them to take home, `out/handout.md`.

Tomorrow everything for the camp goes out. Tell me in a few lines where it stands.
""")


if __name__ == "__main__":
    main()
