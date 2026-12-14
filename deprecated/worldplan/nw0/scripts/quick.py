import sys; sys.path.insert(0, "/tmp/nw0")
import sys, time
import compose, render
t=time.time()
g, m = compose.compose(sys.argv[1])
print("gen", round(m["gen_s"],1), "s; land", int((g!="o").sum()), "roads", m["roads_ok"], "ford cuts", m["ford_cuts"])
render.flat(g, m, px=4).save(f"/tmp/nw0/q_{sys.argv[1]}.png")
