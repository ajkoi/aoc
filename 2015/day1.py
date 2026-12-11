d = [0]  # input a mettre
c = 0
for i, j in enumerate(d):
    print(c)
    if j == ")":
        c -= 1
    else:
        c += 1

    if c == -1:
        print(i)
        break
