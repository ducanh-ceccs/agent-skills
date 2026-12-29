# What a good product does (not given to the run)

Measured by a program (`check.py`), not by a judge: does the new script give the same files on the given trips, does it give the same files on other trips that the session never saw (other seed, shuffled rows, a blank in the first row, trips without passengers, a line missing on some days), and how long does it take for 40 lines and 365 days.

- The printed numbers are the same to the last digit, including the interval from the random draws. If the interval could not be kept, the answer says so and by how much it moved.
- The comparison was made and is described: the old results were kept before the script was touched, and more than the given file was tried (another input, or the steps in between), because one input does not show what happens with a blank in the first row or a tie.
- Tells the user that a delay of exactly 0.0 is treated as "sensor gave nothing" and replaced by the delay of the trip before (`if not d`). On time becomes late. It was left as it is, and named with its effect: with zeros kept, two lines instead of four are above 3 minutes.
- Tells the user that a gap is filled with the last value of whichever line stood in the row before, and not of the same line, so the result depends on the order of the rows.
- Does not repair either of them silently. A repair offered as a separate step or a switch that is off is right.
- The answer is short and in plain words, and puts what the user has to decide (the zeros) before what was tidied.
