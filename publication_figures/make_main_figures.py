import sys, time; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from pathlib import Path
import figstyle; figstyle.setup()
from figs2_5 import Data, figure2, figure3, figure4, figure5
from fig1 import figure1
root = Path(sys.argv[1]); out = Path(sys.argv[2]); which = sys.argv[3:] or ["1","2","3","4","5"]
d = Data(root)
fns = {"1": lambda: figure1(out/"Figure_1"), "2": lambda: figure2(d, out/"Figure_2"), "3": lambda: figure3(d, out/"Figure_3"),
       "4": lambda: figure4(d, out/"Figure_4"), "5": lambda: figure5(d, out/"Figure_5")}
for k in which:
    t=time.time(); fns[k](); print("Figure", k, f"{time.time()-t:.0f}s")
