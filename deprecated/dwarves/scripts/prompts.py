G = '/tmp/ar-n/guides/'
P = {
 # Lufenia: techno-futuristic Roman town
 'luf_citizen_m': dict(guide=G+'old_man.png', strength=0.45, obj=(
   "a citizen of a futuristic sky-Roman city: a young man with short dark curly hair and a thin golden laurel "
   "circlet, a white knee-length toga with a sky-blue sash over one shoulder fastened by a round glowing cyan brass "
   "brooch, a slim brass bracer with small glowing blue lines on one forearm, brown leather sandals")),
 'luf_citizen_f': dict(guide=G+'villager_f.png', strength=0.55, obj=(
   "a citizen of a futuristic sky-Roman city: a young woman with long auburn hair in a high bun held by a glowing "
   "cyan brass hairpin and a small gold laurel, a long flowing pale lilac stola dress with a white palla shawl, a "
   "brass belt with small glowing cyan studs, golden sandals")),
 'luf_senator': dict(guide=G+'old_man.png', strength=0.5, obj=(
   "an elder senator and engineer of a futuristic sky-Roman city: a bald old man with a short trimmed white beard "
   "and a gold laurel wreath, round brass goggles pushed up on his forehead, a long white toga with a broad purple "
   "border stripe, a brass shoulder plate with glowing cyan circuit lines, holding a short brass rod with a glowing "
   "blue crystal tip")),
 # dragon people
 'dragon_guard': dict(guide=G+'dragon_guard.png', strength=0.5, obj=(
   "an original dragon-kin warrior guard, a lizardfolk dragon man, not human: a crimson-red scaled reptile head "
   "with a long dragon snout and jaw instead of a human face, two swept-back ivory horns, golden slit eyes, a crimson scaled tail reaching the ground behind him, "
   "bronze scale armour over the chest, a dark teal tabard, holding a tall bronze spear upright")),
 'dragon_elder': dict(guide=G+'dragon_elder.png', strength=0.5, obj=(
   "an original dragon-kin elder, a lizardfolk dragon, not human: a pale jade-green scaled reptile head with a long "
   "dragon snout instead of a human face, long curled ivory horns, long white whisker barbels like a beard, a jade tail reaching the ground, a long deep "
   "violet robe with gold trim, leaning on a gnarled staff topped with a pearl")),
 'dragon_youth': dict(guide=G+'dragon_youth.png', strength=0.5, obj=(
   "an original young dragon-kin attendant, a small lizardfolk dragon child, not human: a sky-blue scaled reptile "
   "head with a short rounded dragon snout instead of a human face, big round amber eyes, two small stubby horns, a cream belly, a short blue tail, a simple sleeveless orange "
   "tunic with a rope belt, bare clawed feet")),
 # robots of the flying fortress
 'robot_sentry': dict(guide=G+'robot_knight.png', strength=0.5, obj=(
   "an original sentry robot of an ancient flying sky fortress: a humanoid clockwork robot of pale steel-grey "
   "plates with a round dome head and a single glowing red visor slit, a small antenna with a red light, segmented "
   "steel arms and legs with dark joints, a teal-green glowing power core in the chest, riveted shoulder plates")),
 'robot_ancient': dict(guide=G+'master.png', strength=0.45, obj=(
   "an original ancient broken-down robot of a forgotten sky fortress: a squat heavy humanoid robot of rusted "
   "orange-brown and verdigris bronze plates, a boxy head with one cracked dim yellow eye and one dark empty "
   "socket, moss and vines growing on its shoulders, a dented chest plate, one arm hanging loose with exposed "
   "cables")),
 # Circle of Sages (Crescent Lake)
 'sage_star': dict(guide=G+'mage.png', strength=0.5, obj=(
   "an original star-gazing sage: a tall thin old man with a very long silver beard, a tall cone hat of deep "
   "midnight blue with small gold stars and a crescent moon, a long midnight blue robe with gold star embroidery, "
   "holding a slender staff topped by a small brass armillary sphere")),
 'sage_earth': dict(guide=G+'white_wizard.png', strength=0.5, obj=(
   "an original sage of the earth: an old woman with long grey braids, a deep moss-green hooded mantle over a "
   "brown robe, a necklace of large wooden beads and a small green crystal, leaf patterns on the hem, holding a "
   "short living branch staff with green leaves, bare feet")),
 'sage_flame': dict(guide=G+'old_man.png', strength=0.5, obj=(
   "an original sage of fire: a stout bald old man with a long forked white beard and bushy eyebrows, a saffron "
   "orange and crimson wrapped robe with a wide flaring stiff round collar, a broad black sash, gold bracelets, "
   "holding a small brass lantern with a flame")),
 # Dr. Unne
 'dr_unne': dict(guide=G+'burgher.png', strength=0.5, obj=(
   "an original old professor of languages: a thin elderly scholar with messy white hair and big bushy white "
   "sideburns, round wire spectacles, a dark brown academic cap with a tassel, a long white coat open over a "
   "brown waistcoat and green bow tie, holding a thick open book under one arm")),
}

