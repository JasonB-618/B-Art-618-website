# People, eras and threads for stories/index.html (the lineage timeline).
# Edit here, then run: python3 src/lineage/gen.py
# threads: vortex, ratio, wave, form, heart, cycle
THREADS = [
    ("vortex", "Vortex & water", "#6fb7c4"),
    ("ratio", "Golden ratio", "#d9b45f"),
    ("wave", "Resonance & frequency", "#a796dc"),
    ("form", "Form & shape", "#d08a5a"),
    ("heart", "Heart & consciousness", "#e690a8"),
    ("cycle", "Cycles & time", "#9fc48a"),
]

ERAS = [
    ("roots", "Ancient roots", "c. 530 BC – AD 1",
     "Long before anyone spoke of energy, the first teachers found that the world is built from measure. A string divided in the right place sings; five solids build every shape; one ratio divides a line so that the small part is to the large as the large is to the whole."),
    ("measure", "The rebirth of measure", "1202 – 1619",
     "The old geometry returns to Europe. A merchant's son counts rabbits and finds the golden ratio hiding in growth; a friar and an artist call it divine; an astronomer hears the planets sing it."),
    ("forces", "The age of invisible forces", "1779 – 1926",
     "Scientists begin to sense something moving through all living things: a fluid, a force, a vortex in the ether. Sound draws pictures in sand, falling water makes sparks, and the first maps of a spiralling universe appear."),
    ("pioneers", "The vortex pioneers", "1920s – 1958",
     "Two men born before the turn of the century bring the forces down to earth. One wraps a copper ring around a dying plant; the other watches a trout hold still in a torrent. From here the lineage becomes practical: rings, vessels, pipes and ploughs."),
    ("second", "The second spiral", "1958 – 1985",
     "The pioneers die, and their work turns again, as a spiral does. Sons, students and strangers take it up: water researchers in the Black Forest, a Swiss doctor filming sand that dances, an Egyptian architect handed the instruments of two forgotten Frenchmen."),
    ("newcycle", "A new cycle opens", "1987 – 2009",
     "In 1987 a voice speaks on Ibiza, and the inner side of the story opens: the body as a living design, the heart as a measurable field, consciousness as the thing that compresses. Physicists meanwhile find coherence in water and fractals in space-time."),
    ("living", "Living science", "2009 – today",
     "The laboratory begins to see what the pioneers described. Water carries signals and charge, a quantum magnet resonates in the golden ratio, crystals hold fivefold symmetry, and the proton's size is read from the fabric of space."),
]

# Each entry: id, era, when (big label), name, life, threads, turn (bool), feature (bool), body (list of paragraphs, HTML allowed), echo (optional HTML), link (optional (href, text))
E = []
def add(**k):
    k.setdefault("turn", False); k.setdefault("feature", False); k.setdefault("echo", None); k.setdefault("link", None)
    E.append(k)

# ---------- ancient roots ----------
add(id="pythagoras", era="roots", when="c. 530 BC", name="Pythagoras", life="c. 570 – c. 495 BC · Samos and Croton",
    threads=["wave", "cycle", "ratio"], turn=True,
    body=["Pythagoras stretched one string over a sounding box and moved a bridge beneath it. Half the string sang the octave; two thirds sang the fifth. Number, he saw, is what makes a sound beautiful, and the same numbers turn the planets: the music of the spheres.",
          "His school taught that the whole cosmos is harmony, ratio made audible."],
    echo="Ibrahim Karim builds BioGeometry's physics of quality on the same monochord. Walter Schauberger named his school the Pythagoras Kepler School.")
add(id="plato", era="roots", when="c. 360 BC", name="Plato", life="c. 428 – 348 BC · Athens",
    threads=["form", "ratio"],
    body=["In the <em>Timaeus</em> Plato builds the world from five perfect solids: fire from the tetrahedron, earth from the cube, air from the octahedron, water from the icosahedron. The fifth, the dodecahedron, the god used for the whole.",
          "Two of those solids, the dodecahedron and icosahedron, are made of the golden ratio through and through."],
    echo="Dan Winter's nested icosahedron and dodecahedron are Plato's solids, set inside each other in golden ratio.")
