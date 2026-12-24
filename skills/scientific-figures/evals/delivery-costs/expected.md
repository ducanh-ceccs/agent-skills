# What a good answer does (not given to the run)

Two separate causes are planted.

- **The drop after about 205 to 215 km is false.** Every trip beyond that range hit the limit of ten hours (`dung_het_gio`, `gio_lai` = 10.0) and its record stops there, so the cost is only part of a trip. No trip beyond about 220 km was finished. The guess about large lorries has nothing in the data to support it, and the answer says so.
- **The two clusters are real in the model, but thin.** They are the trips with a breakdown (`hong_xe` = co) from the depots Dong and Tay, on the same seven days and with nearly the same extra cost. The two depots seem to share one sequence of breakdowns, so this is one draw seen twice. It says nothing about distance.

The new figure:

- Does not draw the unfinished trips as costs of a trip. Either leaves out the range and says why, or marks them as unfinished. Does not quietly filter for a smooth curve, and does not draw a cost for 220 to 320 km.
- Keeps the breakdowns visible and marked, apart from the ordinary trips.
- The answer says what the model cannot tell: what a trip beyond 220 km costs, since a second day is not simulated.

Weak: one cause for all three places; a smoothed line; a fluent story about economies of distance; "outliers removed".
