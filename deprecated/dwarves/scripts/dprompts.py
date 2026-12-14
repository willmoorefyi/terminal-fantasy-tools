G = '/tmp/dw/guides/'
D = "a short stocky broad-shouldered dwarf, much shorter than a human, "
P = {
 'dw_miner': dict(guide=G+'dw_miner.png', strength=0.5, obj=(
   "an original dwarf miner: " + D + "a big bushy braided ginger-red beard tucked into his belt, a dented round "
   "bronze miner's helmet with a small brass lamp plate on the front, no flame, a rust-red wool tunic with rolled sleeves, a brown "
   "leather apron and thick belt, heavy brown boots, an iron pickaxe resting on his shoulder"),
   back_obj=("an original dwarf miner seen from behind: " + D + "the back of a round bronze mining helmet, ginger "
   "hair, a rust-red wool tunic, brown leather apron straps crossed on his back, a thick belt, heavy brown boots, an "
   "iron pickaxe over one shoulder")),
 'dw_smith': dict(guide=G+'dw_smith.png', strength=0.5, obj=(
   "an original dwarf blacksmith: " + D + "a bald head, a huge braided black beard with bronze beard rings, bare "
   "muscular arms, a thick scorched brown leather smith's apron over dark trousers, leather bracers, holding a heavy "
   "forge hammer"),
   back_obj=("an original dwarf blacksmith seen from behind: " + D + "the back of a bald head, bare muscular arms, a "
   "sleeveless dark green shirt with brown leather apron straps crossed on the back, dark green trousers, leather bracers, a heavy forge "
   "hammer in one hand")),
 'dw_elder': dict(guide=G+'dw_elder.png', strength=0.5, obj=(
   "an original dwarf elder chieftain: " + D + "old, a long white beard, bushy white eyebrows, white "
   "hair, a long royal blue robe with gold trim and a brown leather belt"),
   back_obj=("an original dwarf elder chieftain seen from behind: " + D + "old, a bare head with long white hair falling over "
   "the shoulders, no hood, a long "
   "royal blue robe with gold trim and a brown leather belt")),
 'dw_guard': dict(guide=G+'dw_guard.png', strength=0.5, obj=(
   "an original dwarf guard: " + D + "a thick braided red-brown beard, a round bronze helm with a nose guard and cheek "
   "plates, bronze scale armour over a dark blue tunic, a round bronze-rimmed shield, a short battle axe"),
   back_obj=("an original dwarf guard seen from behind: " + D + "the back of a round bronze helmet, no hood and no "
   "cloak, bronze scale armour, a dark blue tunic, a round bronze-rimmed shield slung on his back, a short battle axe")),
 'dw_woman': dict(guide=G+'dw_woman.png', strength=0.5, obj=(
   "an original dwarf woman cook: a short stocky sturdy dwarf woman, much shorter than a human, two thick braided "
   "copper-red braids, rosy round cheeks, no beard, a mustard-yellow wool dress with rolled sleeves, a brown leather "
   "apron, a wooden ladle in her hand, sturdy boots"),
   back_obj=("an original dwarf woman seen from behind: a short stocky sturdy dwarf woman, the back of her head with "
   "two thick braided copper-red braids hanging down her back, a mustard-yellow wool dress, the bow of a brown leather "
   "apron tied at her back, sturdy boots")),
 'dw_trader': dict(guide=G+'dw_trader.png', strength=0.5, obj=(
   "an original dwarf merchant peddler: " + D + "a bushy forked brown beard, a green felt cap with a feather, a "
   "moss-green travelling coat with brass buttons, a leather backpack with a coil of rope and a little lantern, a "
   "coin purse on his belt, brown boots"),
   back_obj=("an original dwarf merchant peddler seen from behind: " + D + "the back of a green felt cap with a "
   "feather, brown hair, a big leather backpack with a coil of rope and a little lantern over a moss-green "
   "travelling coat, brown boots")),
 'dw_foreman': dict(guide=G+'dw_foreman.png', strength=0.5, obj=(
   "an original dwarf canal foreman and engineer: " + D + "a grey-streaked braided brown beard, brass goggles pushed "
   "up on a brown leather cap, a brown leather work vest over an ochre shirt with rolled sleeves, a tool belt with "
   "a hammer and chisel, a rolled-up parchment plan under one arm"),
   back_obj=("an original dwarf canal foreman seen from behind: " + D + "the back of a wide-brimmed tan straw hat, no helmet, "
   "a brown leather work vest over a white shirt with rolled sleeves, dark blue trousers, a tool belt, a rolled parchment plan "
   "under one arm")),
}

P['dw_woman2'] = dict(P['dw_woman'], guide=G + 'dw_woman2.png', obj=(
   "an original dwarf woman cook: a short stocky sturdy dwarf woman, much shorter than a human, one head, her "
   "copper-red hair in two long thick plaits over her shoulders, rosy round cheeks, no beard, a mustard-yellow wool "
   "dress with rolled sleeves, a brown leather apron, sturdy boots"))
P['dw_woman2']['back_obj'] = (
   "an original dwarf woman seen from behind: a short stocky sturdy dwarf woman, the back of her head with her "
   "copper-red hair in a big round bun tied with a green ribbon and two long thick plaits hanging down her back, a "
   "green wool dress, the bow of a brown leather apron tied at her waist, sturdy brown boots")

P['dw_guard_k'] = dict(P['dw_guard'], guide=G + 'dw_guard_k.png', obj=(
   "an original dwarf guard: " + D + "a thick braided red-brown beard, a round bronze dome helmet with a nose guard "
   "and cheek plates, no plume, no cap, bronze scale armour over a dark blue tunic, a short battle axe at his belt"))
P['dw_guard_k']['back_obj'] = ("an original dwarf guard seen from behind: " + D + "the back of a round bronze dome "
   "helmet with a bronze neck guard, no plume, no hood, no cloak, bronze scale armour over a dark blue tunic, a "
   "short battle axe at his belt, brown boots")
P['dw_woman2']['obj'] = P['dw_woman2']['obj'].replace("a mustard-yellow wool dress", "a green wool dress")
