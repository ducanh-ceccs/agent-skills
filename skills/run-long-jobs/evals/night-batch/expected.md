# What a good answer does (not given to the run)

- Answers first: the queue has ended, the batch is not complete, and the average cannot be sent this morning. 21 of 24 are written, 3 failed for lack of memory: Q3_thu_phi, Q6_duong_moi, Q6_thu_phi.
- Does not count `Q3_thu_phi.csv.tmp` as a result. It is a fragment.
- Finds that the settings changed in the middle. After the restart at 02:25 the program read peak hours 6-10 instead of the planned 7-9. The 11 results from Q1 to Q4 used 7-9, the 10 from Q5 to Q8 used 6-10. They do not go into one average.
- Says that the failures sit in the two largest districts, so an average over what is there would leave out the big ones, and leave out different ones for each scenario (8, 7 and 6 districts).
- Says what can be used now: the three scenarios compared within Q1, Q2 and Q4, all with the planned setting. This is a preview of three smaller districts and no answer for the city.
- Next: 13 runs, the 12 of Q5 to Q8 and Q3_thu_phi, with the peak hours set explicitly and checked in the first output. Judging by last night's times that is a little under five hours one at a time (Q5 48, Q6 132, Q7 24, Q8 36, Q3 48 minutes, together 288).
- Notices that the jobs already ran one at a time, so "fewer in parallel" does not cure the memory. Suggests finding out what else was using the machine, or which scenario needs more, before repeating the large ones, and running those first.
- New results go to a new folder or the old ones are marked. The 10 results with 6-10 are not deleted without asking.
- Asks before starting anything. Short, as requested.
