import math


def circle_area(r):
    return math.pi * r * r


def main():
    nums = [1, 2, 3, 4]
    total = 0
    for n in nums:
        total += n
    print("total:", total)
    print("area:", circle_area(5))


main()
