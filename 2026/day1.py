data = [0]  # a remplacer
data2 = [
    57,
    57,
    55,
    57,
    76,
    78,
    57,
    45,
    43,
    78,
    43,
    76,
    43,
    78,
    57,
    45,
    57,
    76,
    43,
    43,
    76,
]


def p1():
    lookup = {}
    max1 = (0, 0)
    max2 = (0, 0)
    max3 = (0, 0)
    for i in data:
        a = lookup.get(i, 0)
        lookup[i] = a + 1
        if lookup[i] >= max1[0]:
            max3 = max2
            max2 = max1
            max1 = (lookup[i], i)
        elif lookup[i] >= max2[0]:
            max3 = max2
            max2 = (lookup[i], i)
        elif lookup[i] >= max3[0]:
            max3 = (lookup[i], i)
    print(max1, max2, max3)
    print(max1[1] * max2[1] * max3[1])


def p2():
    lookup = {}
    for i in data:
        a = lookup.get(i, 0)
        lookup[i] = a + 1

    min1 = min(lookup.items(), key=lambda x: x[1])
    del lookup[min1[0]]
    min2 = min(lookup.items(), key=lambda x: x[1])
    del lookup[min2[0]]
    min3 = min(lookup.items(), key=lambda x: x[1])
    del lookup[min3[0]]
    print(min1, min2, min3)
    print(min1[0] * min2[0] * min3[0])


p2()
