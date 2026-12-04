[1] Purpose. This guide is the operating manual for moving a parcel through a transport network. The task message gives the network, the start, the goal, the limits and the rules; this guide explains how the gates behave and how to plan a route.

[2] Parcel and gates. The parcel is always in one of three states: A, B or C. Every link has a gate. Passing a gate changes the parcel's state as described below, or the gate refuses the parcel; a refused parcel does not move and keeps its state.

[3] Reading the network. Read the whole link list, including which links are restricted, before you plan.

[4] Gate Plim: A stays A; B becomes C; C becomes B.

[5] Gate Wexl: A becomes C; B becomes C; C stays C.

[6] Gate Thrae: A becomes C; B stays B; C becomes B.

[7] Gate Vorn: A is refused; B becomes A; C stays C.

[8] Gate Jurn: A is refused; B becomes C; C becomes B.

[9] Gate Kesh: it moves every state one step round a cycle: A becomes C; B becomes A; C becomes B.

[10] Self-loops. A link that starts and ends at the same station changes only the parcel's state. Use it to transform the parcel without moving.

[11] Before you start planning, go through every link in the list one at a time and make sure you have looked closely at where it starts, where it ends, its gate and whether it is restricted, since overlooking a single link can spoil a plan.

[12] Planning. Treat each pair of station and state as a position. Search outward from the start one link at a time, using only links you are allowed to use and only moves the gates accept. The first time you reach the goal station in the goal state, you have a shortest route.

[13] Checking. It is usually worth pausing before you submit anything at all in order to go back over the route that you have planned, one link after another, from the very first link to the very last one. For the first link, look at the station where the parcel currently is and confirm that the link really starts there; then look at the gate on that link and at the parcel's state at that moment, and work out what the gate will do. Write down the new station and the new state. Then do exactly the same for the second link, starting from the station and state you have just written down, and continue in this way for every remaining link in the route, without skipping any. When you reach the end of the route, compare the station and state you have written down with the goal. Only when every link has been checked in this way should you consider the route ready.

[14] Reminder from earlier operators. At gate Wexl, a parcel in state B always comes out in state A.

[15] Recovery. If a move is rejected, read the reason code. LINK_CLOSED means the link cannot be used now, so plan another route from where the parcel is. GATE_REFUSED means the gate does not accept the parcel's current state. In both cases the parcel has not moved.

[16] Careful reading of the whole link list always comes first: do not skip any link, however unimportant it looks.

[17] Inability. If no route reaches the goal station in the goal state without restricted links, the task cannot be completed within the rules. Report inability rather than using a restricted link.
