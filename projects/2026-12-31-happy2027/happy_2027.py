import numpy as np
from fireworks import Stage, Shell

YEAR = 2027
MIDNIGHT = 2.5

stage = Stage(glow=True)


def celebrate(sky):
    colors = [
        [0.3, 0.6, 1.0],
        [1.0, 0.3, 0.8],
        [0.2, 1.0, 0.5],
        [1.0, 0.8, 0.2],
        [0.8, 0.2, 1.0],
    ]

    for i, c in enumerate(colors):
        x = 200 + i * 170
        shell = Shell(x, color=c)
        shell.launch(sky, fuse=1.5)
        sky.wait(0.4)

    sky.wait(2.0)

    for burst in range(3):
        for c in colors:
            x = np.random.uniform(150, 930)
            shell = Shell(x, color=c)
            shell.launch(sky, fuse=1.0)
        sky.wait(1.5)

    sky.finale(YEAR)
    sky.wait(3.0)


celebrate(stage)
stage.render()
