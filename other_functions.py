gubbycolour = 0xffa3f1
type_order = {'Basic':1, 'Dark':2, 'Warrior':3, 'Jelly':4, 'Nature':5, 'Fire':6}

# other functions
def is_int(input):
    try:
        int(input)
        return True
    except ValueError:
        return False

def clamp(n, min, max):
    if n > max:
        return max
    elif n < min:
        return min
    else:
        return n
