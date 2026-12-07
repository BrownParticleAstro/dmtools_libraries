style examples (see style.py and GitHub issue #4)

trace_kwargs("red", "line")

-> {'kind': 'line', 'style': 'line',
    'plot': {'color': 'red', 'alpha': 1, 'linestyle': '-', 'linewidth': 1, 'marker': None, 'markersize': 0, 'zorder': 2},
    'fill': {'color': 'red', 'alpha': 1, 'zorder': 2}}

trace_kwargs("green", "fill-medium")

-> {'kind': 'fill', 'style': 'fill-medium',
    'plot': {'color': 'green', 'alpha': 0.35, 'linestyle': 'None', 'linewidth': 0, 'marker': None, 'markersize': 0, 'zorder': 0.65},
    'fill': {'color': 'green', 'alpha': 0.35, 'zorder': 0.65}}

Pass "plot" to ax.plot(**...) and "fill" to ax.fill / ax.fill_between(**...).