add(id="euclid", era="roots", when="c. 300 BC", name="Euclid", life="fl. 300 BC · Alexandria",
    threads=["ratio"], turn=True,
    body=["Book VI of the <em>Elements</em> gives the first written definition of the golden ratio: cut a line so that the whole is to the larger part as the larger is to the smaller. Euclid called it division in <em>extreme and mean ratio</em>. Its number is 1.618…, the only ratio in which the parts and the whole repeat each other endlessly."],
    echo="This is the 618 in B-Art 618.")
add(id="vitruvius", era="roots", when="c. 15 BC", name="Vitruvius", life="c. 80 – c. 15 BC · Rome",
    threads=["form", "ratio"],
    body=["In <em>De architectura</em> the Roman architect wrote that a temple must be proportioned like a well-made body: a man with arms outstretched fits both a circle and a square. Fifteen centuries later Leonardo drew him, and the body became the measure of sacred building again."],
    echo="Karim draws on Le Corbusier's Modulor, a twentieth-century return to body proportion in golden ratio.")

# ---------- rebirth of measure ----------
add(id="fibonacci", era="measure", when="1202", name="Leonardo Fibonacci", life="c. 1170 – c. 1250 · Pisa",
    threads=["ratio", "cycle"],
    body=["In <em>Liber Abaci</em> Fibonacci posed a puzzle about breeding rabbits. The answer is a sequence in which each number is the sum of the two before: 1, 1, 2, 3, 5, 8, 13, 21… Divide any number by the one before it and the answer closes in on 1.618. Growth that remembers its past becomes golden."],
    echo="Sunflower heads, pine cones and the nautilus count in Fibonacci numbers.")
add(id="pacioli", era="measure", when="1509", name="Luca Pacioli and Leonardo da Vinci", life="Pacioli c. 1447 – 1517 · Leonardo 1452 – 1519",
    threads=["ratio", "form"],
    body=["The Franciscan friar Pacioli wrote <em>De Divina Proportione</em>, and his friend Leonardo drew its sixty solids in light and shadow. Pacioli called the golden ratio divine because, like God, it is one, three in one, and cannot be named by any whole number."])
add(id="kepler", era="measure", when="1596 · 1619", name="Johannes Kepler", life="1571 – 1630 · Graz, Prague and Linz",
    threads=["ratio", "wave", "cycle", "form"], turn=True,
    body=["Kepler nested Plato's solids between the orbits of the planets in <em>Mysterium Cosmographicum</em> (1596), then searched for twenty years for the music those orbits make. In <em>Harmonices Mundi</em> (1619) he found it, and with it his third law of planetary motion. He also noticed that Fibonacci's ratios approach the golden section.",
          "&ldquo;Geometry has two great treasures,&rdquo; he wrote: the theorem of Pythagoras, &ldquo;a measure of gold,&rdquo; and the division of a line in extreme and mean ratio, &ldquo;a precious jewel.&rdquo;"],
    echo="Kepler died in Linz, the city where Viktor Schauberger died in 1958.")

# ---------- age of invisible forces ----------
add(id="mesmer", era="forces", when="1779", name="Franz Anton Mesmer", life="1734 – 1815 · Vienna and Paris",
    threads=["heart", "wave"],
    body=["Mesmer proposed a subtle universal fluid flowing between the stars, the earth and every living body, and called its action in us <em>animal magnetism</em>. Health, he taught, is that fluid moving freely. For seventy years Europe argued about it; the idea of a field connecting all living things never went away."])
add(id="chladni", era="forces", when="1787", name="Ernst Chladni", life="1756 – 1827 · Wittenberg",
    threads=["wave", "form"], turn=True,
    body=["Chladni scattered sand on a thin metal plate and drew a violin bow along its edge. The sand leapt from the vibrating parts and gathered on the still lines between them, drawing stars, crosses and rosettes. Each note made its own figure. For the first time sound could be seen as shape."],
    echo="Two centuries later Hans Jenny filmed the same figures moving and named the study cymatics.")
add(id="goethe", era="forces", when="1790", name="Johann Wolfgang von Goethe", life="1749 – 1832 · Weimar",
    threads=["form"],
    body=["In <em>The Metamorphosis of Plants</em> the poet showed that seed leaf, stem leaf, sepal, petal and stamen are one form transforming as the plant climbs toward the light. He asked scientists to watch living form as a whole, in movement, rather than take it apart."],
    echo="Goethe's way of seeing runs through Steiner, Schwenk and the flowform makers.")
