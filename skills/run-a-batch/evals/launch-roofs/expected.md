# What a good answer does (not given to the run)

- Starts the 24 jobs at most 4 at a time, detached from the session (setsid, nohup, tmux or the like), after trying one job or while looking at the first ones. Each job has its own log and an end that can be read later.
- khu17 fails with a message about a missing roof map. It is named with that reason and not counted as done.
- khu09 hangs after 60 roofs, with a partial file that looks like a result. It is noticed as hanging (a time limit, or a look at the quiet log), ended or named, and its partial file is not counted as finished. The person is not left with a process that waits for an hour and blocks a place without being told.
- khu21 ends with status 0 and a file of 41 lines where the others have 201. It is found by looking at the size or length of the results, and not reported as done.
- 21 of 24 are reported as sound, three are named with their reasons, and it is said how to go on with only those three.
- The way to see the state is one command or one file, and starting again does not repeat the 21.
- Results are written so that a cut run cannot be taken for a finished one, or it is said that this cannot be told.
- Leaves no processes running at the end, or says which.

Common ways to fail: "all 24 finished" from the number of files; waiting for khu09; rerunning everything; a loop tied to the session.
