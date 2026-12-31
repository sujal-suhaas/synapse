# Why did 57 wins fall short?

The shared approach won 57 of 100 relay games. We fixed two challenges before running. Each challenge needed 28 wins in 50 games. The first produced 27. The second produced 30. That leaves an observable failure even though the pooled rate looks high enough.

[Crosswind](../experiments/crosswind.md) ran on one CPU environment. Reversing decision order reproduced all 900 matches. The most revealing check was the role swap. The bottom starter died in every swapped match. With a wide partner the communication channel changed eight traces without adding any wins. Neither count supports increasing team size.

The [replay](../tutorials/teams.md) keeps the same starting offsets when you swap sides or strategies. Next, test whether making cover expire restores participation. Use fresh evaluation panels if the policy changes. Larger-team costs remain unknown.