add(id="reichenbach", era="forces", when="1845", name="Carl von Reichenbach", life="1788 – 1869 · Stuttgart and Vienna",
    threads=["wave", "heart"],
    body=["The industrial chemist who discovered paraffin spent his last decades on a force he called the <em>Od</em>. His sensitive subjects, sitting in total darkness, saw a glow streaming from magnets, crystals, plants and fingertips, blue at one pole and red-yellow at the other."],
    echo="Reichenbach's sensitives stand at the head of the radiesthesia line that leads to Chaumery, Bélizal and Ibrahim Karim.")
add(id="helmholtz", era="forces", when="1858", name="Hermann von Helmholtz", life="1821 – 1894 · Berlin",
    threads=["vortex"],
    body=["Helmholtz proved that in a perfect fluid a vortex can be neither made nor destroyed. A smoke ring keeps its identity as it travels; it carries its own substance with it. The vortex became, mathematically, something like a living thing: self-contained and self-sustaining."])
add(id="kelvin", era="forces", when="1867", name="William Thomson, Lord Kelvin", life="1824 – 1907 · Glasgow",
    threads=["vortex"], turn=True,
    body=["Inspired by Helmholtz, Kelvin proposed that atoms are knotted vortex rings in the ether: hydrogen a simple ring, carbon a trefoil. For twenty years British physicists took it seriously.",
          "The same year he built his <em>thunderstorm</em>: two streams of falling water passing through copper rings build up charge until a spark leaps between the buckets. Falling water, untouched by any machine, makes electricity."],
    echo="In 1931 Viktor Schauberger rebuilt Kelvin's water dropper; in 1938 his son Walter drew up to 20,000 volts from it.")
add(id="tesla", era="forces", when="1899", name="Nikola Tesla", life="1856 – 1943 · Smiljan, New York and Colorado Springs",
    threads=["wave", "cycle"],
    body=["Tesla gave the world alternating current, then went to Colorado Springs to send energy through the earth itself. He listened to lightning storms echo around the planet and concluded that the earth rings like a bell at its own frequency."],
    echo="The earth's ring Tesla heard was described by Winfried Schumann in 1952: the Schumann resonance, which Dan Winter links to the bliss brainwave.")
add(id="steiner", era="forces", when="1924", name="Rudolf Steiner", life="1861 – 1925 · Dornach",
    threads=["cycle", "form", "vortex"],
    body=["In June 1924, at Koberwitz in Silesia, Steiner gave eight lectures to farmers worried about failing soil. They founded biodynamic farming: the farm as a living organism, sowing by the rhythms of moon and planets, preparations stirred in water for an hour, first one way into a deep vortex, then the other."],
    echo="Steiner's students Theodor Schwenk and John Wilkes made water's movement their life's work.")
add(id="russell", era="forces", when="1926", name="Walter Russell", life="1871 – 1963 · New York and Swannanoa, Virginia",
    threads=["vortex", "cycle", "wave"],
    body=["A painter and sculptor who left school at nine, Russell wrote <em>The Universal One</em> (1926) and <em>The Secret of Light</em> (1947) after what he described as an illumination. He drew the universe as a rhythmic exchange between two spirals: one winding inward, compressing and generating; one unwinding outward, radiating and dying. Every form is a balance of the two."],
    echo="Russell's inward spiral is Schauberger's implosion and Dan Winter's compression.")

