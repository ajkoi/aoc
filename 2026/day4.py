with open("day4_data") as d:
    dat = d.read().split("\n")[:-1]


def find(dat):
    for lenpat in range(1, len(dat) + 1):
        for pos in range(lenpat):
            values = set(dat[pos::lenpat])
            values.discard("?")
            if len(values) > 1:
                break
        else:
            return lenpat


def p1():
    return sum(find(row) for row in dat)


def p2():
    return find("".join(i for i in dat))
