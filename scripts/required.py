"""Draw the required behavior from the reference contract, independent of the VCD."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt

title = 'Block acceptance and completion'
caption = 'The first result is due at 115 ns. The next block starts at 125 ns and finishes at 225 ns.'
span = 240
unit = 'Time (ns)'
signals = [('reset', 0, None), ('start', 1, None), ('busy', -1, 133), ('done', -1, 132)]
# Input transitions occur at falling edges. Registered outputs change at rising edges.
rows = [[int(x, 16) for x in line.split()] for line in
        Path('build/vectors.txt').read_text().splitlines()[:span//10]]
tracks = []
for name, column, bit in signals:
    if bit is None:
        points = [(10*i, r[column]) for i,r in enumerate(rows)]
    else:
        points = [(10*i+5, (r[column] >> bit) & 1) for i,r in enumerate(rows)]
    tracks.append((name, points))

fig = plt.figure(figsize=(12, 1.8 + .52*len(tracks)), facecolor='#0b1627')
ax = fig.add_axes([.18,.14,.78,.63], facecolor='#0b1627')
fig.text(.035, .90, title, fontsize=17, color='white', weight='bold')
fig.text(.035, .81, caption, fontsize=11, color='#b1c9df')
pal = ['#47ddcc','#8fc9ff','#eabb66']
for i,(name, points) in enumerate(tracks):
    offset = len(tracks) - i - 1
    color = pal[i%3]
    ax.text(-.03*span,offset+.35,name,ha='right',va='center',color='#e1edf5',fontsize=11)
    ax.step([x for x,y in points]+[span],
            [offset+.14+.48*y for x,y in points]+[offset+.14+.48*points[-1][1]],
            where='post',color=color,lw=2)
    ax.axhline(offset-.08,color='#293950',lw=.7)
ax.set(xlim=(0,span),ylim=(-.1,len(tracks)),yticks=[])
ax.tick_params(colors='#a8c3df',length=0,pad=8)
ax.set_xlabel(unit,color='#a8c3df')
ax.grid(axis='x',color='#233448',lw=.7)
for s in ax.spines.values():
    s.set_visible(False)
fig.savefig('build/required.png',dpi=140)
