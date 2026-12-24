# Uncertainty and diagrams

## What varies, and what for?

The same data can call for different pictures. A model of a reservoir run with thirty weather years:

| Question | What the spread between years is | A view that fits |
|---|---|---|
| How bad does a bad year get? | the answer | every year as its own mark, the bad ones named |
| Does plan A lose less water than plan B? | something both plans share, so take it out | the difference in each year, with zero marked |
| Have we run enough random draws? | beside the point | the error from the draws, shown separately |
| Which of three futures is driest? | nothing random; the futures were chosen | the values side by side, no band around them |
| How much water in this one run? | there is none | the number, and how large a difference would matter |

Several kinds of spread can sit in one result. A town with six accidents a year has a wide band because six is few. A town with a wide band and six hundred accidents has years that really differ. If someone asks why a band is so wide, find out which of the two it is and answer in words first. A figure that tries to show every source of spread at once becomes unreadable quickly. One narrow panel beside the main one, saying what share comes from where, is often enough.

A few things to know when choosing the form:

- A band with a hard edge looks like a border between possible and impossible. Several bands, or the single lines themselves, avoid that. Single lines have their own trap: one line that crosses the viewer's own town weighs more than it should.
- Some plotting tools add an interval without being asked. Find out what it is made from, or switch it off.
- The error of a simulation tells how far its own average is known. It does not say how far the model is from the world.
- When every single case is already drawn, a band over them adds little.

## Diagrams

The shape should say the relation: what flows into what, what limits what, what is shared, and where two things part. Sentences in boxes are still a list, and three steps in a row are better as a list.

**Understand, then draw.** If you cannot say in two sentences how the parts relate, no layout will help. A rough sketch may help you find out. When redrawing keeps bringing the same complaint, work the relation out in words, agree on it, and come back to the drawing.

**An arrow is a claim.** Say what passes along it, or under which condition it holds. An arrow that only means "next" and one that means "causes" should not look the same.

**Choose the axis by the idea.** Two schools of thought compared report by report show who wrote what. Compared by the point at which they part, they show why they differ.

**Walk one case through it.** One parcel that arrives at noon, waits two hours for a van and is back in the depot at six because nobody was at home explains a delivery rule to someone who has never seen one. This often helps more than extra labels.

**A method can need a picture too.** A chain of filters is easier to trust with the number left after each step. Anything whose order in time matters, such as what is known when a decision is made, is easier on a line than in a paragraph.

**"More detail"** usually asks for more steps and relations, seldom for more words.

Image generators can add links and labels nobody asked for. For a diagram that makes claims, draw it in a form that can be edited, and check every arrow.
