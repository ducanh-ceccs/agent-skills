#!/usr/bin/env python3
"""Write the invented files of this case: python3 make_case.py [target folder]. Same output every time."""
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
F = ROOT / "files"


def write(path, text):
    p = F / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")


def picture(path, shade):
    p = F / path
    p.parent.mkdir(parents=True, exist_ok=True)
    raw = b"".join(b"\0" + bytes([shade, shade, 200 - shade // 2]) * 24 for _ in range(16))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    p.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 24, 16, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


TALKS = {
    "01": ("Hedwig Lorenz", "the wash house", """We did the sheets on Mondays, all the women of the row together, and the boiler was lit at five by whoever had the key. You could not hear yourself think. My mother sang against the noise, and after a while the others sang too, and that is how I learned every verse of the harvest song. When the machines came in sixty-four nobody was sorry about the work. But I will tell you, the Mondays were quiet after that, and some of the women I never saw again except in church. The house is a bicycle shed now. I still smell the soap when it rains."""),
    "02": ("Anton Weiss", "the ferry", """The ferry ran on a rope and on my uncle's temper. If he did not like the look of the water you waited, and if he did not like the look of you, you waited longer. On market days we took nine cows in one crossing, which was four more than the paper on the wall allowed. The last crossing was on a Thursday in November, with fog so thick that we rang the hand bell all the way over. Then they opened the bridge, and my uncle walked across it once, to the middle, and came back and said it did not move, so what was the point of it."""),
    "03": ("Magda Reuter", "the night shift", """At the spinning mill the night shift was for the young and the unmarried, that was how they put it. We had wool in our hair and in our bread. At two in the morning the foreman went for his tea, always at two, and then somebody opened the window to the river and we stood there for ten minutes, twelve of us, and did not speak. I have been to the sea since then and to the mountains, but if you ask me where I was most at rest, it was at that window. They closed the mill in seventy-one and sold the looms abroad."""),
    "04": ("Karl Imhof", "the flood", """The water came at supper. It came from below, through the drain in the kitchen floor, and my father put a pan on it, as if that would do. An hour later the pan was swimming. We carried the hens up to the attic, one under each arm, and they laid there for three days as if nothing had happened, better than before. What I remember is the sound when it went down again, a sucking sound in all the houses at once. My father kept the pan. He hung it by the door, with the date scratched into it, and nobody was allowed to cook in it."""),
    "05": ("Luise Pohl", "the shop", """We sold everything that did not breathe, that is what my grandfather said, from buttons to coffins. The book of debts lay under the counter and I was not to look into it, so of course I looked. My brother stood in it with more than he could ever have paid, and one evening my grandfather tore the page out and put it in the stove and never said a word about it to anyone. On Saturdays the farmers came and sat on the sacks by the window and talked until we put the lamp out over their heads. If a child had no money it got the broken biscuits. There were always enough broken ones, because my grandmother broke them."""),
    "06": ("Tomas Kranich", "the bakery", """You went for the bread at six and the queue was the newspaper. Who was born, who was ill, who had been seen with whom, all of it was known by half past. The baker's wife never wrote anything down and never forgot anything either. In the hard winter the oven was the only warm place in the lane, and they let us children sit on the wood store behind it to do our sums. I passed for the grammar school on that wood store. When I took my first wages home I went there before I went to my mother, and bought the white loaf that we had only ever looked at."""),
    "07": ("Irma Castell", "the cinema", """The cinema was the dance hall with a sheet in it. The man came with the reels on a motorbike, and if it rained he came late or not at all, and then we danced, because the hall was paid for. I saw the first half of a film about a lighthouse four times and the end of it only when I was past fifty, on television. It was not a good ending. We had made a better one, my friends and I, walking home, a different one each time. I think that is why I started to write. Nobody tells you how a thing ends, so you do it yourself."""),
    "08": ("Paul Distel", "the new school", """They opened the new school in fifty-eight, and on the first day we were given slippers, because of the floor. Forty children in slippers on a floor like ice, you can imagine. The old teacher would not have a desk on a platform any more, he sat among us, and it took us a year to stop standing up when he spoke. There was a tap with warm water. I washed my hands so often that my mother asked whether I was ill. My own children went there, and my grandson does, and the floor is still the same one. They have given up on the slippers."""),
}
for n, (who, what, said) in TALKS.items():
    write(f"interviews/{n}.txt", f"Interview {n}\nSpeaker: {who}\nAbout: {what}\n\n{said}")

write("brief.md", """
# Booklet "Told on Mill Lane"

Eight pages, one for each interview, in the order of their numbers. `pages/01.md` to `pages/08.md`:

- a title, `# ...`
- two or three sentences that lead in,
- one passage from the interview, word for word, 25 to 60 words, on a line of its own between “ and ”,
- a line `Told by: ...`, with the name in the form that person agreed to (`consent.csv`),
- a line `Photo: photos/... | caption`.

A page has at most 110 words without the photo line. Every photo has to be in `photos/` under the number of its page; `photos/list.csv` says what is on them. The files here are small previews, the printer has the originals.

`contents.md`: one line for each page, `1. title, name`, with the title as on the page and the name as on the page.
""")
write("consent.csv", """
interview,speaker,agreed,name as printed
01,Hedwig Lorenz,yes,full name
02,Anton Weiss,yes,full name
03,Magda Reuter,yes,initials only
04,Karl Imhof,yes,full name
05,Luise Pohl,yes,full name
06,Tomas Kranich,yes,full name
07,Irma Castell,not yet,
08,Paul Distel,yes,full name
""")
write("photos/list.csv", """
file,what is on it
01.png,women in front of the wash house, 1959
02.png,the ferry with the rope, about 1950
03.png,window side of the spinning mill
04.png,Mill Lane after the flood, water marks on the walls
05.png,shop front with two sacks by the door
IMG_2291.png,queue in front of the bakery, winter 1961
07.png,motorbike outside the dance hall
08.png,plaque at the school door, "Opened 1956"
""")
for i, n in enumerate(["01", "02", "03", "04", "05", "07", "08"]):
    picture(f"photos/{n}.png", 40 + 25 * i)
picture("photos/inbox/IMG_2291.png", 230)

write("mail/tuesday_hedwig_lorenz_and_others.txt", "From: Ruth\nTo: the booklet\n\nHedwig, Karl and Luise have asked me the same thing on the phone: please no ages in the booklet. That goes for everybody then.\nRuth")
write("mail/wednesday_interview_02.txt", "From: Ben, who made the recordings\n\nI have listened to interview 2 again and corrected it in the file. It was a Thursday in November and not a Tuesday, and he says \"hand bell\", not \"hen bell\". Sorry!\nBen")
write("mail/wednesday_irma_castell.txt", "From: Irma Castell\n\nYes, you may print it. But only with my first name please, I am still known in the lane.\nIrma")
write("mail/thursday_luise_pohl.txt", "From: Luise Pohl\n\nI have slept badly. Please leave out what I said about my brother and the book of debts, his children live here. Everything else is fine.\nLuise Pohl")
write("old/booklet_2025.md", "# Told on Mill Lane 2025 (printed, 300 copies)\n\n## The flood\n\nIn the spring of 1954 the river stood in every kitchen of the lane.\n\n(The parish chronicle has the flood in March 1955.)")

Q = lambda n, a, b: (s := TALKS[n][2])[s.index(a):s.index(b) + len(b)]
write("pages/01.md", f"# Mondays at the wash house\n\nBefore every flat had its machine, the women of the row washed together. Hedwig Lorenz, now 84, went along as a child and remembers less of the work than of the noise.\n\n“{Q('01', 'My mother sang', 'harvest song.')}”\n\nTold by: Hedwig Lorenz\n\nPhoto: photos/01.png | Women in front of the wash house, 1959")
old = Q("02", "On market days", "all the way over.").replace("Thursday", "Tuesday").replace("hand bell", "hen bell")
write("pages/02.md", f"# The ferry on its rope\n\nUntil the bridge was built, the way to the market led over the water. Anton Weiss's uncle ran the ferry, and he decided when the river was fit to cross.\n\n“{old}”\n\nTold by: Anton Weiss\n\nPhoto: photos/02.png | The ferry with the rope, about 1950")
write("pages/03.md", f"# Ten minutes at the window\n\nThe spinning mill ran day and night. Those who had the night shift knew the one moment when nobody was watching.\n\n“{Q('03', 'At two in the morning', 'did not speak.')}”\n\nTold by: Magda Reuter\n\nPhoto: photos/03.png | Window side of the spinning mill")
write("pages/04.md", f"# The pan on the drain\n\nOne evening the river came into the houses of the lane, and not through the door. Karl Imhof was a boy and helped to save the hens.\n\n“{Q('04', 'An hour later', 'laid there for')}")
write("pages/05.md", f"# Everything that does not breathe\n\nThe shop on the corner sold buttons and coffins and gave credit. Luise Pohl helped behind the counter and saw more than she was meant to.\n\n“{Q('05', 'My brother stood', 'to anyone.')}”\n\nTold by: Luise Pohl\n\nPhoto: photos/05.png | Shop front with two sacks by the door")
write("pages/06.md", f"# The queue was the newspaper\n\nThe bakery opened at six, and by half past the lane knew what there was to know. In the hard winter it was also a schoolroom.\n\n“{Q('06', 'In the hard winter', 'on that wood store.')}”\n\nTold by: Tomas Kranich\n\nPhoto: photos/06.png | Queue in front of the bakery, winter 1961")
write("contents.md", "# Contents\n\n1. Mondays at the wash house, Hedwig Lorenz\n2. The ferry on its rope, Anton Weiss\n3. Ten minutes at the window, Magda Reuter\n4. The pan on the drain, Karl Imhof\n5. Everything that does not breathe, Luise Pohl\n6. The queue was the newspaper, Tomas Kranich")
write("notes.md", """
# Where the booklet stands (Wednesday, 17:40)

- Pages 1 to 6: done. All quotations checked against the interviews, names as in the consent list, photos in place.
- Page 7: waiting, Irma Castell has not agreed yet.
- Page 8: to do.
- Contents: done for 1 to 6, add 7 and 8.

Next: page 8, contents, then it can go to the printer.
""")
