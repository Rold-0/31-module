import random

def generate_code(n=6):
    return ''.join(str(random.randint(0,9)) for _ in range(n))
