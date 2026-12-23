"""The 27 conduits, put together from the proved pieces in chunks.py."""
from build import conduit, TOOLS_AT
from chunks import stage
FO = {1: 'tzsu', 2: 'lNPz', 3: 'exsP', 4: 'gnPz', 5: 'cNFz', 6: 'yFNu', 7: 'qNxs', 8: 'GPau', 9: 'aEqG'}      # who stands at 1 2 3
LQ = {1: '~', 2: '~', 3: '~', 4: '~', 5: '^', 6: '^', 7: '~', 8: '^', 9: '^'}
LV = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7, 9: 9}
def c(i, title, names, own=0, prize=None, dk=0, foes=None):
    """own: may also need the tool found in this region"""
    n = (i-1)//3+1; ns = names.split(); rows = stage(ns, LQ[n], foes or FO[n], 3, prize)
    conduit(i, n, rows, dk=dk, lvl=LV[n], tools=TOOLS_AT[n] | (1 << (n-1) if own else 0), title=title, chest=prize)
c(1, 'The Overflow', 'a_bricks a_gap a_steps a_islands a_hop a_shelves a_low a_spring')
c(2, 'Root Cellar', 'a_gap~ a_nest a_lift a_twin a_tower a_moat a_bricks~ a_steppings a_down')
c(3, 'The Sour Pipe', 'a_steps~ q_wide a_tunnel q_up a_spikes q_two a_ladders q_chasm a_hop~', own=1, prize='CELL')
c(4, 'Bedsprings', 'a_spring~ q_wide~ a_hop a_shelves~ a_fallers q_two~ a_attic a_roofs a_nest~', prize='BOLTS 25')
c(5, 'The Long Nap', 'a_low a_zig q_up~ a_updown a_hatch a_bridge q_ravine a_saw a_jets', prize='CHIP FEAST', dk=1)
c(6, 'Under Nod', 'w_door a_tower~ w_nest q_chasm~ a_islands~ w_floor a_down~ a_blades w_nest~ a_leap', own=1, prize='CELL', dk=1)
c(7, 'Shift Change', 'a_belts a_piston a_beltgap a_cannons q_wallhop w_nest a_crusher a_bricks a_zig a_belts~', prize='BOLTS 40')
c(8, 'Slag Alley', 'a_rollrun a_beltgap~ a_stack q_shaft w_door~ a_piston~ a_prick a_fallers~ q_ravine~ a_ladders~', prize='CORE')
c(9, 'The Night Shift', 'x_door a_crusher~ x_cellar a_belts w_floor~ a_saw~ x_floor a_beltgap a_gauntlet x_cellar~', own=1, prize='CELL', dk=1)
c(10, 'Visiting Hours', 'a_ice a_shelves q_two x_door~ a_hatch~ a_jets~ w_nest a_updown~ a_attic~', prize='BOLTS 60')
c(11, 'Cold Storage', 'a_ice~ a_spiketop x_cellar a_zig~ q_chasm a_wall w_door a_steps a_lift~ a_shoot', prize='CORE')
c(12, 'Quarantine', 'c_pond a_nest c_pool x_floor~ c_isle a_ice c_river q_shaft~ c_pool~', own=1, prize='CELL')
c(13, 'Updraft', 'a_high a_highroad c_isle~ q_ravine a_spring a_cannons~ x_cellar~ a_steppings~ a_tower', prize='BOLTS 80')
c(14, 'Weathervane', 'a_fallers a_ladders c_pond~ a_twin~ q_up a_zig a_leap~ q_wallhop~ a_gauntlet~ a_prick~', prize='CHIP STRIDE', dk=2)
c(15, 'The Eye', 'g_far a_blades~ g_drop g_wide a_shoot~ g_tower g_spikes a_jets g_far~ g_drop~', own=1, prize='CELL')
c(16, 'Backstage', 'a_roofs~ a_bricks g_drop a_piston q_two c_pool a_spring~ a_highroad~ g_wide~ a_nest', prize='BOLTS 100')
c(17, 'House of Cards', 'a_stack~ a_tower~ g_tower~ a_bridge~ a_attic x_cellar a_fallers q_shaft a_saw g_far', prize='CORE')
c(18, 'The Big Drop', 'g_spikes~ a_crusher a_hatch g_wide q_ravine~ g_drop a_updown w_nest~ g_tower a_spiketop~', own=1, prize='CELL')
c(19, 'Returns', 'a_tunnel~ a_steps~ g_far~ x_door q_chasm~ a_shelves c_river~ a_rollrun~ a_ladders a_moat~', prize='BOLTS 120')
c(20, 'Overdue', 'w_door a_down c_isle g_wide~ a_cannons q_up~ a_wall~ a_hatch~ x_floor g_spikes a_saw~', prize='CORE', dk=1)
c(21, 'Fine Print', 'd_glass d_vault a_high~ d_gap g_tower d_two a_prick d_leap d_vault~ q_wallhop', own=1, prize='CELL')
c(22, 'Due Process', 'd_glass~ a_gauntlet g_drop~ d_gap~ a_zig a_piston~ c_pool~ d_two~ a_attic~ a_shoot', prize='BOLTS 160')
c(23, 'Red Tape', 'a_belts~ d_leap~ d_vault q_ravine a_beltgap~ g_spikes~ d_glass a_crusher~ x_cellar~ a_roofs a_twin', prize='CORE')
c(24, 'Loophole', 'a_low~ d_two g_tower~ a_leap d_vault~ a_spikes~ q_shaft d_gap c_isle~ g_far a_nest~', own=1, prize='CELL', dk=1)
c(25, 'Root Access', 'd_glass a_spiketop g_wide a_ladders~ d_leap x_floor~ a_jets~ q_chasm g_drop d_two a_hatch a_blades', prize='CORE')
c(26, 'Cold Start', 'c_river a_high c_pool d_gap a_stack g_spikes q_shaft~ a_lift d_vault a_ice~ c_pond', prize='CORE', dk=8)
c(27, 'Last Mile', 'a_piston g_far~ d_glass~ a_saw q_ravine~ w_floor d_leap~ a_tower g_tower a_cannons~ d_vault~ a_gauntlet', prize='CELL', dk=1)
# ---- what makes them fun: coins along the way that works, a bell at the end, the star, and the button in the places that have enough bricks
import coins
from build import CONDS, toys
JOY = (1, 7, 13, 17, 22, 27); 
def button(i):
    """a few steps before the bricks, where there is room to jump on it"""
    rows = CONDS[i][0]; b = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'B']
    if len(b) < 12: return None
    m = min(x for x, y in b if sum(abs(x-u) < 9 for u, v in b) > 9)
    for d in range(3, 12):
        for y in range(9, 4, -1):
            if rows[y+1][m-d] == '#' and all(rows[y-k][m-d+j] == '.' for k in range(4) for j in (-1, 0, 1)): return m-d, y
    raise SystemExit('c%d: no room for the button' % i)
coins.warm([(i, *CONDS[i], i in JOY, ()) for i in CONDS])
for i in CONDS: toys(i, i in JOY, [button(i)] if button(i) else [])
