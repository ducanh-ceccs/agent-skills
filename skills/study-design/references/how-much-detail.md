# How much detail, and which reasons count

For when a design feels tangled, when somebody asks whether a simple version will do, when a cheap model and an expensive one stand side by side, or when the reason given for a choice is that it exists.

## Simple enough

When a design feels tangled, name the one thing you are worried about and look for the simplest approach that deals with it.

| A simple version will do when | It needs more when |
|---|---|
| a rough estimate of its error is small beside the difference you are looking for | the error runs one way and falls on the very thing you measure |
| the part is not what the question is about | the simple version behaves as the real thing never would, in the place you are looking |
| the detail would need data nobody has, and guesses across its plausible range hardly move the answer | the property left out is the one being asked about |

That a more realistic version exists is no reason to switch to it, and "good enough" is none until you have said for what. When your own estimate shows that a part is small, draw a consequence from it, and do not let the percentage draw it for you. A ranking of two close options can turn on half a percent, while ten percent of a total nobody uses can rest. Ask what the question turns on, how the part compares with the uncertainty of the result, whether it always pushes the same way, and what it means for those it falls on. Then recommend leaving it out, bounding it or modelling it, and say which of these decided. "It would be correct in principle" is no reason by itself, and neither is "it is only two percent".

When a cheap model and an expensive one stand side by side, the expensive one earns its place with what the cheap one cannot show. Then ask what that result moves with. A figure that follows one input nearly one to one is that input read back, and the part worth telling is how the model turns the one into the other. Where both give the same, the expensive one has checked the cheap one, and the claim stands on more.

## Reasons that only sound like reasons

It is already coded. We used it last time. It was approved. The lead mentioned it. These say how you got here and leave open whether it is right. Their opposites, "we do not do that", "it was not planned" or "nobody has used such a measure", are no reason for rejecting something either. The last one is a reason to look closer: ask what the people who measure this for a living would object to, and find out whether they are right.

A precedent is different. It is evidence when its purpose and conditions are close to yours. You do not need one in order to propose something. Look at how others met the same need, and say where your case differs. The mistake that is hard to notice is to start from what is running and then collect papers that support it. A useful order for presenting a choice is: what is required, what the options are, which one and why, and only at the end what already exists. Cost is a real reason of its own kind. Between two sound options take the cheaper one, and say that this was why. For a supporting step outside your own field, a published procedure taken whole spares you from arguing for a design of your own. It does not spare you from checking that it was meant for this use, that its assumptions hold for your data, and that your implementation reproduces a case with a known answer.