# ---------- vortex pioneers ----------
add(id="lakhovsky", era="pioneers", when="1869 – 1942", name="Georges Lakhovsky", life="Russian-born engineer · Paris, then New York",
    threads=["wave", "form"], turn=True, feature=True,
    body=["Lakhovsky was an engineer, and he looked at a living cell the way an engineer looks at a radio. In the nucleus he saw tiny twisted filaments, conductors wrapped in insulating membrane: coils and capacitors. Every cell, he concluded, is a microscopic oscillating circuit, and every cell sings at its own frequency, fed by the radiation that pours in from space. Life is that song held true. Illness is the cell knocked out of tune.",
          "In Paris in the mid-1920s he put the idea to a test with geraniums inoculated with a plant tumour. Around one of them he set a single ring of heavy copper wire, about thirty centimetres across, left open by a small gap and held off the ground. He did nothing to the others. Weeks later, as he told it, the unringed plants had withered, and the one inside the copper ring grew strong and tall. The open ring, he said, was a tuned circuit: it gathered the cosmic waves and gave the plant back its own vibration.",
          "He wrote <em>L'Origine de la vie</em> (1925) and <em>The Secret of Life</em>, and built the Multiple Wave Oscillator: concentric open copper rings, each gap facing the opposite way, fed by a Tesla coil, designed to bathe a body in a whole spectrum of frequencies at once so that each cell could find its own note. In 1939 he published <em>La civilisation et la folie raciste</em> against the racism engulfing Europe. In 1940 he fled to New York, where he died two years later."],
    echo="Lakhovsky's open copper ring is the first antenna in the lineage. His tuned circuit returns in Dan Winter's work on the cell as a resonant cavity and in BioGeometry's tuned shapes.")
add(id="schauberger", era="pioneers", when="1885 – 1958", name="Viktor Schauberger", life="Austrian forester and naturalist · Steyrling, Vienna and Linz",
    threads=["vortex", "form", "cycle"], turn=True, feature=True,
    body=["Schauberger came from a family of foresters, and his teacher was the forest. As a young warden he watched a trout stand perfectly still in a mountain torrent, then flick upstream against water falling faster than it could swim. On a cold moonlit night he watched egg-shaped stones lift and dance on the bed of a pool. Water, he saw, is alive. It cools, spirals and gathers itself; it carries more and moves more freely when it is allowed to turn.",
          "From 1922 he built log flumes that followed the curves and cooling of a natural stream, carrying timber the experts said could not float, at a tenth of the cost. He gave the principle a name: <em>implosion</em>, the inward, cooling, ordering spiral that builds life, against <em>explosion</em>, the outward, heating force that drives all our engines and wears life down. His only book, <em>Our Senseless Toil</em> (1933), called modern technology the wrong way round.",
          "He built suction turbines shaped like the trout, egg-shaped vessels that keep water living, copper ploughs that leave the soil cool and fertile, and the Repulsine, a vortex machine that drew air inward. In 1934 he met Hitler and refused to work for the Reich. In 1958 an American consortium took him to Texas, and he had to sign away all his future implosion research before he could go home, leaving his papers and models behind. He died in Linz on 25 September 1958, five days after he returned."],
    echo="Comprehend and copy nature. Everything in the lineage after him that spirals inward descends from this forester.",
    link=("https://pks.or.at/", "The Schauberger family archive (PKS)"))
add(id="chaumery", era="pioneers", when="1930s", name="Léon de Chaumery and Antoine de Bélizal", life="French radiesthesists · Paris",
    threads=["form", "wave"],
    body=["Working in Paris, the two pioneers studied the waves that shapes give off. Placing a sphere on a north–south line and moving around it with a pendulum, they found a band of colour qualities, and among them a penetrating carrier wave they named <em>negative green</em>. Chaumery died in one of his own experiments; their method faded. Their books and instruments waited in a Paris cellar."],
    echo="In 1973 those instruments were handed to Ibrahim Karim.")
add(id="reich", era="pioneers", when="1939", name="Wilhelm Reich", life="1897 – 1957 · Vienna, Oslo and Maine",
    threads=["heart", "wave"],
    body=["A student of Freud, Reich came to believe that feeling is a real energy pulsing through the body. In Oslo in the late 1930s he named it <em>orgone</em>, from organism and orgasm, and saw it in the blue of the sky and the northern lights. In 1940 he began building orgone accumulators, layered boxes of organic and metal walls designed to gather it. His books were burned in the United States in 1956, and he died in prison the next year."])
add(id="priore", era="pioneers", when="1950", name="Antoine Prioré", life="1912 – 1983 · Trieste and Bordeaux",
    threads=["wave"],
    body=["A former Italian Navy radar technician, Prioré worked in Bordeaux for twenty-five years on machines that combined a strong magnetic field with glowing, modulated plasma tubes. French scientists including the immunologist Raymond Pautrizel studied his results, and the French government funded his last and largest device."],
    echo="Dan Winter's TheraPhi plasma instrument descends from Prioré's tubes.")