P['luf_senator']['back_obj'] = ("an elder senator of a futuristic sky-Roman city seen from behind: the back of a bald head with a "
   "ring of white hair and the band of a gold laurel wreath, the back of a long pure white toga with a broad purple "
   "border along the hem, a brass shoulder plate with glowing cyan lines on one shoulder, brown sandals; white and "
   "purple clothes only, no green, no blue")
P['dr_unne']['back_obj'] = ("an old professor seen from behind: the back of a head of messy white hair, the back of a "
   "long white coat over dark green trousers, brown shoes, holding a book at his side; a white coat, no green coat")
P['dragon_guard']['back_obj'] = ("a dragon-kin warrior guard seen from behind: the back of a crimson-red scaled reptile head "
   "with two swept-back ivory horns and a ridge of spines down the neck, bronze scale armour on the back, a dark teal "
   "tabard, a thick crimson scaled tail hanging down to the ground, holding a tall bronze spear upright")
P['dragon_elder']['back_obj'] = ("an elder dragon-kin seen from behind: the back of a jade-green scaled reptile head with "
   "long curled ivory horns, the back of a long jade-green robe with a tan sash, a jade-green scaled tail hanging out "
   "under the robe to the ground, a gnarled wooden staff")
P['dragon_youth']['back_obj'] = ("a young dragon-kin child seen from behind: the back of a round sky-blue scaled reptile head "
   "with two small golden horns, the back of a sky-blue scaled body with orange shoulder pads and a brown belt, a "
   "short sky-blue tail, brown boots")
P['robot_ancient2'] = dict(guide=G+'knight.png', strength=0.5, obj=(
   "an original ancient broken-down robot of a forgotten sky fortress: a heavy humanoid robot of rusted bronze and "
   "verdigris green plates, a round head with one cracked dim yellow eye and one dark empty socket, small moss "
   "patches on its shoulders, a dented chest plate with a dim cracked amber core, thick legs, one arm hanging lower "
   "with loose cables, the same bronze and verdigris colours in every frame"))
P['robot_ancient2']['back_obj'] = ("an ancient broken robot seen from behind: the back of a round verdigris-green metal head with a "
   "bent brass antenna loop, a verdigris-green back plate with rusted bronze rivets and a round rusted exhaust vent, "
   "thick verdigris-green legs with bronze joints, a few loose cables; verdigris green and bronze only")
P['dragon_elder_robed'] = dict(guide=G+'dragon_elder.png', strength=0.45, obj=(
   "an original dragon-kin elder in side view: a jade-green scaled reptile head with a long dragon snout and long "
   "curled ivory horns, wearing a long loose jade-green robe that covers the whole body down to the feet with a tan "
   "front panel and a brown belt, a jade-green tail coming out from under the robe, leaning on a gnarled staff"))
