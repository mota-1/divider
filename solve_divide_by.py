from collections import defaultdict
from functools import lru_cache
import get_all_divide_chains
import localized_names



@lru_cache(maxsize=256)
def generate_url(TARGET, NAME):
    

    options = get_all_divide_chains.calc() # {100: (10, 10), 40: (10, 4), 30: (10, 3), 20: (10, 2), 16: (4, 4), 12: (4, 3), 8: (4, 2), 9: (3, 3), 6: (3, 2), 4: (2, 2), 400: (10, 10, 4), 300: (10, 10, 3), 200: (10, 10, 2), 160: (10, 4, 4), 120: (10, 4, 3), 80: (10, 4, 2), 90: (10, 3, 3), 60: (10, 3, 2), 64: (4, 4, 4), 48: (4, 4, 3), 32: (4, 4, 2), 36: (4, 3, 3), 24: (4, 3, 2), 27: (3, 3, 3), 18: (3, 3, 2), 800: (10, 10, 4, 2), 600: (10, 10, 3, 2), 320: (10, 4, 4, 2), 240: (10, 4, 3, 2), 180: (10, 3, 3, 2), 128: (4, 4, 4, 2), 96: (4, 4, 3, 2), 72: (4, 3, 3, 2), 54: (3, 3, 3, 2)}
    options[1] = tuple([1])
    options[2] = tuple([2])
    options[3] = tuple([3])
    options[4] = tuple([4])
    options[10] = tuple([10])
    value_and_length = [(k, len(options[k])) for k in options]



    scores = defaultdict(int)

    class BlockLengths:
        def __init__(self, tuples):
            self.tuples = tuples
            
        @lru_cache(maxsize=256)
        def block_length_for(self, x):
            """
            Returns (cost, ctx), where ctx is:
            - ("direct", v)
            or
            - ("multiple", v, m)
            Returns (0, None) if impossible.
            """
            # direct trivial cases
            if x in (1, 2, 3, 4):
                return x, ("direct", x)

            best_cost = float('inf')
            best_ctx = None

            for v, k in self.tuples:
                base = k + 2

                # Case 1: direct match
                if k != 1 and x == v:
                    cost = base
                    if cost < best_cost:
                        best_cost = cost
                        best_ctx = ("direct", v)

                # Case 2: multiples of (v+1)
                step = v + 1
                if x % step == 0:
                    m = x // step
                    if m >= 1:
                        cost = k + m + 2
                        if cost < best_cost:
                            best_cost = cost
                            best_ctx = ("multiple", v, m)

            if best_cost == float('inf'):
                return 0, None
            return best_cost, best_ctx
    b = BlockLengths(value_and_length)

    # now I gotta merge it with the dp logic

    def min_cost_sum_with_generator(block_gen, target):
        # dp[t] = (min_cost, last_key_used, ctx)
        dp = [(float('inf'), None, None) for _ in range(target + 1)]
        dp[0] = (0, None, None)

        keys_with_cost = []
        for x in range(1, target + 1):
            cost, ctx = block_gen.block_length_for(x)
            if cost > 0:
                keys_with_cost.append((x, cost, ctx))

        for t in range(1, target + 1):
            best_cost = float('inf')
            best_key = None
            best_ctx = None

            for k, cost, ctx in keys_with_cost:
                if t >= k:
                    prev_cost = dp[t - k][0]
                    new_cost = prev_cost + cost
                    if new_cost < best_cost:
                        best_cost = new_cost
                        best_key = k
                        best_ctx = ctx

            dp[t] = (best_cost, best_key, best_ctx)

        if dp[target][0] == float('inf'):
            raise Exception("not supposed to happen")

        # reconstruct
        t = target
        chosen = []
        contexts = []
        while t > 0:
            _, k, ctx = dp[t]
            chosen.append(k)
            contexts.append(ctx)
            t -= k

        return dp[target][0], chosen, contexts


    cost, keys, ctxs = min_cost_sum_with_generator(b, TARGET)
    print("Cost:", cost)
    print("Keys:", keys)
    print("Contexts:", ctxs)
    costs = []

    for block in range(len(ctxs)):
        if ctxs[block][0] == 'multiple':
            costs.append(len(options[ctxs[block][1]]) + ctxs[block][2] + 2)
        else:
            costs.append(ctxs[block][1] + 2)


    # generating the url for it

    base = 'https://noita-wand-simulator.salinecitrine.com/?actions_per_round=1&deck_capacity=26&reload_time=0&shuffle_deck_when_empty=false&cast_delay=0&mana_charge_speed=20000&mana_max=20000&spread=0&spells='

    draw = len(ctxs) + 1

    for k in keys:
        if k == 1:
            draw -= 1

    multicasts = []
    BURSTS = [8,4,3,2]

    for target in BURSTS:
        # Use as many as possible

        while draw > target:
            multicasts.append(f'BURST_{target}')
            draw -= target + 1

        # Exact match
        if draw == target:
            multicasts.append(f'BURST_{target}')
            draw = 0
            break


    base += ','.join(multicasts) + ','

    blocks = [[] for _ in range(len(ctxs))]

    for block in range(len(ctxs)):
        if ctxs[block][0] == 'direct':
            if ctxs[block][1] != 1:
                count = len(options[ctxs[block][1]])
                for k in range(count):
                    blocks[block].append(f'DIVIDE_{options[ctxs[block][1]][k]}')
                if count == 2:
                    blocks[block].append('DIVIDE_10')
                elif count == 3:
                    blocks[block].append('DIVIDE_3')
                elif count == 4:
                    blocks[block].append('DIVIDE_2')
                elif count == 1:
                    print('what the fuck??')
            blocks[block].append(NAME)
        else:
            if ctxs[block][1] != 1:
                count = len(options[ctxs[block][1]])
                for k in range(count):
                    blocks[block].append(f'DIVIDE_{options[ctxs[block][1]][k]}')

                blocks[block].append('ADD_TRIGGER')
                # ,BLOOD_MAGIC
                for k in range(ctxs[block][2]):
                    blocks[block].append(NAME)
                blocks[block].append('BLOOD_MAGIC')

            else:
                print('not meant to happen')
            

    for j in reversed(blocks):
        base += ','.join(j)
        base += ","
    base += 'LIGHT_BULLET'

    return base

    # https://noita-wand-simulator.salinecitrine.com/?actions_per_round=1&deck_capacity=26&reload_time=0&shuffle_deck_when_empty=false&cast_delay=0&mana_charge_speed=20000&mana_max=20000&spread=0&spells=

    # https://noita-wand-simulator.salinecitrine.com/?actions_per_round=1&deck_capacity=26&reload_time=0&shuffle_deck_when_empty=false&cast_delay=0&mana_charge_speed=20000&mana_max=20000&spread=0&spells=BURST_3,,,,DIVIDE_10,DIVIDE_3,DIVIDE_3,DIVIDE_3,LIFETIME,DIVIDE_10,DIVIDE_10,DIVIDE_3,DIVIDE_3,LIFETIME,LIFETIME,LIFETIME,,LIGHT_BULLET,SPITTER_TIER_2

TARGET = int(input("How many copies to be cast?\n"))
NAME = localized_names.fetch(input("What's the name of the spell?\n").capitalize())
print(generate_url(TARGET, NAME))