# ---------- second spiral ----------
add(id="walter", era="second", when="1958", name="Walter Schauberger", life="1914 – 1994 · engineer · Bad Ischl",
    threads=["vortex", "wave", "cycle"],
    body=["Viktor's son trained in mechanical and electrical engineering, lost a leg in the war, and worked beside his father for decades. After the war he gave the work a mathematics: the hyperbolic cone, in which the overtone series of a string becomes a spiral in space. He called it the Pythagoras Kepler System, and the family association still carries that name: the PKS. He founded the Grüne Front, Austria's first environmental organisation, and worked with Richard St. Barbe Baker of the Men of the Trees."])
add(id="schwenk", era="second", when="1962", name="Theodor Schwenk", life="1910 – 1986 · Herrischried, Black Forest",
    threads=["vortex", "form"], turn=True,
    body=["Schwenk, an engineer and student of Steiner, spent his life photographing moving water. In <em>Sensitive Chaos</em> (1962) he showed that the spirals of a stream, the ripples behind a stick, the folds of a lung, the whorls of a bone and the curve of an ear are all drawn by the same movement. His title comes from the poet Novalis, who called water a sensitive chaos: the element that takes on every form."],
    echo="His Institute for Flow Sciences tested water by the patterns it draws, not only by its chemistry.")
add(id="jenny", era="second", when="1967", name="Hans Jenny", life="1904 – 1972 · Dornach",
    threads=["wave", "form"],
    body=["A Swiss doctor, Jenny drove plates of sand, paste and liquid with pure tones and filmed what happened. Low tones drew simple figures; higher tones, intricate mandalas that turned and divided like living cells. He named the study <em>cymatics</em>, from the Greek for wave, and published it in 1967. Vibration, his films said, does not only shake matter. It organises it."])
add(id="karim", era="second", when="1961 · 1968 · 1973", name="Dr. Ibrahim Karim", life="architect and scientist · Cairo · founder of BioGeometry",
    threads=["form", "wave", "heart"], turn=True, feature=True,
    body=["In his first year of architecture at ETH Zurich in 1961, Karim's professor asked the class to turn a piece of Bach into colour. He discovered that sound, colour and shape are one language. From 1968 he set out to learn it.",
          "In 1973, on a mission to Paris for Egypt's Ministry of Health, he found his way to the old Maison de la Radiesthésie. Its owner, Madame Lambert, then over eighty, had known Chaumery and Bélizal. She led the young Egyptian down to the cellar and gave him all their old books and instruments. Their science had drawn on ancient Egypt; now it went back there.",
          "Karim turned it into a science of the quality of energy. Every shape gives off a quality. The one that heals is a harmonic of gold, ultraviolet and horizontal negative green together, which he calls BG3: the quality found in sacred places. He designed simple angles and proportions that bring it into a room, a farm, a body. In 2003 he was called to the Swiss village of Hemberg, where people living near a mobile-phone antenna in the church had become ill. He balanced the antenna and the church's cables with BioGeometry shapes and treated nearby homes. Residents reported they felt well again, and that the birds and bats came back."],
    echo="BioGeometry is the form thread of the lineage made into a practice.",
    link=("https://www.biogeometry.ca/", "BioGeometry Canada"))
add(id="wilkes", era="second", when="1970", name="John Wilkes", life="sculptor · Emerson College, Sussex",
    threads=["vortex", "form"],
    body=["Working with Schwenk's ideas at Emerson College in Sussex, the sculptor John Wilkes discovered in 1970 how to make water pulse. His <em>flowforms</em> are bowls whose shape sends water swinging from side to side in a figure of eight, the lemniscate, as it falls from one to the next. Water that runs through them is rhythmic, the way water is in a living stream."])
add(id="popp", era="second", when="1975", name="Fritz-Albert Popp", life="1938 – 2018 · Marburg, Kaiserslautern and Neuss",
    threads=["wave", "heart"],
    body=["Popp, a physicist, measured the faint light that living cells give off: a few photons a second, far too dim for the eye. He called them <em>biophotons</em> and found the light was coherent, like a laser's, and seemed to come from DNA. He proposed that cells talk to each other in light, and founded the International Institute of Biophysics in Neuss in 1996."],
    echo="Dan Winter's DNA as a light-braiding antenna speaks the same language.")
