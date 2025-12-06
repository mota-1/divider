from itertools import product
from collections import defaultdict
def calc():
    vals=[10,4,3,2]
    results=defaultdict(tuple)

    def ok(seq):
        # seq is tuple of length L
        if L == 1:
            return False
        for i,v in enumerate(seq, start=1):
            if i in (3,4) and v==10:
                return False
            if i==4 and v in (4,3):
                return False
        return True

    for L in range(1,5):
        for seq in product(vals, repeat=L):
            if ok(seq):
                # product
                p=1
                for v in seq:
                    p*=v
                if p not in results or len(seq) < len(results[p]):
                    results[p] = seq

    # print(results)
    return results

# {100: (10, 10), 40: (10, 4), 30: (10, 3), 20: (10, 2), 16: (4, 4), 12: (4, 3), 8: (4, 2), 9: (3, 3), 6: (3, 2), 4: (2, 2), 400: (10, 10, 4), 300: (10, 10, 3), 200: (10, 10, 2), 160: (10, 4, 4), 120: (10, 4, 3), 80: (10, 4, 2), 90: (10, 3, 3), 60: (10, 3, 2), 64: (4, 4, 4), 48: (4, 4, 3), 32: (4, 4, 2), 36: (4, 3, 3), 24: (4, 3, 2), 27: (3, 3, 3), 18: (3, 3, 2), 800: (10, 10, 4, 2), 600: (10, 10, 3, 2), 320: (10, 4, 4, 2), 240: (10, 4, 3, 2), 180: (10, 3, 3, 2), 128: (4, 4, 4, 2), 96: (4, 4, 3, 2), 72: (4, 3, 3, 2), 54: (3, 3, 3, 2)}
