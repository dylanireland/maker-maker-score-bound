# The first player's score in scoring Maker-Maker games

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.07362](https://hexagonmath.org/2612.07362).

The paper is [paper.tex](paper.tex). It proves a conjecture of G. Bagan, Q. Deschamps, E. Duchêne, B. Durain,
B. Effantin, V. Gledel, N. Oijid and A. Parreau [1, Conjecture 8] about how far the first player of a certain
game can get ahead.

## The game

A board has some points, and certain groups of points are marked on it. Two players take turns, and each
move claims one free point. When all points are claimed, each player counts the groups that belong
completely to them. The score is the first player's number minus the second player's number. The first player
wants a large score, the second player a small one.

Mathematicians call such a board a hypergraph, the points its vertices and the groups its edges. The degree of
a point is the number of groups that contain it, and D is the largest degree on the board.

## The question

The authors of [1] introduced this game and proved that with best play the score is between 0 and D. If no
group is marked twice, the best board they knew was a star: a point x that is a group by itself, and D - 1
groups that consist of x and one other point each. The score there is (D + 1)/2, rounded down. They
conjectured that no board without repeated groups has a score above (D + 1)/2. N. Oijid repeats the
conjecture in a thesis of 2024 [2, Conjecture 6.10].

## The answer

The conjecture is true. The paper shows a little more:

- If every group has at least two points, the score is at most D/2.
- The bound depends on the first move. If the first player begins with x, the score is at most half the degree
  of x, plus one half if x is a group by itself.
- The groups may have weights, which are added up instead of counting the groups.
- Large groups do not help the second player in general. For every k from 2 on and every large D there is a
  board without repeated groups on which every group has k points and the score is D/2, rounded down.

## The idea of the proof

Suppose that the first player has claimed x. A group that contains x can no longer belong to the second
player. So it will bring the first player 1 or 0, and that is the same as one half, plus or minus one half.
The one half is counted at once. What remains is a game on the other points, where the group without x
counts one half for whoever gets all of it. A group that both get a part of only costs the first player
something. In this new game the second player moves first, and it is never a disadvantage to move first. So the
second player can keep the new score at 0 or below, and the first player is left with one half for each
group that contains x (and 1 for x itself, if it is a group).

## An example to play

This board has seven points, x, p, q, a1, a2, b1, b2, and ten groups of three:

    x a1 a2    x b1 b2    p a1 b2    p a2 b1    q a1 b1    q a2 b2
    p q a1     p q a2     p q b1     p q b2

Take x yourself and let a friend move first on the other six points. You can always finish at least one group
ahead (Lemma 7 of the paper has the answers to all moves). Three such boards that share the point x make a
board with 19 points and 30 groups. There D = 6, and the score is 3, which is D/2.

## Check it

    python3 verify.py
    python3 second_check.py

This needs Python 3.8 or later, no other packages and a few seconds for each program. The last line of each has
to be CONFIRMED. The function `solve` in [verify.py](verify.py) knows only the rules and looks at every
position. With it the program checks the bound on all 32,906 boards with one to four points and no repeated
group, and on 1,500 random boards with weights and up to seven points. It then checks the examples.
[second_check.py](second_check.py) is separately written, uses other methods, and solves the board with 19 points
completely. The boards are in [examples.json](examples.json). Both programs are set up to run on GitHub after
every change.

The programs cannot check all boards. That is what the proof is for, and it needs no computer.

## What stays open

For groups of k points, the paper does not say how small D can be so that D/2, rounded down, is still reached.
For k = 3 it is reached for D = 3 and for all D from 6 on. The cases D = 2, 4 and 5 are open in the paper.

## Earlier work and credits

The question, the game and the first bound are due to the authors of [1]. The proof here is a small change in
their proof of the bound D. J. Bensmail and F. Mc Inerney [3, Theorem 2.2] had already proved a bound by half
of what one move can change, for a game in which two players color the edges of a graph. S. Cambie and
M. Provoost [4, Proposition 1] note that this argument applies to two more games. It also gives a second proof
of the bound here. A search on 23 and 24 December 2026 found no earlier proof of the conjecture.

The examples, the proofs, the programs and the text were made with generative AI tools under the author's
direction. The author takes full responsibility for the contents.

1. G. Bagan, Q. Deschamps, E. Duchêne, B. Durain, B. Effantin, V. Gledel, N. Oijid and A. Parreau, [Incidence,
   a scoring positional game on graphs](https://arxiv.org/abs/2211.01083), *Discrete Mathematics* 347 (2024),
   no. 8, 113570. Preprint of 2022.
2. N. Oijid, [Complexity of positional games on graphs](https://theses.hal.science/tel-04743945), Ph.D. thesis,
   Université Claude Bernard Lyon 1, 2024.
3. J. Bensmail and F. Mc Inerney, [On a vertex-capturing game](https://doi.org/10.1016/j.tcs.2022.04.050),
   *Theoretical Computer Science* 923 (2022), 27-46.
4. S. Cambie and M. Provoost, [On edge-colouring-games by Erdős, and Bensmail and Mc
   Inerney](https://arxiv.org/abs/2505.03497), 2025.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper, text and data: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