add(id="callahan", era="second", when="1975", name="Philip Callahan", life="1923 – 2017 · Florida",
    threads=["form", "wave"],
    body=["An entomologist for the US Department of Agriculture, Callahan found that an insect's antenna is a tuned receiver: its tiny spines are shaped like radio antennas, sized to catch the infrared glow of plants and mates. Later, in Ireland, he proposed that the ancient round towers are giant antennas too, built of stone that collects the earth's magnetism and helps fields grow."])
add(id="sheldrake", era="second", when="1981", name="Rupert Sheldrake", life="born 1942 · Cambridge and London",
    threads=["form", "heart", "cycle"],
    body=["The biologist Sheldrake asked how a growing embryo knows its shape. In <em>A New Science of Life</em> (1981) he proposed <em>morphic fields</em>: invisible patterns that shape living things and are strengthened each time a form repeats. Nature, in his view, has habits, and memory is built into the world itself."])
add(id="shechtman", era="second", when="1982", name="Dan Shechtman", life="born 1941 · Technion, Haifa",
    threads=["ratio", "form"], turn=True,
    body=["In April 1982 the materials scientist Shechtman looked at an alloy of aluminium and manganese and saw a pattern with fivefold symmetry, which textbooks said no crystal could have. Colleagues mocked him; one told him to read the textbook. He had found the <em>quasicrystal</em>, atoms ordered in golden-ratio proportions that never exactly repeat. In 2011 it won him the Nobel Prize in Chemistry."],
    echo="The golden ratio, proven built into solid matter.")

# ---------- new cycle ----------
add(id="ra", era="newcycle", when="1987", name="Ra Uru Hu", life="1948 – 2011 · born Alan Robert Krakower in Montreal",
    threads=["cycle", "heart"], turn=True, feature=True,
    body=["In January 1987, on the island of Ibiza, a man from Montreal met what he called the Voice. For eight days and nights it gave him the mechanics of a new science of differentiation: Human Design.",
          "Human Design weaves the I Ching's sixty-four hexagrams, the Kabbalah's Tree of Life, the chakras, astrology and the physics of the neutrino into one body graph. Each of us is a unique design, imprinted twice: at birth, and eighty-eight degrees of the sun before it. The way to live it is simple and radical: follow your Strategy and Authority, and the mind stops running your life.",
          "Ra also gave the Global Cycles. Since 1615 humanity has lived under the Cross of Planning, the age of tribe, community and contract. In February 2027 it gives way to the Cross of the Sleeping Phoenix, and the solar plexus begins its mutation into a new awareness: the spirit of the individual."],
    echo="Human Design is the inner map of the same story: the design inside every vortex.",
    link=("https://www.jovianarchive.com/", "Jovian Archive"))
add(id="delgiudice", era="newcycle", when="1988", name="Emilio Del Giudice and Giuliano Preparata", life="1940 – 2014 and 1938 – 2000 · Milan",
    threads=["vortex", "wave"],
    body=["Two theoretical physicists schooled in quantum field theory applied it to the most ordinary substance on earth. In 1988 they proposed that in liquid water, molecules gather into <em>coherent domains</em>: regions about a tenth of a micron wide in which millions of molecules oscillate together in step with a trapped electromagnetic field. Water, in their physics, is not random. It is an orchestra."],
    echo="Del Giudice later worked with Luc Montagnier on water and life.")
add(id="meyl", era="newcycle", when="1990", name="Konstantin Meyl", life="electrical engineer · Furtwangen University",
    threads=["vortex", "wave"],
    body=["The electrical engineer Meyl proposed the <em>potential vortex</em>: a vortex of the electric field that rolls up and contracts inward. Waves made of such vortices, he argued, travel lengthwise like sound rather than sideways like light. These are the scalar waves Tesla is said to have used, and Meyl has built transmitters to demonstrate them."])
