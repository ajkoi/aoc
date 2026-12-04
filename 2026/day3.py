with open("day3_input") as input:
    data1 = input.read().split("\n")[:-1]
    #     data1 = """# . . . # . .
    # . . . . . . .
    # . . # . . . #
    # . . . . . . .
    # # . . . # . .
    # . . . . . . .
    # . . # . . . #""".split("\n")
    # data1 = """# # # # # # #\n# # # # # # #\n# # # # # # #\n# # # # # # #\n# # # # # # #\n# # # # # # #\n# # # # # # #""".split(
    # "\n"
    # )
    data = []
    for i in data1:
        data += [i.split(" ")]


def part1():
    arbres = 0
    for ie in range(len(data)):
        for i, j in enumerate(data[ie]):
            if j == "#":
                for ip, jp in enumerate(data[ie][i + 1 :]):
                    # print(ip, jp)
                    if (
                        jp == "#"
                        and ip < len(data)
                        and ie + ip + 1 < len(data)
                        and data[ie + ip + 1][i + ip + 1] == "#"
                        and data[ie + ip + 1][i] == "#"
                    ):
                        print("ARBRE")
                        print(ie, i)
                        print(ie, ip)
                        print(ie + ip)
                        arbres += 1
    return arbres


# un peu plus lisible, après avoir réfléchi un peu
def part2():
    pts = {
        (r, c) for r in range(len(data)) for c, ch in enumerate(data[r]) if ch == "#"
    }
    n = max(len(data), len(data[0]))
    count = 0
    for r, c in pts:
        for dr in range(1, n):
            for dc in range(0, n):
                b = (r + dr, c + dc)
                d = (r - dc, c + dr)
                cc = (r + dr - dc, c + dc + dr)
                if b in pts and d in pts and cc in pts:
                    count += 1
    return count
