"""A simulated inspection task. Uses synthetic records and a fixed feature map."""
import random
from .core import fit_and_certify
from .contract import Contract
from .tree import PublicTree


def encode(x):
    """Frozen example. In production substitute the versioned local encoder."""
    signal, reference = x
    return (signal-reference, (signal+reference)/2, abs(signal-reference))


def generate(role, n, seed, mode):
    # A reproducible *simulated dataset*. No seeding of privacy mechanisms.
    rng = random.Random(seed)
    for i in range(n):
        x = rng.random(), rng.random()
        p = 0.93 if x[0] > x[1] else 0.07
        y = (p + 0.10*(rng.random()-0.5)) if mode == "regression" else int(rng.random() < p)
        yield f"{role}-{i}", x, y


def demo(mode="probability"):
    ref = list(generate("public", 600, 101, mode))
    tree = PublicTree.from_public([encode(x) for _,x,y in ref], depth=3,
                                  targets=[y for _,x,y in ref])
    task = {"probability":"Defect score", "classification":"Defect flag",
            "regression":"Normalized wear"}[mode]
    config = Contract(encoder_id="synthetic-difference-v1",task=task+" | Synthetic inspection",
                      mode=mode,train_epsilon=1,assessment_epsilon=1,input_epsilon="log(4)",
                      risk_limit={"classification":"0.3","probability":"0.23","regression":"0.2"}[mode],
                      confidence="0.95",grid=10,max_leaves=4,layout="leaves",gain="0.05")
    return fit_and_certify(encoder=encode,tree=tree,contract=config,
                           train=generate("train",24000,202,mode),
                           assessment=generate("assessment",30000,303,mode))