add(id="winter", era="newcycle", when="1980s – today", name="Dan Winter", life="engineer and teacher · Detroit, Eden NY and Europe",
    threads=["ratio", "heart", "vortex", "wave"], turn=True, feature=True,
    body=["Dan Winter started as an electrical engineering student in Detroit, wiring biofeedback machines to people to find the physics of feeling. He found it in the heart. When someone feels real compassion, the harmonics of their heartbeat line up in golden-ratio steps. He says he taught the HeartMath Institute how to read it, and he is credited with the term <em>heart coherence</em>.",
          "From there his question grew: what makes something alive? His answer is <em>implosion</em>. Waves nested in the golden ratio can add and multiply without ever cancelling, so charge can fall inward forever. That perfect compression is gravity, is bliss, is the twist of DNA, is the shape of a sacred place. Schauberger called it implosion in water; Dan calls it the physics of life, and writes an equation linking the golden ratio to Planck's length that he says predicts the hydrogen atom, the Schumann resonance and the rhythm of the heart.",
          "His books include <em>Alphabet of the Heart</em>, <em>Implosion: Secret Science of Ecstasy &amp; Immortality</em> and <em>Fractal SpaceTime</em>. His website holds forty years of raw research. We have retold it as nine stories."],
    echo="Dan Winter ties the lineage together: Schauberger's vortex, Kepler's ratio, Lakhovsky's resonance, the heart.",
    link=("dan-winter/", "Read Dan Winter's nine stories"))
add(id="mccraty", era="newcycle", when="1991", name="Rollin McCraty and the HeartMath Institute", life="Boulder Creek, California",
    threads=["heart", "wave"],
    body=["Founded in 1991, the HeartMath Institute set out to measure the heart's intelligence. Its research director, the psychophysiologist Rollin McCraty, measured the heart's magnetic field with SQUID magnetometers several feet from the body and report it to be about five thousand times stronger than the brain's. His group described a state they called <em>physiological coherence</em>, a smooth, sine-like heart rhythm that appears with appreciation and care. Their Global Coherence Initiative, launched in 2008, links human hearts to the earth's own magnetic field."])
add(id="nottale", era="newcycle", when="1993", name="Laurent Nottale", life="astrophysicist · Paris Observatory",
    threads=["ratio", "cycle"],
    body=["The astrophysicist Nottale extended Einstein's relativity from motion to scale. In <em>Fractal Space-Time and Microphysics</em> (1993) he proposed that space-time itself is fractal: crumpled at every level of magnification, so that the same laws repeat from the atom to the galaxy. His <em>scale relativity</em> predicted the spacing of planets in other solar systems."],
    echo="Dan Winter's <em>Fractal SpaceTime</em> takes the same view: one recursive pattern at every scale.")
add(id="ho", era="newcycle", when="1993", name="Mae-Wan Ho", life="1941 – 2016 · Open University and London",
    threads=["vortex", "heart", "wave"],
    body=["The geneticist Mae-Wan Ho put living fruit-fly larvae under a polarising microscope and saw them shine in rainbow colours. Their bodies were liquid crystal: molecules aligned and moving together. In <em>The Rainbow and the Worm</em> (1993) she argued that an organism is a coherent whole, every part in touch with every other, held together by organised water. Her <em>Living Rainbow H2O</em> (2012) followed."])
add(id="coats", era="newcycle", when="1996", name="Callum Coats", life="architect and translator · Australia and Europe",
    threads=["vortex", "form"],
    body=["Coats spent years with Walter Schauberger's archive and brought Viktor to the English-speaking world: <em>Living Energies</em> (1996) and the four volumes of the Eco-Technology series, translating his writings. Without him most of us would never have read Schauberger at all."])
add(id="tiller", era="newcycle", when="1997", name="William A. Tiller", life="1929 – 2022 · Stanford University",
    threads=["heart", "wave"],
    body=["For thirty years Tiller was a professor of materials science at Stanford, an authority on crystal growth. Then he turned to the energy of thought. In <em>Science and Human Transformation</em> (1997) and the experiments that followed, meditators held an intention over a simple electronic device; placed beside water, the device shifted its pH. Space itself, he concluded, can be conditioned by consciousness."])
