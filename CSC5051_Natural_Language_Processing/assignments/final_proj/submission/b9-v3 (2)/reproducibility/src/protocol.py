"""Pure-Python allocation and scoring rules; independent of CUDA packages."""
import math
import re

ATTENTION = ('q_proj', 'k_proj', 'v_proj', 'o_proj')
MLP = ('gate_proj', 'up_proj', 'down_proj')


def normalize_text(text):
    return ' '.join(text.lower().split())


def parse_label(text):
    match = re.fullmatch(r'(negative|positive)[.!]?', text.strip().lower())
    return None if match is None else int(match.group(1) == 'positive')


def spread(total, layers):
    """Evenly distribute integer remainders across depth, without tuning."""
    return [(i+1)*total//layers-i*total//layers for i in range(layers)]


def allocation(method, layers, attn_cost, mlp_cost, rank=8):
    """Cost is sum(d_in+d_out) within the corresponding group in ONE layer."""
    total = layers*rank
    a = m = spread(total, layers)
    g = math.gcd(attn_cost, mlp_cost)
    if method == 'L-A':
        k = 2
        a, m = spread(total+k*mlp_cost//g, layers), spread(total-k*attn_cost//g, layers)
    elif method == 'L-M':
        k = -1
        a, m = spread(total+k*mlp_cost//g, layers), spread(total-k*attn_cost//g, layers)
    elif method == 'L-L':
        late = math.ceil(layers/3)
        early = layers-late
        a = m = [rank//2]*early+spread(total-early*(rank//2), late)
    elif method not in ('L-U', 'Q-U'):
        raise ValueError(method)
    if min(a+m) < 1:
        raise ValueError('Allocation is infeasible at this model size/budget')
    assert sum(a)*attn_cost+sum(m)*mlp_cost == total*(attn_cost+mlp_cost)
    return a, m
