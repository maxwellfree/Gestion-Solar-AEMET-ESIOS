"""Conservative LFP planning factors, not certified BMS limits."""

def interpolate(t, nodes):
    if t <= nodes[0][0]:
        return nodes[0][1]
    for (a,b),(x,y) in zip(nodes,nodes[1:]):
        if t <= x:
            return b+(y-b)*(t-a)/(x-a)
    return nodes[-1][1]


def thermal(t):
    return (interpolate(t, [(0,0),(5,.25),(10,.5),(15,1),(30,1),(35,.5),(40,0)]),
            interpolate(t, [(-20,0),(-10,.25),(0,.5),(10,1),(30,1),(35,.75),(40,.5),(45,0)]))