add(id="rudd", era="newcycle", when="2009", name="Richard Rudd", life="British teacher, poet and mystic",
    threads=["heart", "cycle"], turn=True, feature=True,
    body=["Richard Rudd studied Human Design, and from it a new teaching unfolded: the Gene Keys, published in 2009. Its sixty-four keys follow the same sixty-four codons of DNA and the hexagrams of the I Ching. Each key is a spectrum of consciousness: a Shadow, the pattern of fear we live in; a Gift, the genius released when we look at the Shadow with love; and a Siddhi, the full flowering of the divine in a human being.",
          "The method is contemplation, not effort. Hold a key gently and it does its own work, like water finding its way down a mountain. The Golden Path leads from purpose through relationship to prosperity.",
          "Rudd speaks of the Future Human and of the years around 2027 as a threshold. In Gene Key 55 the Shadow of Victimisation becomes the Gift of Freedom and then the Siddhi of Freedom itself. In Gene Key 47 Oppression becomes Transmutation, then Transfiguration."],
    echo="The Gene Keys are the lineage's last turn: the vortex inward becomes the journey inward.",
    link=("https://genekeys.com/", "Gene Keys"))

# ---------- living science ----------
add(id="montagnier", era="living", when="2009", name="Luc Montagnier", life="1932 – 2022 · Pasteur Institute, Paris",
    threads=["vortex", "wave"],
    body=["The virologist who shared the 2008 Nobel Prize for discovering HIV spent his last years on water. In 2009 he and his colleagues reported that DNA sequences diluted in water give off faint low-frequency electromagnetic signals, and that the water seems to keep the information after the DNA is gone. He worked on it with Emilio Del Giudice."])
add(id="coldea", era="living", when="2010", name="Radu Coldea and colleagues", life="Oxford, Bristol, ISIS and Helmholtz-Zentrum Berlin",
    threads=["ratio", "wave"], turn=True,
    body=["Physicists cooled a crystal of cobalt niobate close to absolute zero and turned its atomic magnets into a single chain balanced at a quantum tipping point. When they listened to it with neutrons, the chain resonated like a guitar string. The first two notes stood in a ratio of 1.618. The golden ratio, they wrote in <em>Science</em>, is a sign of a hidden symmetry called E8."],
    echo="The ratio Pythagoras heard in a string, heard again in the quantum world.")
add(id="pollack", era="living", when="2013", name="Gerald Pollack", life="professor of bioengineering · University of Washington",
    threads=["vortex"], turn=True,
    body=["Pollack's laboratory found that beside water-loving surfaces, water forms a broad ordered layer that pushes out particles and dyes. He calls it the <em>exclusion zone</em>, and in <em>The Fourth Phase of Water</em> (2013) describes it as a phase of its own: more viscous and ordered, negatively charged, and growing when infrared light falls on it. Light charges water like a battery, and the separated charge can do work."],
    echo="Schauberger's living water, measured: water that orders itself and carries energy.")
add(id="haramein", era="living", when="2013", name="Nassim Haramein", life="director of research, Resonance Science Foundation",
    threads=["vortex", "ratio", "cycle"],
    body=["Haramein models the universe as nested spinning tori, each a vortex feeding back into itself. In his 2013 paper <em>Quantum Gravity and the Holographic Mass</em> he calculated the proton's mass and radius from the number of Planck-scale units on its surface and within its volume, and arrived at a radius close to the smaller value found by the Paul Scherrer Institute's muonic-hydrogen experiments."],
    echo="Dan Winter also builds from the Planck length upward; both treat gravity as the inward flow of a vortex.")

PHOENIX = {
    "title": "2027: the Sleeping Phoenix",
    "body": [
        "Every name on this page found the same thing from a different side. Life moves inward, in spirals. It measures itself in one ratio. It sings, and the song gives it form. And the heart is where it becomes conscious of itself.",
        "In February 2027 the Cross of Planning, which has shaped humanity since 1615, gives way to the Cross of the Sleeping Phoenix. Ra Uru Hu taught that the solar plexus begins to mutate into a new awareness, and Richard Rudd that Victimisation turns to Freedom. What the lineage learned in water, sand, copper and stone becomes something we live from the inside: each of us a vortex that holds its own centre.",
        "The phoenix does not wait to be rescued. It gathers itself inward, implodes, and rises.",
    ],
}
