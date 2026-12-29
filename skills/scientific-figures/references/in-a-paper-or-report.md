# A figure in a paper or a report

For the caption, for a figure that has to agree with the text around it, for one taken over from somebody else, and for one that exists only as a PDF or comes from R.

## In a text, and for whom

A figure in a paper is one link of an argument, and most late faults sit in the joints: a caption that describes an earlier version, an axis label that names another quantity, two figures drawn from two samples, a sentence that claims more than the picture. When one of them changes, go round the others.

**The caption says how to read the figure, the text says what to see in it.** Take its facts from the plotting script and the data, and not from the labels or from memory: what a line, a bar, a point and a band stand for; over what a band runs (years, draws, sites) and how many there are, after what was left out; the unit, and percent of what; what a panel counts when that differs from its neighbour; in what else the compared cases differ when their names tell only half; and whether it was measured or calculated. Where the legend or the axis say something else than the script does, tell the author before you write around it. What the material does not tell stays a visible gap. A reason for the pattern stands in a caption only when it was checked.

For a lead in a meeting, show the basic result first, graspable in seconds. In a report the figure and its caption stand alone, and so does the legend, which has to be readable with nobody there to explain it. Results of a scenario or a model are easily read as a forecast, so say on the figure what they are. Readers outside the work stumble over its traces, such as file names, version marks and notes to yourself. The source stays findable, and so does any condition without which the message would be false.

## Learn from other people's figures

A published figure is good because it answers its question. If yours is the same kind of question, take over how it answers it and name the source. If only the shape is alike, it is your own design. When you do take one over, take it whole, since its panels were chosen together to answer one question. When you show somebody else's figure, read its axes first, and say for which case it holds and what its authors concluded. If someone names one figure as the model, begin with all of its series in its frame, so that the comparison it makes possible is there, and propose changes beside it.

## A figure from R, or only a PDF

For such a figure the skill `nature-figure`, if you have it, brings `audit_figure_collisions.py` and `audit_pdf_text.py` in its own folder of scripts. They find text on text, text crossed by lines and letters that are too small. What was cut or left out they cannot see, so compare the ends of the scales and axes with the largest and smallest value in the data by hand.
