# When many inputs are not certain

For a model with a handful or more of inputs that nobody knows exactly, and the question "does our conclusion survive that?". For one doubtful value, `choosing-a-value.md` is enough. A quick model with few inputs needs steps 1, 2 and 6 and nothing else.

The craft is from the field of sensitivity analysis (Saltelli et al. 2019, https://arxiv.org/abs/1711.11359, read in part: why one input at a time misleads, and which methods count as global). The program is SALib (MIT, in use since 2013). The order of the steps, and what to report, are ours.

1. **Watch the conclusion and not the output.** Write down the sentence that could turn: plan B costs less than plan A, the tank lasts until May. Then follow the quantity it hangs on, such as the gap between the two costs. The price of power may move both totals more than anything else and leave the gap where it was.

2. **Sort the inputs before giving them ranges.** Three kinds get mixed.
   - *Not known well*, such as a price, an efficiency or a life span. These get ranges.
   - *Somebody's choice*, such as a target, a tax or the plan itself. Run the cases side by side. An average over what may be decided answers nobody's question.
   - *Chance inside the model*, such as the weather of a year or which pump fails. More draws or more years, counted apart, because it is noise on top of the other two.

3. **A range is a claim, so it has a source:** what measured values spread over, for this kind of thing and this length of time. Plus and minus 20 % for everything ranks the inputs by that 20 % and not by what is uncertain. Inputs that move together in the world, such as two fuel prices, are drawn together or tied to what moves both.

4. **One at a time first, and not last.** Around the base case it shows the direction of each effect and finds errors, such as cost falling when the price goes up. It says nothing about places where two inputs are both unlucky, and an input that does nothing at the base case may matter elsewhere. That is enough only when the model is close to a straight line in its inputs.

5. **Then move them together,** cheaply first. Morris screening needs 10 to 20 times the number of inputs plus one, and names the few that matter. If shares are wanted as well, Sobol indices for those few need thousands of runs. On the example below the two put the same inputs first, with 100 runs and with 3,072.

   ```python
   # pip install SALib   (1.6 was tried)
   import numpy as np
   from SALib.sample import morris as draw
   from SALib.analyze import morris
   problem = {"num_vars": 4, "names": ["pump price", "pipe life", "leak share", "power price"],
              "bounds": [[40, 75], [15, 40], [0.05, 0.30], [0.08, 0.20]]}
   X = draw.sample(problem, N=20, seed=1)                      # 20 x (4 + 1) = 100 runs
   Y = np.array([cost_b(x) - cost_a(x) for x in X])            # the gap the conclusion hangs on
   print(morris.analyze(problem, X, Y, seed=1).to_df())        # mu_star: how much; sigma: how unevenly, or together with others
   ```

   In Julia, GlobalSensitivity.jl has the same methods (not tried here). `SALib.sample.latin` fills the space evenly, for a picture of the whole. When the model draws random numbers itself, give every run the same draws, or the noise is counted as an effect. An index whose interval is as wide as the difference to the next one does not rank anything.

6. **Look for the place where it turns.** At which value of the leading input does the sentence become false, and does that value lie inside its range? "B is cheaper as long as pumps cost less than 54; offers ran from 40 to 75" tells people what to find out next. Often it is worth more than every index.

7. **Say what it does and does not show.** The conclusion and where it stops, the inputs that can turn it, each range with its source, what was held fixed. "B was dearer in 45 % of the runs" is a statement about the ranges and shapes you drew from. It is a probability only as far as those can be defended by measured spreads, and the band is no confidence interval. When nothing inside its range turns the sentence, one line in the text and a table in the supplement will do.

A run that crashes or gives an absurd answer far from the base case is worth a look before it is thrown away. Moving everything at once is also a hard test of the model, and it finds errors that the base case hides.
