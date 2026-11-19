"""Content of the video: Chapter 1 Reaction Kinetics, subtopics 1.1 - 1.4.

Every definition, equation, example and practice question follows the
Chemistry 2 module (Bab 1) pages 3-16. Narration uses {display|spoken}
where the subtitle should show notation but the voice should read words.
"""
from engine import (Anim, Box, Bullets, Card, Math, Pic, Row, Slide, Stack, Table, Text)
import graphs as G

L2 = {"L": (100, 930), "R": (990, 1820)}          # two equal columns
LR = {"L": (100, 1000), "R": (1060, 1820)}        # text left, figure right


def T(s, size=36, **kw):
    return Text(s, size=size, **kw)


def M(tex, size=46, **kw):
    return Math(tex, size=size, **kw)


def definition(s, width=1700, size=36, **kw):
    return Card([T(s, size=size, width=width - 70)], width=width, fill=(240, 247, 252),
                outline=(150, 200, 225), **kw)


def tip(items, width=640, title="HELPFUL TIPS", size=28, **kw):
    body = [T(i, size=size, width=width - 70, bullet="•") if isinstance(i, str) else i for i in items]
    return Card(body, width=width, fill="tip", outline=(232, 190, 90), label=title,
                label_fill="gold", spacing=14, **kw)


def answer_label(**kw):
    return T("[b][n]ANSWER[/n][/b]", size=32, **kw)


def eqn(s, size=44, **kw):
    """Chemical equation in plain text (unicode sub/superscripts)."""
    return T(s, size=size, **kw)


slides = []

# ============================================================ OPENING
s = Slide("title")
s.sub = ["Chemistry 2  ·  Subtopics 1.1 – 1.4", "Reaction kinetics explained step by step"]
s.step("Welcome to Chapter One of Chemistry Two: Reaction Kinetics. "
       "In this video, we will go through the first four subtopics of the chapter, step by step, "
       "following your module.", pause=0.4)
slides.append(s)

s = Slide(title="LEARNING OUTCOMES", cols={"L": (100, 940), "R": (980, 1820)})
s.step("By the end of this video, you should be able to do the following.")
s.step("For subtopic one point one, Description of Reaction Rate: define the rate of reaction, and "
       "determine the reaction rate for each of the reactants and products.",
       Card([T("[b][n]1.1  Description of Reaction Rate[/n][/b]", 30, width=780),
             Bullets(["Define the rate of reaction.",
                      "Determine the reaction rate for each of the reactants and products."],
                     size=23, width=770, spacing=3)], width=840, col="L", y=245))
s.step("For subtopic one point two, Differential Rate Equation: write the differential rate equation, "
       "and determine the reaction rate using the differential rate equation of a reaction.",
       Card([T("[b][n]1.2  Differential Rate Equation[/n][/b]", 30, width=780),
             Bullets(["Write the differential rate equation.",
                      "Determine the reaction rate using the differential rate equation of a reaction."],
                     size=23, width=770, spacing=3)], width=840, col="R", y=245))
s.step("For subtopic one point three: write the rate law according to the reaction order; define the "
       "rate law, reaction order and half-life; write the integrated rate equations for zero, first "
       "and second order reactions; and perform calculations using them for a single reactant.",
       Card([T("[b][n]1.3  The Rate Law, the Order of a Reaction, and Half-Life[/n][/b]", 30, width=780),
             Bullets(["Write the rate law according to the reaction order.",
                      "Define the rate law, reaction order, and half-life.",
                      "Write the integrated rate equations for zero-, first-, and second-order reactions.",
                      "Perform calculations using integrated rate equations for a single reactant."],
                     size=23, width=770, spacing=3)], width=840, col="L", y=492))
s.step("And for subtopic one point four, Theory of Collisions: describe effective collisions based on "
       "the collision theory, define activation energy, determine the activation energy for both the "
       "forward and reverse reactions using an energy profile diagram, and explain the transition state theory.",
       Card([T("[b][n]1.4  Theory of Collisions[/n][/b]", 30, width=780),
             Bullets(["Describe effective collisions based on the collision theory.",
                      "Define activation energy.",
                      "Determine the activation energy for both forward and reverse reactions "
                      "using an energy profile diagram.",
                      "Explain the transition state theory."],
                     size=23, width=770, spacing=3)], width=840, col="R", y=492))
slides.append(s)

s = Slide(title="INTRODUCTION")
s.step("Let's begin with an introduction. Reaction kinetics is the study of the rates of chemical "
       "reactions, the factors that influence these rates, and the reaction mechanisms through which "
       "reactions proceed.",
       definition("[b]Reaction kinetics[/b] is the study of the [r]rates of chemical reactions[/r], the "
                  "[r]factors[/r] that influence these rates, and the [r]reaction mechanisms[/r] through "
                  "which reactions proceed."))
cards = [("Duration", "How long a reaction takes"),
         ("Cost", "Producing products in a cost-effective manner"),
         ("Control", "Methods for controlling reactions"),
         ("Yield", "Achieving maximum yield under optimal conditions")]
s.step("Reaction kinetics plays a vital role in industrial applications.",
       T("[b]Why is it important in industry?[/b]  It provides insights into:", 34, gap=34))
for i, (h, b) in enumerate(cards):
    spoken = ["the duration of reactions, in other words, how long a reaction takes,",
              "strategies for producing products in a cost-effective manner,",
              "methods for controlling reactions,",
              "and approaches to achieving maximum yield under optimal conditions."][i]
    s.step(("It provides insights into " if i == 0 else "") + spoken,
           Card([T(f"[b][t]{h}[/t][/b]", 34, width=330, center=True),
                 T(b, 28, width=330, center=True)], width=390, center=True, min_h=230,
                pos=(100 + i * 432, 520)))
slides.append(s)

# ============================================================ 1.1
SEC11 = ("1.1", "Description of Reaction Rate")
s = Slide("section", section=SEC11)
s.step("Subtopic one point one: Description of Reaction Rate. Here, we define the rate of a reaction, "
       "and learn how to write the rate for each reactant and each product.")
slides.append(s)

s = Slide(section=SEC11, title="REACTION RATE")
s.step("Reaction rate is defined as the change in the concentration of a reactant or a product over time.",
       definition("[b]Definition:[/b] Reaction rate is the [r]change in the concentration[/r] of a reactant "
                  "or a product [r]over time[/r]."))
s.step("Since it is a change in concentration per unit time, the unit of rate is "
       "{mol L⁻¹ s⁻¹,|moles per litre per second,} which is also written as {M s⁻¹.|molar per second.}",
       T("[b]Unit of rate:[/b]   mol L⁻¹ s⁻¹   or   M s⁻¹", 40, gap=20))
s.step("Consider a simple reaction, where reactant A is converted into product B. "
       "As the reaction proceeds, A is used up, while B is formed.",
       Row([Stack([T("[b][r]A[/r][/b]", 110, kind="body"), T("[b]Reactant[/b]", 34)], center=True),
            T("⟶", 90), Stack([T("[b][p]B[/p][/b]", 110), T("[b]Product[/b]", 34)], center=True)],
           gap_x=70, align="center", gap=40))
slides.append(s)

s = Slide(section=SEC11, title="RATE OF A REACTANT AND A PRODUCT", cols=L2)
s.step("For reactant A, the rate is written as: rate equals negative {d[A]|d A} over {dt.|d t.}",
       Card([T("[b][r]Reactant A[/r][/b]", 36),
             M(r"Rate = -\frac{d[A]}{dt}", 62)], width=820, col="L", fill="white",
            outline=(230, 140, 140)))
s.step("Here, {d[A]|d A} is the change in concentration of A, and {dt|d t} is the period of time.",
       T("[b]d[A][/b] = change in concentration of [r]A[/r]\n[b]dt[/b] = period of time", 32, col="L",
         gap=10))
s.step("The change, {d[A],|d A,} is negative, because the concentration of reactant A decreases with time. "
       "That is why we put a negative sign in front, so that the rate itself is a positive value.",
       T("d[A] is [b]negative[/b]: the concentration of reactant A [r][b]decreases[/b][/r] with time.", 31,
         width=820, col="L", gap=16))
s.step("For product B, the rate is: rate equals positive {d[B]|d B} over {dt.|d t.}",
       Card([T("[b][p]Product B[/p][/b]", 36),
             M(r"Rate = +\frac{d[B]}{dt}", 62)], width=820, col="R", fill="white",
            outline=(170, 140, 230)))
s.step("{d[B]|d B} is the change in concentration of B, over the period of time, {dt.|d t.}",
       T("[b]d[B][/b] = change in concentration of [p]B[/p]\n[b]dt[/b] = period of time", 32, col="R",
         gap=10))
s.step("This change is positive, because the concentration of product B increases with time.",
       T("d[B] is [b]positive[/b]: the concentration of product B [p][b]increases[/b][/p] with time.", 31,
         width=820, col="R", gap=16))
slides.append(s)

s = Slide(section=SEC11, title="CONCENTRATION AGAINST TIME", cols=LR)
s.step("Figure one point one shows how the concentrations change over time.",
       Pic(G.conc_time(), width=860, col="L", reveal="wipe"),
       T("[b]Figure 1.1[/b]", 28, col="L", dx=360))
s.step("The red curve is the reactant. It falls, because the reactant decreases over time, "
       "so the change for the reactant is negative.",
       tip(["Rate of reaction of [r]reactant[/r] is [b]negative[/b] because the reactant [b]decreases[/b] "
            "over time."], width=700, col="R", y=300))
s.step("The blue curve is the product. It rises, because the product increases over time, "
       "so the change for the product is positive.",
       tip(["Rate of reaction of [p]product[/p] is [b]positive[/b] because the product [b]increases[/b] "
            "over time."], width=700, title="TIP", col="R", gap=30))
slides.append(s)

s = Slide("example", section=SEC11, label="EXAMPLE 1.1", title="Identify reactants and products")
s.step("Example one point one. Determine the reactant and product for the following chemical equation.",
       T("Determine the reactant and product for the following chemical equation.", 34))
s.step("Ammonia, {NH₃,|N H three,} reacts with oxygen, {O₂,|O two,} to give nitrogen monoxide, "
       "{NO,|N O,} and water, {H₂O.|H two O.}",
       eqn("NH₃ + O₂  ⟶  NO + H₂O", 54, align="center", gap=20))
s.step("Reactants are written on the left of the arrow, so the reactants are {NH₃|N H three} and {O₂.|O two.}",
       answer_label(gap=40),
       T("[b][r]Reactant:[/r][/b]  NH₃ and O₂", 40, gap=10))
s.step("Products are written on the right of the arrow, so the products are {NO|N O} and {H₂O.|H two O.}",
       T("[b][p]Product:[/p][/b]  NO and H₂O", 40, gap=6))
slides.append(s)

s = Slide("example", section=SEC11, label="EXAMPLE 1.2", title="Rate for each reactant and product",
          cols={"L": (130, 900), "R": (960, 1800)})
s.step("Example one point two. Determine the reaction rate for each of the reactant and product for "
       "the decomposition of calcium carbonate, {CaCO₃,|C a C O three,} into calcium oxide, {CaO,|C a O,} "
       "and carbon dioxide, {CO₂.|C O two.}",
       T("Determine the reaction rate for each of the reactant and product for the following chemical "
         "equation.", 34, width=1640, col="L"),
       eqn("CaCO₃  ⟶  CaO + CO₂", 54, pos=(960, 340), align="center"))
s.step("The only reactant is calcium carbonate. Its concentration decreases, so its rate has a negative sign: "
       "rate equals negative {d[CaCO₃]|d of calcium carbonate} over {dt.|d t.}",
       answer_label(col="L", y=440),
       T("[b][r]Reactant:[/r][/b] reaction rate of CaCO₃", 34, col="L"),
       M(r"Rate = -\frac{d[CaCO_3]}{dt}", 54, col="L", gap=6))
s.step("There are two products. For calcium oxide: rate equals positive {d[CaO]|d of calcium oxide} over {dt.|d t.}",
       T("[b][p]Product:[/p][/b] reaction rate of CaO", 34, col="R", y=486),
       M(r"Rate = +\frac{d[CaO]}{dt}", 54, col="R", gap=6))
s.step("And for carbon dioxide: rate equals positive {d[CO₂]|d of carbon dioxide} over {dt.|d t.} "
       "Both products are formed, so both have a positive sign.",
       T("[b][p]Product:[/p][/b] reaction rate of CO₂", 34, col="R", gap=14),
       M(r"Rate = +\frac{d[CO_2]}{dt}", 54, col="R", gap=6))
slides.append(s)

s = Slide("practice", section=SEC11, label="PRACTICE 1.1")
s.step("Now it's your turn. Practice one point one. Determine the reactant, the product, and the rate of "
       "reaction of each substance for the following five reactions. Pause the video and try them before "
       "moving on.",
       T("1.  Determine the reactant, product and rate of reaction of each element for the following "
         "chemical reaction:", 34, width=1600, dx=40),
       Bullets(["C + O₂ → CO₂", "Fe + S → FeS", "NH₃ + HCl → NH₄Cl", "CuO + H₂ → Cu + H₂O", "C + O → CO"],
               size=40, bullet="roman", spacing=14, dx=120, gap=20), pause=2.5)
slides.append(s)

# ============================================================ 1.2
SEC12 = ("1.2", "Differential Rate Equation")
s = Slide("section", section=SEC12)
s.step("Subtopic one point two: the Differential Rate Equation, which is also called the instantaneous "
       "rate equation.")
slides.append(s)

s = Slide(section=SEC12, title="DIFFERENTIAL RATE EQUATION")
s.step("A differential rate equation describes the relationship between the rate at which reactants are "
       "consumed and the rate at which products are formed during a chemical reaction.",
       definition("[b]Definition:[/b] A differential rate equation describes the relationship between the "
                  "[r]rate at which reactants are consumed[/r] and the [p]rate at which products are "
                  "formed[/p] during a chemical reaction."))
s.step("Consider the general reaction: little a, A, plus little b, B, gives little c, C, plus little d, D.",
       Row([T("[b][r]aA + bB[/r][/b]", 54), T("⟶", 54), T("[b][p]cC + dD[/p][/b]", 54)],
           gap_x=50, align="center", gap=16),
       Row([T("Reactant", 28, color="red"), T("Product", 28, color="purple")], gap_x=330, align="center",
           gap=-12))
s.step("The differential rate equation is: rate equals negative one over a, {d[A]|d A} by {dt,|d t,} "
       "which equals negative one over b, {d[B]|d B} by {dt,|d t,} "
       "which equals positive one over c, {d[C]|d C} by {dt,|d t,} "
       "which also equals positive one over d, {d[D]|d D} by {dt.|d t.}",
       Card([M([(r"Rate =", "ink"), (r"-\frac{1}{a}\frac{d[A]}{dt}", "red"), ("=", "ink"),
                (r"-\frac{1}{b}\frac{d[B]}{dt}", "red"), ("=", "ink"),
                (r"+\frac{1}{c}\frac{d[C]}{dt}", "blue"), ("=", "ink"),
                (r"+\frac{1}{d}\frac{d[D]}{dt}", "blue")], 54),
             T("*[r][b]a, b[/b][/r], [bl][b]c[/b][/bl] and [p][b]d[/b][/p] are the stoichiometric "
               "coefficients", 26)], fill="white", outline=(60, 70, 85), radius=8, align="center", gap=14, pad=20))
slides.append(s)

s = Slide(section=SEC12, title="WRITING THE DIFFERENTIAL RATE EQUATION")
s.step("Here, a, b, c and d are the stoichiometric coefficients from the balanced equation. "
       "Each rate of change is divided by its own coefficient, so that the reaction has one single rate, "
       "whichever substance we measure. Reactants take a negative sign because they are consumed, "
       "and products take a positive sign because they are formed.",
       M([(r"Rate =", "ink"), (r"-\frac{1}{a}\frac{d[A]}{dt}", "red"), ("=", "ink"),
          (r"-\frac{1}{b}\frac{d[B]}{dt}", "red"), ("=", "ink"),
          (r"+\frac{1}{c}\frac{d[C]}{dt}", "blue"), ("=", "ink"),
          (r"+\frac{1}{d}\frac{d[D]}{dt}", "blue")], 60, align="center", y=270),
       Row([tip(["Divide each rate by its own [b]stoichiometric coefficient[/b] (a, b, c, d)."], width=540,
                title="RULE 1", size=32, min_h=260),
            tip(["[r]Reactants[/r] take a [b]negative sign (−)[/b]: they are being consumed."], width=540,
                title="RULE 2", size=32, min_h=260),
            tip(["[p]Products[/p] take a [b]positive sign (+)[/b]: they are being formed."], width=540,
                title="RULE 3", size=32, min_h=260)],
           gap_x=40, align="center", gap=70))
slides.append(s)

s = Slide("example", section=SEC12, label="EXAMPLE 1.3", title="Write the differential rate equation")
s.step("Example one point three. Write the differential rate equation for the following chemical reaction: "
       "two {Mg|M g} plus {O₂|O two} gives two {MgO.|M g O.}",
       T("Write the differential rate equation for the following chemical reaction.", 34),
       eqn("2Mg + O₂  ⟶  2MgO", 54, align="center", gap=20))
s.step("First, read the coefficients. Magnesium has a coefficient of two, oxygen has one, "
       "and magnesium oxide has two.",
       Row([T("Mg: [b][r]a = 2[/r][/b]", 38), T("O₂: [b][r]b = 1[/r][/b]", 38),
            T("MgO: [b][bl]c = 2[/bl][/b]", 38)], gap_x=90, align="center", gap=30))
s.step("So, rate equals negative one half {d[Mg]|d M g} by {dt,|d t,} equals negative one over one "
       "{d[O₂]|d O two} by {dt,|d t,} equals positive one half {d[MgO]|d M g O} by {dt.|d t.}",
       answer_label(gap=30),
       M([(r"Rate =", "ink"), (r"-\frac{1}{2}\frac{d[Mg]}{dt}", "red"), ("=", "ink"),
          (r"-\frac{1}{1}\frac{d[O_2]}{dt}", "red"), ("=", "ink"),
          (r"+\frac{1}{2}\frac{d[MgO]}{dt}", "blue")], 56, align="center", gap=10))
slides.append(s)

s = Slide("example", section=SEC12, label="EXAMPLE 1.4", title="Using the differential rate equation")
s.step("Example one point four. Nitrogen dioxide gas decomposes to nitrogen monoxide gas and oxygen gas, "
       "according to the balanced equation: two {NO₂|N O two} gives two {NO|N O} plus {O₂.|O two.}",
       T("Nitrogen dioxide gas decomposes to nitrogen monoxide gas and oxygen gas according to the "
         "following balanced equation.", 32, width=1640),
       eqn("2NO₂(g)  ⟶  2NO(g) + O₂(g)", 48, align="center", gap=10))
s.step("Part a: write the differential rate equation for the dissociation of {NO₂|N O two} gas. "
       "Part b: if the rate of disappearance of {NO₂|N O two} is {1.0 × 10⁻³ M s⁻¹,|one point zero times "
       "ten to the power of negative three molar per second,} calculate the rate of formation of {NO|N O} "
       "gas under the same conditions. "
       "Part c: explain the relationship between the rate of disappearance of reactants and the rate of "
       "formation of products.",
       Bullets(["Write the differential rate equation for the dissociation of NO₂ gas.",
                "If the rate of disappearance of NO₂ gas is 1.0 × 10⁻³ M s⁻¹, calculate the rate of "
                "formation of NO gas under the same conditions of temperature and pressure.",
                "Explain the relationship between rate of disappearance of reactants and the rate of "
                "formation of products."], size=30, width=1600, bullet="alpha", spacing=8, gap=10))
s.step("For part a, the coefficients are two, two and one. So: rate equals negative one half "
       "{d[NO₂]|d N O two} by {dt,|d t,} equals positive one half {d[NO]|d N O} by {dt,|d t,} "
       "equals positive one over one {d[O₂]|d O two} by {dt.|d t.}",
       Row([T("[b]a)[/b]", 34),
            M([(r"Rate =", "ink"), (r"-\frac{1}{2}\frac{d[NO_2]}{dt}", "red"), ("=", "ink"),
               (r"+\frac{1}{2}\frac{d[NO]}{dt}", "blue"), ("=", "ink"),
               (r"+\frac{1}{1}\frac{d[O_2]}{dt}", "blue")], 50)], gap_x=30, gap=24, dx=20))
slides.append(s)

s = Slide("example", section=SEC12, label="EXAMPLE 1.4", title="Answer (b) and (c)",
          cols={"L": (130, 1050), "R": (1110, 1800)})
s.step("For part b, we are given that negative {d[NO₂]|d N O two} by {dt|d t} equals "
       "{1.0 × 10⁻³ M s⁻¹.|one point zero times ten to the power of negative three molar per second.}",
       T("[b]b)[/b]  Given,", 34, col="L"),
       M(r"-\frac{d[NO_2]}{dt} = 1.0\times10^{-3}\ M\,s^{-1}", 46, col="L", dx=40))
s.step("Substitute this into the differential rate equation, using only the terms for {NO₂|N O two} "
       "and {NO.|N O.}",
       T("Substitute in the differential rate equation:", 30, col="L", gap=8),
       M(r"Rate = -\frac{1}{2}\frac{d[NO_2]}{dt} = +\frac{1}{2}\frac{d[NO]}{dt}", 44, col="L", dx=40))
s.step("One half of {1.0 × 10⁻³|one point zero times ten to the negative three} equals one half of "
       "{d[NO]|d N O} by {dt.|d t.}",
       M(r"\frac{1}{2}(1.0\times10^{-3}) = +\frac{1}{2}\frac{d[NO]}{dt}", 44, col="L", dx=40, gap=6))
s.step("The halves cancel, so the rate of formation of {NO|N O} is {1.0 × 10⁻³ M s⁻¹.|one point zero times "
       "ten to the power of negative three molar per second.}",
       Card([M(r"+\frac{d[NO]}{dt} = 1.0\times10^{-3}\ M\,s^{-1}", 46)], fill=(232, 248, 236),
            outline=(80, 180, 110), col="L", dx=30, gap=10))
s.step("For part c: one half of the rate of disappearance of {NO₂|N O two} is equal to one half of the rate "
       "of formation of {NO,|N O,} and is equal to one times the rate of formation of {O₂.|O two.} "
       "In other words, {NO₂|N O two} disappears at the same rate that {NO|N O} forms, "
       "and twice as fast as {O₂|O two} forms.",
       Card([T("[b]c)[/b]", 34),
             T("The rate of disappearance of ½ NO₂ is ½ of the rate of formation of NO and 1 of the rate "
               "of formation of O₂.", 30, width=600),
             M(r"\frac{1}{2}\left(-\frac{d[NO_2]}{dt}\right)=\frac{1}{2}\frac{d[NO]}{dt}=\frac{d[O_2]}{dt}", 30)],
            width=690, col="R", y=255, fill="tip", outline=(232, 190, 90)))
slides.append(s)

s = Slide("practice", section=SEC12, label="PRACTICE 1.2")
s.step("Practice one point two. Here are three questions using the differential rate equation. "
       "In each one, use the coefficients of the balanced equation to link the rate of disappearance of "
       "the reactant to the rate of formation of the product. Pause the video and try them.",
       Bullets(["Determine the rate of formation of Cl₂ according to the balanced equation\n"
                "2NOCl(g) → 2NO(g) + Cl₂(g).  Given the rate of disappearance of NOCl is 2 × 10⁻³ M s⁻¹.",
                "Consider the equation  NH₄NO₂(g) → N₂(g) + 2H₂O(g).  Determine the rate of formation of "
                "H₂O when the rate of disappearance of NH₄NO₂ is 1.05 × 10⁻³ M s⁻¹.",
                "Nitrosyl bromide gas decomposes:  2NOBr(g) → 2NO(g) + Br₂(g).  If the rate of "
                "disappearance of NOBr is 1.5 × 10⁻³ M s⁻¹, calculate the rate of formation of Br₂ gas "
                "under the same conditions of temperature and pressure."],
               size=31, width=1620, bullet="num", spacing=30, dx=20), pause=2.5)
slides.append(s)

# ============================================================ 1.3
SEC13 = ("1.3", "The Rate Law, the Order of a Reaction, and Half-Life")
s = Slide("section", section=SEC13)
s.step("Subtopic one point three: the Rate Law, the Order of a Reaction, and Half-Life.")
slides.append(s)

s = Slide(section=SEC13, title="RATE LAW", cols={"L": (100, 1150), "R": (1200, 1820)})
s.step("The rate law, or rate equation, shows an equation that relates the rate of reaction to the rate "
       "constant, k, and the concentration of the reactants raised to certain powers.",
       definition("[b]Definition:[/b] The rate law, or rate equation, shows an [r]equation[/r] that relates "
                  "the [r]rate of reaction[/r] to the rate constant ([r]k[/r]) and the [r]concentration[/r] "
                  "of the [r]reactants[/r] raised to certain powers.", width=1720, size=34))
s.step("For the reaction, a A plus b B gives c C plus d D, the rate law is written as: "
       "rate equals k, times the concentration of A to the power m, times the concentration of B to the power n.",
       T("[b][g]a[/g]A + [g]b[/g]B  ⟶  [g]c[/g]C + [g]d[/g]D[/b]", 50, col="L", y=440, dx=150),
       M(r"Rate = k[A]^m[B]^n", 66, col="L", dx=170, gap=10))
s.step("Here, k is the rate constant, m is the order of reaction with respect to reactant A, "
       "and n is the order of reaction with respect to reactant B.",
       Row([T("where", 31), Stack([T("[b]k[/b] = rate constant", 31),
                                   T("[b]m[/b] = order of reaction with respect to reactant A", 31),
                                   T("[b]n[/b] = order of reaction with respect to reactant B", 31)], spacing=2)],
           gap_x=20, valign="top", col="L", gap=20))
s.step("Two important tips. The order of reaction, m and n, can only be determined experimentally. "
       "They are not simply taken from the coefficients of the balanced equation. "
       "And the overall order of reaction is m plus n.",
       tip(["The order of reaction ([i]m[/i] and [i]n[/i]) can only be determined [b]experimentally[/b].",
            "Overall order of reaction = [b]m + n[/b]."], width=600, col="R", y=450))
slides.append(s)

s = Slide(section=SEC13, title="ORDER OF REACTION")
s.step("The order of reaction is defined as the power to which the reactant's concentration is raised in "
       "the rate law.",
       definition("[b]Definition:[/b] The order of reaction is defined as the [r]power to which the "
                  "reactant's concentration[/r] is raised in the rate law."))
s.step("In the rate law, rate equals k times A to the m, times B to the n, the power m is the order with "
       "respect to A, and the power n is the order with respect to B.",
       M([(r"Rate = k", "ink"), (r"[A]^{m}", "red"), (r"[B]^{n}", "purple")], 80,
         align="center", gap=40),
       Row([T("[r][b]m[/b][/r] = order with respect to A", 34),
            T("[p][b]n[/b][/p] = order with respect to B", 34)], gap_x=120, align="center", gap=10))
s.step("Adding them gives the overall order of the reaction. For example, if m is one and n is two, the "
       "overall order is three. Let's see how to find these orders from experimental data.",
       Card([T("Overall order of reaction  =  [r][b]m[/b][/r] + [p][b]n[/b][/p]", 40)], align="center",
            gap=40, fill="tip", outline=(232, 190, 90)))
slides.append(s)

s = Slide("example", section=SEC13, label="EXAMPLE 1.5", title="Finding the order from experimental data",
          cols={"L": (130, 1240), "R": (1290, 1810)})
s.step("Example one point five. Consider the reaction, A plus B gives product. Three experiments were done, "
       "and the initial rate was measured each time.",
       T("Consider the following reaction given by the equation:", 32, col="L"),
       eqn("A + B  ⟶  Product", 44, pos=(960, 330), align="center"))
tbl = Table([["Experiment", "[A₀]  (mol L⁻¹)", "[B₀]  (mol L⁻¹)", "Initial rate  (mol L⁻¹ s⁻¹)"],
             ["1", "0.3", "0.3", "0.6"], ["2", "0.3", "0.6", "2.4"], ["3", "0.6", "0.3", "1.2"]],
            colw=[215, 250, 250, 395], size=27, pad=14, col="L", y=430)
s.step("In experiment one, A and B are both 0.3 moles per litre, and the rate is 0.6. "
       "In experiment two, A is 0.3, B is 0.6, and the rate is 2.4. "
       "In experiment three, A is 0.6, B is 0.3, and the rate is 1.2.", tbl)
s.step("Determine: a, the order of reaction with respect to each reactant; b, the rate law for this "
       "reaction; and c, the overall order of reaction.",
       Card([T("[b]Determine:[/b]", 32),
             Bullets(["the order of reaction with respect to each reactant.", "the rate law for this reaction.",
                      "the overall order of reaction."], size=30, bullet="alpha", spacing=8, width=450)],
            width=520, fill="tip", outline=(232, 190, 90), col="R", y=430))
slides.append(s)

def ex15_tbl(hl):
    return Table([["Exp", "[A₀]", "[B₀]", "Rate"], ["1", "0.3", "0.3", "0.6"], ["2", "0.3", "0.6", "2.4"],
                  ["3", "0.6", "0.3", "1.2"]], colw=[110, 140, 140, 140], size=28, pad=9, highlight=hl)
s = Slide("example", section=SEC13, label="EXAMPLE 1.5", title="Answer (a): order with respect to B",
          cols={"L": (130, 1180), "R": (1260, 1800)})
s.step("The rate equation is: rate equals k, A to the m, B to the n. To find n, choose the experiments "
       "where the concentration of A remains constant. That is experiments one and two.",
       M(r"Rate = k[A]^m[B]^n", 46, col="L"),
       T("To find [b]n[/b], choose experiments where [b][A] remains constant[/b]: experiments 1 and 2.", 30,
         width=1040, col="L", gap=4),
       Stack([T("[gr]Data from the table[/gr]", 24), ex15_tbl((1, 2))], col="R", y=270))
s.step("Substitute the values from experiments one and two. Equation one: 0.6 equals k, times 0.3 to the m, "
       "times 0.3 to the n. Equation two: 2.4 equals k, times 0.3 to the m, times 0.6 to the n.",
       M(r"0.6 = k(0.3)^m(0.3)^n\quad\cdots\ (1)", 42, col="L", gap=10, dx=30),
       M(r"2.4 = k(0.3)^m(0.6)^n\quad\cdots\ (2)", 42, col="L", gap=4, dx=30))
s.step("Divide equation two by equation one. The k and the 0.3 to the m cancel out, leaving: "
       "2.4 over 0.6 equals 0.6 over 0.3, all to the power n.",
       Row([T("Divide (2) by (1):", 30), M(r"\frac{2.4}{0.6} = \left(\frac{0.6}{0.3}\right)^n", 46)],
           gap_x=30, col="L", gap=10, dx=30))
s.step("So four equals two to the power n, which gives n equals two. "
       "Therefore, the reaction is second order with respect to B.",
       Row([M(r"4 = 2^n", 46), M(r"n = 2", 46)], gap_x=80, col="L", gap=4, dx=60),
       Card([T("The reaction is [b][r]second order[/r][/b] with respect to [b]B[/b].", 32)],
            fill=(232, 248, 236), outline=(80, 180, 110), col="R", y=640, width=540))
slides.append(s)

s = Slide("example", section=SEC13, label="EXAMPLE 1.5", title="Answer (a), (b) and (c)",
          cols={"L": (130, 1180), "R": (1260, 1800)})
s.step("To find m, choose the experiments where the concentration of B remains constant. "
       "That is experiments one and three.",
       T("To find [b]m[/b], choose experiments where [b][B] remains constant[/b]: experiments 1 and 3.", 30,
         width=1040, col="L"),
       Stack([T("[gr]Data from the table[/gr]", 24), ex15_tbl((1, 3))], col="R", y=270))
s.step("Equation one: 0.6 equals k, 0.3 to the m, 0.3 to the n. Equation three: 1.2 equals k, "
       "0.6 to the m, 0.3 to the n.",
       M(r"0.6 = k(0.3)^m(0.3)^n\quad\cdots\ (1)", 40, col="L", gap=6, dx=30),
       M(r"1.2 = k(0.6)^m(0.3)^n\quad\cdots\ (3)", 40, col="L", gap=2, dx=30))
s.step("Divide equation three by equation one: 1.2 over 0.6 equals 0.6 over 0.3, to the power m. "
       "So two equals two to the power m, and m equals one. The reaction is first order with respect to A.",
       Row([T("Divide (3) by (1):", 28), M(r"\frac{1.2}{0.6} = \left(\frac{0.6}{0.3}\right)^m", 42),
            M(r"2 = 2^m", 42), M(r"m = 1", 42)], gap_x=40, col="L", gap=6, dx=30),
       T("The reaction is [b][r]first order[/r][/b] with respect to [b]A[/b].", 30, col="L", gap=0, dx=30))
s.step("Part b: putting m equals one and n equals two into the rate equation, the rate law is: "
       "rate equals k, times A, times B squared.",
       Row([T("[b]b)[/b] The rate law is:", 32), M(r"Rate = k[A][B]^2", 48)], gap_x=30, col="L", gap=16))
s.step("Part c: the overall order of reaction is one plus two, which equals three. "
       "This is a third order reaction overall.",
       Row([T("[b]c)[/b] Overall order of reaction:", 32), M(r"= 1 + 2 = 3", 48)], gap_x=30, col="L", gap=4),
       Card([M(r"Rate = k[A][B]^2", 44), T("Overall order = [b]3[/b]", 32)], fill=(232, 248, 236),
            outline=(80, 180, 110), col="R", y=600, width=540, center=True))
slides.append(s)

s = Slide("example", section=SEC13, label="EXAMPLE 1.6", title="Calculating the rate constant, k",
          cols={"L": (130, 880), "R": (940, 1810)})
s.step("Example one point six. The gas-phase decomposition of phosphorus pentachloride, {PCl₅,|P C l five,} "
       "is a first order reaction. It decomposes into {PCl₃|P C l three} and chlorine gas.",
       T("The gas-phase decomposition of PCl₅ is a first order reaction.", 31, width=740, col="L"),
       eqn("PCl₅(g) → PCl₃(g) + Cl₂(g)", 38, col="L", gap=4, dx=20))
s.step("Part a: write the rate equation. Part b: if the concentration of {PCl₅|P C l five} is "
       "{1.5 × 10⁻³ M|one point five times ten to the negative three molar} and the rate of decomposition is "
       "{3.75 × 10⁻⁶ M s⁻¹,|three point seven five times ten to the negative six molar per second,} calculate k.",
       Bullets(["Write the rate equation.",
                "If [PCl₅] = 1.5 × 10⁻³ M and the rate of decomposition is 3.75 × 10⁻⁶ M s⁻¹, calculate k."],
               size=30, width=740, bullet="alpha", col="L", gap=10))
s.step("Part a: since it is first order, the rate equation is: rate equals k times the concentration of "
       "{PCl₅,|P C l five,} to the power one.",
       answer_label(col="R", y=262),
       Row([T("a) First order rate:", 30), M(r"Rate = k[PCl_5]^1", 42)], gap_x=24, col="R", gap=4))
s.step("Part b: the rate is negative {d[PCl₅]|d P C l five} by {dt,|d t,} which equals "
       "{3.75 × 10⁻⁶ M s⁻¹.|three point seven five times ten to the negative six molar per second.} "
       "Notice the negative sign: the rate cannot be a negative value.",
       T("b) Solve for k:", 30, col="R", gap=10),
       M(r"Rate = -\frac{1}{1}\frac{d[PCl_5]}{dt} = 3.75\times10^{-6}\ M\,s^{-1}", 36, col="R", dx=20),
       Card([T("[b]Rate cannot be a negative value[/b]", 26, width=300, center=True)], fill=(244, 196, 140),
            outline=(200, 120, 40), pos=(470, 700), radius=40))
s.step("Rearrange the rate law: k equals rate divided by the concentration of {PCl₅.|P C l five.} "
       "That is {3.75 × 10⁻⁶|three point seven five times ten to the negative six} divided by "
       "{1.50 × 10⁻³,|one point five zero times ten to the negative three,} which gives k equals "
       "{2.50 × 10⁻³ s⁻¹.|two point five zero times ten to the negative three per second.}",
       M(r"k = \frac{rate}{[PCl_5]} = \frac{3.75\times10^{-6}\ M\,s^{-1}}{1.50\times10^{-3}\ M}", 38,
         col="R", dx=20, gap=6),
       Card([M(r"k = 2.50\times10^{-3}\ s^{-1}", 42)], fill=(232, 248, 236), outline=(80, 180, 110),
            col="R", dx=20, gap=6))
slides.append(s)

s = Slide(section=SEC13, title="UNIT OF RATE CONSTANT, k")
s.step("The unit of the rate constant, k, depends on the order of the reaction. Since the rate always has "
       "the unit {M s⁻¹,|molar per second,} we can work out the unit of k by rearranging the rate law.",
       T("The unit of [b]k[/b] depends on the order. Rate is always in [b]M s⁻¹[/b], so rearrange the rate law "
         "for k:", 34, width=1700))
for i, (name, lines, unit, spoken) in enumerate([
    ("Zero order reaction", [r"Rate = k[A]^0", r"Rate = k"], r"Unit,\ k = M\,s^{-1}",
     "For a zero order reaction, rate equals k times A to the power zero, so rate simply equals k. "
     "The unit of k is the same as the rate: {M s⁻¹.|molar per second.}"),
    ("First order reaction", [r"Rate = k[A]^1", r"k = \frac{Rate}{[A]}"],
     r"Unit,\ k = \frac{M\,s^{-1}}{[M]} = s^{-1}",
     "For a first order reaction, rate equals k times A. So k equals rate over A, and the unit is "
     "{M s⁻¹|molar per second} divided by {M,|molar,} which is {s⁻¹.|per second.}"),
    ("Second order reaction", [r"Rate = k[A]^2", r"k = \frac{Rate}{[A]^2}"],
     r"Unit,\ k = \frac{M\,s^{-1}}{[M]^2} = M^{-1}s^{-1}",
     "For a second order reaction, rate equals k times A squared. So k equals rate over A squared, and the "
     "unit is {M s⁻¹|molar per second} divided by {M²,|molar squared,} which is "
     "{M⁻¹ s⁻¹.|per molar per second.}")]):
    s.step(spoken, Card([T(f"[b]{name}[/b]", 30, width=470, center=True)] +
                        [M(l, 40) for l in lines] + [Card([M(unit, 38)], fill="white", outline="gold",
                                                          pad=14)],
                        width=540, fill="tip", outline=(232, 190, 90), pos=(110 + i * 580, 380),
                        spacing=18, min_h=440))
slides.append(s)

s = Slide("practice", section=SEC13, label="PRACTICE 1.3", cols={"L": (120, 930), "R": (990, 1800)})
s.step("Practice one point three. For each reaction, write the rate equation using the given order, then "
       "calculate the rate constant, k, and give its unit. Pause the video and try all four.",
       T("[b]1.[/b] The decomposition of species A (heterogeneous surface reaction) is zero order in A:\n"
         "        A(g) → Products\n   a) Write the rate equation.\n   b) If [A] = 2 × 10⁻³ M and the rate of "
         "disappearance is 3.75 × 10⁻⁶ M s⁻¹, calculate k.", 28, width=800, col="L"),
       T("[b]2.[/b] The reaction below is a first order reaction.\n        2N₂O₅(g) → 4NO₂(g) + O₂(g)\n"
         "   a) Write the rate equation.\n   b) If [N₂O₅] = 1.5 × 10⁻³ M and the rate of disappearance is "
         "8.6 × 10⁻⁷ M s⁻¹, calculate k.", 28, width=800, col="L", gap=24),
       T("[b]3.[/b] Reaction 2NO₂(g) → 2NO(g) + O₂(g) is known to be a second order reaction.\n"
         "   a) Write the rate equation.\n   b) If [NO₂] = 4.0 × 10⁻³ M and the rate of disappearance is "
         "6.4 × 10⁻⁵ M s⁻¹, find k.", 28, width=800, col="R"),
       T("[b]4.[/b] 2NH₃(g) → N₂(g) + 3H₂(g) is a zero order reaction.\n   a) Write the rate equation.\n"
         "   b) If [NH₃] = 2.5 × 10⁻³ M and the rate of disappearance is 6 × 10⁻⁶ M s⁻¹, calculate k.", 28,
         width=800, col="R", gap=24), pause=2.5)
slides.append(s)

s = Slide(section=SEC13, title="INTEGRATED RATE EQUATION")
s.step("Next, the integrated rate equation. It is the mathematical relationship that expresses the "
       "concentration of reactants, or products, as a function of time for a chemical reaction.",
       definition("[b]Definition:[/b] The integrated rate equation is the mathematical relationship that "
                  "expresses the [r]concentration of reactants (or products)[/r] as a function of [r]time[/r] "
                  "for a chemical reaction."))
s.step("The integrated rate equation is obtained by integrating the differential rate law. "
       "It shows how the concentration of a substance changes over time, and its form depends on the "
       "order of the reaction.",
       tip(["Integrated rate equation is obtained by [r][b]integrating the differential rate law[/b][/r], and it "
            "shows how the concentration of a substance changes over time depending on the [r][b]order of the "
            "reaction[/b][/r]."], width=1700, size=31, gap=40))
s.step("So, while the rate law tells us the rate at a given concentration, the integrated rate equation "
       "tells us the concentration at a given time. Let's look at each order.",
       Row([Card([T("[b]Rate law[/b]", 32, width=560, center=True),
                  T("rate  ⟵  concentration", 30, width=560, center=True)], width=640, center=True),
            T("⟶", 60),
            Card([T("[b]Integrated rate equation[/b]", 32, width=560, center=True),
                  T("concentration  ⟵  time", 30, width=560, center=True)], width=640, center=True)],
           gap_x=50, align="center", gap=24))
slides.append(s)

s = Slide(section=SEC13, title="INTEGRATED RATE LAWS FOR EACH ORDER")
cols_data = [
    ("Zero order reaction",
     [r"Rate = k[A]^0", r"Rate = k", r"\frac{-d[A]}{dt} = k", r"-\int_{A_0}^{A}d[A] = k\int_0^t dt",
      r"-([A]-[A_0]) = kt"],
     r"[A_0]-[A] = kt",
     "For a zero order reaction, rate equals k, so negative {d[A]|d A} by {dt|d t} equals k. "
     "Integrating from time zero to time t gives the integrated rate law for a zero order reaction: "
     "the initial concentration, {[A]₀,|A nought,} minus the concentration A, equals k t."),
    ("First order reaction",
     [r"Rate = k[A]", r"\frac{-d[A]}{dt} = k[A]", r"-\int_{A_0}^{A}\frac{1}{[A]}d[A] = k\int_0^t dt",
      r"-(\ln[A]-\ln[A_0]) = kt", r"\ln[A]-\ln[A_0] = -kt"],
     r"\ln[A] = -kt + \ln[A_0]",
     "For a first order reaction, rate equals k times A. Separating and integrating gives: natural log of A, "
     "minus natural log of {[A]₀,|A nought,} equals negative k t. So the integrated rate law for a first "
     "order reaction is: natural log of A equals negative k t, plus natural log of {[A]₀.|A nought.}"),
    ("Second order reaction",
     [r"Rate = k[A]^2", r"\frac{-d[A]}{dt} = k[A]^2", r"-\int_{A_0}^{A}\frac{1}{[A]^2}d[A] = k\int_0^t dt",
      r"\frac{1}{[A]}-\frac{1}{[A_0]} = kt"],
     r"\frac{1}{[A]} = \frac{1}{[A_0]} + kt",
     "For a second order reaction, rate equals k times A squared. Integrating gives the integrated rate law "
     "for a second order reaction: one over A equals one over {[A]₀,|A nought,} plus k t."),
]
for i, (name, lines, final, spoken) in enumerate(cols_data):
    s.step(spoken, Card([T(f"[b]{name}[/b]", 28, width=470, center=True)] + [M(l, 34) for l in lines] +
                        [Card([T("[b]Integrated rate law:[/b]", 24), M(final, 36)], fill=(244, 196, 100),
                              outline=(60, 60, 60), pad=12, radius=6)],
                        width=550, fill="white", outline=(60, 60, 60), pos=(105 + i * 578, 236), spacing=13,
                        min_h=590))
s.step("Note: you do not need to memorize the integration process. It is shown here only to illustrate "
       "where the equations come from. What you must know are the three integrated rate laws in the boxes.",
       T("⚠  It is not necessary to memorize the integration process; it is presented here to illustrate the "
         "origin of the equation.", 26, color=(150, 40, 40), pos=(960, 852), align="center"))
slides.append(s)

s = Slide(section=SEC13, title="HALF-LIFE", cols=LR)
s.step("Now, half-life. The half-life is the time required for the concentration of a reactant to decrease "
       "to half of its initial concentration. Its symbol is {t½.|t half.}",
       definition("[b]Definition:[/b] The [r]time required[/r] for the [r]concentration of a reactant to "
                  "decrease to half[/r] of its [r]initial concentration[/r].", width=1720))
s.step("In symbols: after one half-life, the concentration of A equals one half of the initial "
       "concentration, {[A]₀.|A nought.}",
       M(r"At\ t = t_{\frac{1}{2}}:\quad [A] = \frac{1}{2}[A_0]", 56, col="L", gap=40, dx=40))
s.step("For example, if a reactant starts at 0.8 moles per litre, then after one half-life it is 0.4, "
       "and after a second half-life it is 0.2. How long each half-life takes depends on the order of the "
       "reaction, as we will see in the summary table.",
       Row([Card([T("[b]0.8[/b]", 40, width=120, center=True)], fill=(214, 238, 248), width=170, center=True),
            T("⟶", 48), Card([T("[b]0.4[/b]", 40, width=120, center=True)], fill=(214, 238, 248), width=170,
                             center=True),
            T("⟶", 48), Card([T("[b]0.2[/b]", 40, width=120, center=True)], fill=(214, 238, 248), width=170,
                             center=True)], gap_x=30, col="L", gap=30, dx=40),
       T("mol L⁻¹  ·  each arrow is one half-life", 28, color="gray", col="L", dx=60))
slides.append(s)

# ---- Table 1.1 split in two slides, revealed row by row
CW = [290, 480, 480, 480]


def trow(cells, size=24, head=False, gap=-16, row_min=0):
    return Table([cells], colw=CW, size=size, header=1 if head else 0, pad=12,
                 first_col_fill=(190, 194, 200), gap=gap, align="center", row_min=row_min)


s = Slide(section=SEC13, title="SUMMARY OF ZERO, FIRST AND SECOND ORDER  (Table 1.1)", top=222)
s.step("Table one point one summarises zero, first and second order reactions. Let's go through it row by row.",
       trow(["Order", "Zero order", "First order", "Second order"], size=28, head=True, gap=0))
s.step("Definitions. A zero order reaction is one where the reaction rate remains constant, and is not "
       "affected by the reactant's concentration. In a first order reaction, the rate increases in direct "
       "proportion to the reactant's concentration. In a second order reaction, the rate is directly "
       "proportional to the square of the reactant's concentration.",
       trow(["[b]Definition[/b]",
             "A chemical reaction where the [r]rate remains constant[/r] and is not affected by the reactant’s "
             "concentration.",
             "A chemical reaction where the reaction [r]rate increases in direct proportion[/r] to the "
             "reactant’s concentration.",
             "A chemical reaction where the reaction [r]rate is directly proportional[/r] to the "
             "[r]square[/r] of the reactant’s concentration."]))
s.step("The rate laws for a single reactant are: rate equals k for zero order, rate equals k times A for "
       "first order, and rate equals k times A squared for second order.",
       trow(["[b]Rate law (single reactant)[/b]", M(r"Rate = k", 36), M(r"Rate = k[A]", 36),
             M(r"Rate = k[A]^2", 36)]))
s.step("On a graph of rate against concentration: zero order gives a horizontal line, since the rate does not "
       "change. First order gives a straight line through the origin. Second order gives an upward curve, "
       "a parabola.",
       trow(["[b]Rate vs [A] graph[/b]", Pic(G.rate_vs_conc(0), width=300), Pic(G.rate_vs_conc(1), width=300),
             Pic(G.rate_vs_conc(2), width=300)]))
slides.append(s)

s = Slide(section=SEC13, title="SUMMARY OF ZERO, FIRST AND SECOND ORDER  (Table 1.1)", top=222)
s.step("Continuing the table, the unit of the rate constant, k.",
       trow(["Order", "Zero order", "First order", "Second order"], size=28, head=True, gap=0))
s.step("For zero order, k has the unit of concentration per time, such as {M time⁻¹,|molar per unit time,} "
       "or {mol L⁻¹ time⁻¹.|moles per litre per unit time.} For first order, the unit is {time⁻¹.|per unit time.} "
       "For second order, it is {M⁻¹ time⁻¹,|per molar per unit time,} or {L mol⁻¹ time⁻¹.|litres per mole per unit time.}",
       trow(["[b]Rate constant, k (unit)[/b]", "M time⁻¹\nmol dm⁻³ time⁻¹\nmol L⁻¹ time⁻¹", "time⁻¹",
             "M⁻¹ time⁻¹\nmol⁻¹ dm³ time⁻¹\nL mol⁻¹ time⁻¹"], size=23))
s.step("The integrated rate equations: {[A]₀|A nought} minus A equals k t for zero order; natural log of "
       "{[A]₀|A nought} over A equals k t for first order; and one over A equals one over {[A]₀|A nought} "
       "plus k t for second order.",
       trow(["[b]Integrated rate equation[/b]", M(r"[A_0]-[A] = kt", 32), M(r"\ln\frac{[A_0]}{[A]} = kt", 32),
             M(r"\frac{1}{[A]} = \frac{1}{[A_0]} + kt", 32)]))
s.step("And the half-life formulas. Zero order: {t½|t half} equals {[A]₀|A nought} over two k. "
       "First order: {t½|t half} equals natural log of two, over k. "
       "Second order: {t½|t half} equals one over k times {[A]₀.|A nought.}",
       trow(["[b]Half-life[/b]", M(r"t_{\frac{1}{2}} = \frac{[A_0]}{2k}", 34),
             M(r"t_{\frac{1}{2}} = \frac{\ln 2}{k}", 34), M(r"t_{\frac{1}{2}} = \frac{1}{k[A_0]}", 34)]))
s.step("Notice that only the first order half-life does not depend on the initial concentration.",
       pause=0.2)
slides.append(s)

s = Slide(section=SEC13, title="CONCENTRATION AGAINST TIME  (Table 1.1)", top=230)
s.step("The last row of the table shows graphs of concentration against time, with the half-lives marked.",
       Table([["Order", "Zero order", "First order", "Second order"]], colw=[220, 500, 500, 500], size=28,
             header=1, pad=12, gap=0))
s.step("For a zero order reaction, the graph is a straight line going down. Each half-life is half as long "
       "as the one before, so t two equals one half of t one. "
       "For a first order reaction, the curve falls exponentially, and every half-life is the same length: "
       "t one equals t two. "
       "For a second order reaction, each half-life is twice as long as the one before: "
       "t two equals two t one.",
       Table([["[b][A] vs t graph[/b]", Pic(G.conc_vs_time(0), width=490), Pic(G.conc_vs_time(1), width=490),
               Pic(G.conc_vs_time(2), width=490)]], colw=[220, 500, 500, 500], size=26, header=0, pad=6,
             first_col_fill=(190, 194, 200), gap=-16))
s.step("Here, t one is the first half-life, from the initial concentration down to half of it, and t two is "
       "the second half-life, from one half down to one quarter of the initial concentration.",
       Card([T("[b]t₁[/b] = time from [A₀] to [A₀]/2      [b]t₂[/b] = time from [A₀]/2 to [A₀]/4", 30)],
            fill="tip", outline=(232, 190, 90), align="center", gap=24))
slides.append(s)

s = Slide("example", section=SEC13, label="EXAMPLE 1.7", title="Zero order: half-life and concentration")
s.step("Example one point seven. In a laboratory experiment, the photodecomposition of ammonia on a tungsten "
       "surface follows zero order kinetics, with a rate constant of {3.0 × 10⁻⁴ mol L⁻¹ s⁻¹|three point zero "
       "times ten to the negative four moles per litre per second} at 500 kelvin. The initial concentration of "
       "ammonia is {0.090 mol L⁻¹.|zero point zero nine zero moles per litre.}",
       T("In a laboratory experiment, the photodecomposition of ammonia (NH₃) on a tungsten surface follows "
         "[b]zero-order[/b] kinetics with a rate constant of [b]3.0 × 10⁻⁴ mol L⁻¹ s⁻¹[/b] at 500 K. "
         "The initial concentration of ammonia is [b]0.090 mol L⁻¹[/b].", 33, width=1640))
s.step("Calculate: a, the half-life of the reaction; b, the concentration of ammonia after 120 seconds; "
       "and c, the time required for the concentration of ammonia to fall to {0.010 mol L⁻¹.|zero point "
       "zero one zero moles per litre.}",
       T("Calculate:", 33, gap=20),
       Bullets(["The half-life of the reaction.", "The concentration of ammonia after 120 s.",
                "The time required for the concentration of ammonia to fall to 0.010 mol L⁻¹."], size=33,
               bullet="alpha", width=1600, dx=30, spacing=8))
s.step("First, list what we know: zero order, k equals {3.0 × 10⁻⁴,|three point zero times ten to the "
       "negative four,} and the initial concentration is 0.090. Since it is zero order, we use the zero order "
       "half-life formula and the zero order integrated rate law.",
       Card([T("Given:  [b]zero order[/b],   k = 3.0 × 10⁻⁴ mol L⁻¹ s⁻¹,   [NH₃]₀ = 0.090 mol L⁻¹", 31)],
            fill="tip", outline=(232, 190, 90), gap=30, align="center"))
slides.append(s)

s = Slide("example", section=SEC13, label="EXAMPLE 1.7", title="Answer",
          cols={"L": (130, 880), "R": (930, 1810)})
s.step("Part a: for a zero order reaction, the half-life equals the initial concentration over two k. "
       "That is 0.090 divided by two times {3.0 × 10⁻⁴,|three point zero times ten to the negative four,} "
       "which equals 150 seconds.",
       T("[b](a)[/b] For a zero-order reaction:", 31, col="L"),
       M(r"t_{\frac{1}{2}} = \frac{[NH_3]_0}{2k}", 44, col="L", dx=40),
       M(r"t_{\frac{1}{2}} = \frac{0.090}{2\,(3.0\times10^{-4})} = 150\ s", 44, col="L", dx=40, gap=6))
s.step("Part b: use the zero order integrated rate law: {[NH₃]₀|the initial concentration} minus "
       "{[NH₃]|the concentration} equals k t. Rearranging, the concentration equals the initial "
       "concentration minus k t.",
       T("[b](b)[/b]", 31, col="R"),
       M(r"[NH_3]_0 - [NH_3] = kt", 40, col="R", dx=30),
       M(r"[NH_3] = [NH_3]_0 - kt", 40, col="R", dx=30, gap=4))
s.step("Substitute: 0.09 minus {3.0 × 10⁻⁴|three point zero times ten to the negative four} times 120, "
       "which gives {0.054 mol L⁻¹.|zero point zero five four moles per litre.}",
       M(r"[NH_3] = 0.09 - (3.0\times10^{-4})(120)", 40, col="R", dx=30, gap=4),
       Card([M(r"[NH_3] = 0.054\ mol\,L^{-1}", 40)], fill=(232, 248, 236), outline=(80, 180, 110), col="R",
            dx=170, gap=4))
s.step("Part c: put the final concentration, 0.010, into the same equation: 0.010 equals 0.090 minus "
       "{3.0 × 10⁻⁴|three point zero times ten to the negative four} times t. "
       "So t equals 0.080 divided by {3.0 × 10⁻⁴,|three point zero times ten to the negative four,} "
       "which is about 267 seconds.",
       T("[b](c)[/b]", 31, col="L", gap=40),
       M(r"0.010 = 0.090 - (3.0\times10^{-4})\,t", 40, col="L", dx=40),
       M(r"t = \frac{0.080}{3.0\times10^{-4}} = 267\ s", 44, col="L", dx=40, gap=6))
slides.append(s)

s = Slide("example", section=SEC13, label="EXAMPLE 1.8", title="First order: half-life and time",
          cols={"L": (130, 900), "R": (960, 1810)})
s.step("Example one point eight. The thermal decomposition of hydrogen peroxide, two {H₂O₂|H two O two} "
       "gives two {H₂O|H two O} plus {O₂,|O two,} follows first order kinetics. At 298 kelvin, the rate "
       "constant is {1.2 × 10⁻³ s⁻¹.|one point two times ten to the negative three per second.}",
       T("The thermal decomposition of hydrogen peroxide,  [b]2H₂O₂(aq) → 2H₂O(l) + O₂(g)[/b],  follows "
         "[b]first-order[/b] kinetics. At 298 K, the rate constant is [b]1.2 × 10⁻³ s⁻¹[/b].", 32, width=1640,
         col="L"))
s.step("Part a: determine the half-life of the reaction. Part b: calculate the time needed for 95 percent "
       "of the hydrogen peroxide to decompose.",
       Bullets(["Determine the half-life of the reaction.",
                "Calculate the time needed for 95% of hydrogen peroxide to decompose."], size=30, bullet="alpha",
               width=1600, col="L", gap=6, spacing=2))
s.step("Part a: for a first order reaction, the half-life equals natural log of two over k. "
       "That is 0.693 divided by {1.2 × 10⁻³,|one point two times ten to the negative three,} "
       "which is 577.5 seconds.",
       answer_label(col="L", y=462),
       T("(a) Half-life for first order:", 30, col="L"),
       M(r"t_{\frac{1}{2}} = \frac{\ln 2}{k} = \frac{0.693}{1.2\times10^{-3}} = 577.5\ s", 40, col="L", dx=10))
s.step("Part b: if 95 percent decomposes, the fraction remaining is one minus 0.95, which is 0.05.",
       T("(b) Fraction remaining = 1 − 0.95 = [b]0.05[/b]", 30, col="R", y=512))
s.step("Use the first order integrated rate law: natural log of the initial concentration over the "
       "concentration equals k t. The ratio is one over 0.05, so natural log of one over 0.05 equals "
       "{1.2 × 10⁻³|one point two times ten to the negative three} times t.",
       M(r"\ln\frac{[H_2O_2]_0}{[H_2O_2]} = kt", 38, col="R", dx=20),
       M(r"\ln\frac{1}{0.05} = 1.2\times10^{-3}\,t", 38, col="R", dx=20, gap=2))
s.step("The natural log of twenty is 2.996, so t equals 2.996 divided by "
       "{1.2 × 10⁻³,|one point two times ten to the negative three,} which is 2497 seconds.",
       M(r"t = \frac{2.996}{1.2\times10^{-3}} = 2497\ s", 40, col="R", dx=20, gap=2))
slides.append(s)

s = Slide("practice", section=SEC13, label="PRACTICE 1.4", cols={"L": (120, 930), "R": (990, 1800)})
s.step("Practice one point four. These four questions combine the differential rate equation, half-life and "
       "the integrated rate equations. Pause the video and work through them.",
       T("[b]1.[/b] Reaction: H₂(g) + Cl₂(g) → 2HCl(g). If the rate of disappearance of Cl₂ is 2.5 × 10⁻⁴ "
         "mol L⁻¹ s⁻¹, what is the rate of formation of HCl?", 28, width=800, col="L"),
       T("[b]2.[/b] Reaction: 2SO₂(g) + O₂(g) → 2SO₃(g). If the rate of formation of SO₃ is 4.0 × 10⁻⁵ "
         "mol L⁻¹ s⁻¹, find the rate of disappearance of SO₂.", 28, width=800, col="L", gap=18),
       T("[b]3.[/b] Reaction: Z → 2P. This is a zero-order reaction with rate constant 1.8 × 10⁻³ "
         "mol L⁻¹ s⁻¹ and half-life 8.0 s.\n   (a) Sketch [Z] vs time.\n   (b) Find the initial concentration "
         "of Z.\n   (c) Find [Z] after 5 s.", 28, width=800, col="L", gap=18),
       T("[b]4.[/b] The reaction 2NO₂(g) → 2NO(g) + O₂(g) follows second-order kinetics with rate constant "
         "k = 1.5 × 10⁻² L mol⁻¹ s⁻¹ at 300 K. The initial concentration of NO₂ is 0.25 mol L⁻¹.\n"
         "Calculate:\n   (a) The half-life of the reaction.\n   (b) The time required for the concentration "
         "of NO₂ to decrease to 0.10 mol L⁻¹.", 28, width=800, col="R"), pause=2.5)
slides.append(s)

# ============================================================ 1.4
SEC14 = ("1.4", "Theory of Collisions")
s = Slide("section", section=SEC14)
s.step("Subtopic one point four: the Theory of Collisions. Here, we explain why reactions happen at the "
       "molecular level, and introduce activation energy and the transition state.")
slides.append(s)

s = Slide(section=SEC14, title="COLLISION THEORY", cols={"L": (100, 1080), "R": (1140, 1820)})
s.step("Collision theory is a theory to explain the rate of chemical reaction, based on two ideas.",
       definition("[b]Definition:[/b] Collision theory is a theory to explain the rate of chemical reaction "
                  "based on:", width=980, col="L"),
       Anim((680, 520), G.gas_box(680, 520), col="R", y=240))
s.step("First, molecules must collide in order to react.",
       T("i)   [r]Molecules[/r] must [r]collide[/r] to react.", 36, col="L", gap=20, dx=30))
s.step("Second, the collision involved must be an effective collision.",
       T("ii)  The collision involved is an [r]effective collision[/r].", 36, col="L", width=940, dx=30))
s.step("Only effective collisions will produce a chemical reaction. As you can see, particles collide all "
       "the time, but not every collision leads to a reaction.",
       Card([T("Only [b]effective collisions[/b] will produce a chemical reaction.", 34, width=860)],
            fill="tip", outline=(232, 190, 90), col="L", gap=30))
slides.append(s)

s = Slide(section=SEC14, title="EFFECTIVE COLLISION")
s.step("So, what is an effective collision? An effective collision is a collision that leads to the "
       "formation of product.",
       definition("[b]Definition:[/b] Effective collision is a collision that leads to [r]formation[/r] of "
                  "product."))
s.step("There are two requirements for an effective collision.",
       T("[b]Requirements for an effective collision:[/b]", 36, gap=30))
s.step("First, the colliding molecules must possess a certain minimum kinetic energy, called the activation "
       "energy, {Eₐ,|E a,} to initiate the chemical reaction.",
       Card([Row([T("[b][t]1[/t][/b]", 64), T("Colliding molecules must possess a certain [r][b]minimum[/b][/r] "
                                              "kinetic energy ([r][b]activation energy, Eₐ[/b][/r]) to initiate "
                                              "the chemical reaction.", 34, width=1500)], gap_x=40)],
            fill="white", outline=(150, 200, 225), width=1700, gap=10))
s.step("Second, the molecules must collide in the right orientation.",
       Card([Row([T("[b][t]2[/t][/b]", 64), T("Molecules must collide in the [r][b]right orientation[/b][/r].",
                                              34, width=1500)], gap_x=40)],
            fill="white", outline=(150, 200, 225), width=1700, gap=10))
slides.append(s)

s = Slide(section=SEC14, title="EFFECTIVE AND INEFFECTIVE COLLISIONS")
s.step("Let's watch this in action, using a simple reaction: A plus B C gives A B plus C.",
       T("Model reaction:  [b]A + B–C  →  A–B + C[/b]   (A must hit the B end of the molecule)", 32,
         align="center"))
s.step("In this first case, A hits the B end of the molecule, with enough energy. The old bond breaks, a new "
       "bond forms, and the product is made. This is an effective collision.",
       Anim((560, 360), G.collision_panel("effective", 560, 360), pos=(90, 330)))
s.step("In the second case, A has enough energy, but it hits the wrong end of the molecule. The orientation "
       "is wrong, so the particles simply bounce apart. No product is formed.",
       Anim((560, 360), G.collision_panel("orientation", 560, 360), pos=(680, 330)))
s.step("In the third case, the orientation is right, but A moves too slowly. Its kinetic energy is less "
       "than the activation energy, so again, the particles bounce apart without reacting.",
       Anim((560, 360), G.collision_panel("energy", 560, 360), pos=(1270, 330)))
s.step("So, a collision is effective only when both requirements are met: enough energy, and the right "
       "orientation.",
       T("Effective collision  =  energy ≥ Eₐ   [b]and[/b]   right orientation", 36, align="center", y=740,
         color="navy"))
slides.append(s)

s = Slide(section=SEC14, title="ACTIVATION ENERGY")
s.step("This brings us to activation energy. Activation energy, {Eₐ,|E a,} is the minimum energy required to "
       "initiate the chemical reaction, or the minimum energy required to convert reactants to products.",
       definition("[b]Definition:[/b] Activation energy ([b]Eₐ[/b]) is the [r]minimum energy[/r] required to "
                  "initiate the chemical reaction, or the minimum energy required to convert reactants to "
                  "products."))
s.step("You can think of it as an energy barrier, like a hill, between the reactants and the products. "
       "Colliding molecules with energy equal to or greater than {Eₐ|E a} can get over the barrier and react. "
       "Molecules with less energy than {Eₐ|E a} cannot.",
       Row([Card([T("[b][g]Energy ≥ Eₐ[/g][/b]", 40, width=640, center=True),
                  T("can overcome the energy barrier\n→ effective collision, products form", 30, width=640,
                    center=True)], width=720, center=True, fill=(232, 248, 236), outline=(80, 180, 110)),
            Card([T("[b][r]Energy < Eₐ[/r][/b]", 40, width=640, center=True),
                  T("cannot overcome the energy barrier\n→ molecules bounce apart, no reaction", 30, width=640,
                    center=True)], width=720, center=True, fill=(253, 236, 236), outline=(220, 120, 120))],
           gap_x=60, align="center", gap=50))
s.step("The size of this barrier is shown clearly on an energy profile diagram, which we will look at next.",
       pause=0.2)
slides.append(s)

s = Slide(section=SEC14, title="TRANSITION STATE THEORY", cols={"L": (100, 1000), "R": (1060, 1820)})
s.step("Transition state theory. The transition state is the configuration of atoms of the colliding species "
       "at the time of collision.",
       definition("[b]Definition:[/b] Transition state is the [r]configuration of atoms[/r] of the colliding "
                  "species at the time of collision.", width=900, size=31, col="L"))
s.step("An activated complex is formed at the transition state, where the transition state has the maximum "
       "potential energy, as shown in Figure one point two.",
       definition("[r]Activated complex[/r] is formed at transition state, where transition state has the "
                  "[b]maximum potential energy[/b].", width=900, size=31, col="L", gap=20),
       Pic(G.fig_1_2(), width=740, col="R", y=250, reveal="wipe"),
       T("[b]Figure 1.2[/b] Energy Profile Diagram", 26, col="R", dx=200))
s.step("Look at the diagram. The reactants start at one energy level. To become products, they must climb "
       "to the top of the curve, which is the transition state, where the activated complex forms. "
       "The height from the reactants to the top is the activation energy, {Eₐ.|E a.} "
       "The difference between the energy of the reactants and the products is the enthalpy change, delta H.",
       Bullets(["Top of the curve = [b]transition state[/b] (activated complex)",
                "Reactants → top = [r][b]Eₐ[/b][/r]",
                "Reactants → products = [b]ΔH[/b]"], size=29, width=880, col="L", gap=20, spacing=6))
slides.append(s)

s = Slide(section=SEC14, title="ENERGY PROFILE DIAGRAM", cols={"L": (100, 940), "R": (980, 1820)})
s.step("An energy profile diagram illustrates the energy levels of the reactants and products, as well as "
       "the energy barrier that reactant particles must overcome for the reaction to take place.",
       definition("An energy profile diagram illustrates the [r]energy levels[/r] of the reactants and products, "
                  "as well as the energy barrier that reactant particles must overcome for the reaction to "
                  "take place.", width=1720, size=32, col="L"))
s.step("Table one point two compares exothermic and endothermic reactions. In an exothermic reaction, "
       "the products are lower in energy than the reactants. The forward activation energy goes from the "
       "reactants up to the transition state, and the reverse activation energy goes from the products up to "
       "the transition state, which is a bigger climb.",
       T("[b]EXOTHERMIC REACTION[/b]", 32, col="L", y=392, align="center"),
       Pic(G.energy_profile("exo", "exo"), width=720, col="L", reveal="wipe", align="center", gap=-8))
s.step("In an endothermic reaction, the products are higher in energy than the reactants. Now the forward "
       "activation energy is the bigger climb, and the reverse activation energy is smaller.",
       T("[b]ENDOTHERMIC REACTION[/b]", 32, col="R", y=392, align="center"),
       Pic(G.energy_profile("endo", "endo"), width=720, col="R", reveal="wipe", align="center", gap=-8))
slides.append(s)

s = Slide(section=SEC14, title="EXOTHERMIC vs ENDOTHERMIC  (Table 1.2)", cols={"L": (100, 940), "R": (980, 1820)})
s.step("In an exothermic reaction, energy as heat is released, and the reactants have higher energy than "
       "the products.",
       Card([T("[b][r]EXOTHERMIC REACTION[/r][/b]", 34, width=760, center=True),
             Bullets(["In an exothermic reaction, energy as heat is [b]released[/b].",
                      "The reactants have higher energy than the products."], size=29, width=740)],
            width=840, fill="white", col="L"))
s.step("In an endothermic reaction, heat is absorbed from the surroundings, and the products have higher "
       "energy than the reactants.",
       Card([T("[b][bl]ENDOTHERMIC REACTION[/bl][/b]", 34, width=760, center=True),
             Bullets(["In an endothermic reaction, heat is [b]absorbed[/b] from surrounding.",
                      "The products have higher energy than the reactant."], size=29, width=740)],
            width=840, fill="white", col="R"))
s.step("For the exothermic reaction, the forward reaction is A plus B gives C plus D plus heat, and the reverse "
       "reaction is C plus D plus heat gives A plus B. So the reverse activation energy equals the forward "
       "activation energy plus the magnitude of delta H.",
       Card([T("Forward reaction:  A + B → C + D + heat", 29),
             T("Reverse reaction:  C + D + heat → A + B", 29),
             M(r"E_{a(reverse)} = E_{a(forward)} + |\Delta H|", 40)], width=840, fill="tip",
            outline=(232, 190, 90), col="L", gap=24, spacing=14))
s.step("For the endothermic reaction, the forward reaction is A plus B plus heat gives C plus D, and the "
       "reverse is C plus D gives A plus B plus heat. Here, the reverse activation energy equals the forward "
       "activation energy minus delta H.",
       Card([T("Forward reaction:  A + B + heat → C + D", 29),
             T("Reverse reaction:  C + D → A + B + heat", 29),
             M(r"E_{a(reverse)} = E_{a(forward)} - \Delta H", 40)], width=840, fill="tip",
            outline=(232, 190, 90), col="R", gap=24, spacing=14))
slides.append(s)

s = Slide("example", section=SEC14, label="EXAMPLE 1.9", title="Activation energy of the reverse reaction")
s.step("Example one point nine. For the reaction, A plus B gives C plus D, the enthalpy change for the forward "
       "reaction is positive 25 kilojoules per mole, and its activation energy is 95 kilojoules per mole.",
       eqn("A + B  →  C + D", 48, align="center"),
       T("The enthalpy change for the forward reaction is [b]+25 kJ/mol[/b], and its activation energy is "
         "[b]95 kJ/mol[/b].", 34, width=1640, gap=20))
s.step("Part a: draw the reaction energy profile for this reaction. Part b: determine the activation energy "
       "for the reverse reaction.",
       Bullets(["Draw the reaction energy profile for this reaction.",
                "Determine the activation energy for the reverse reaction."], size=34, bullet="alpha",
               width=1600, gap=20, dx=20))
s.step("The key clue: delta H is positive, so the products are higher in energy than the reactants. "
       "This is an endothermic reaction.",
       Card([T("ΔH = [b]+25 kJ/mol[/b] (positive)  ⟹  products higher than reactants  ⟹  "
               "[b][bl]endothermic[/bl][/b]", 32)], fill="tip", outline=(232, 190, 90), align="center", gap=40))
slides.append(s)

s = Slide("example", section=SEC14, label="EXAMPLE 1.9", title="Answer",
          cols={"L": (110, 1000), "R": (1060, 1810)})
s.step("Part a: draw the reactants low, and the products 25 kilojoules higher. The forward activation energy, "
       "95 kilojoules per mole, is measured from the reactants up to the transition state.",
       T("[b]a)[/b]", 32, col="L", y=250),
       Pic(G.energy_profile("endo", "ex19", values={"Eaf": "95 kJ mol⁻¹", "dH": "+25 kJ mol⁻¹"},
                            show_rev=True, size=(8.4, 5.6)), width=860, col="L", reveal="wipe", gap=-6))
s.step("Part b: for an endothermic reaction, the reverse activation energy equals the forward activation "
       "energy minus delta H.",
       T("[b]b)[/b]", 32, col="R", y=330),
       M(r"E_{a(reverse)} = E_{a(forward)} - \Delta H", 40, col="R", dx=10))
s.step("So, the reverse activation energy equals 95 minus 25, which is 70 kilojoules per mole. "
       "On the diagram, it is the height from the products up to the transition state.",
       M(r"E_{a(reverse)} = 95\ kJ\,mol^{-1} - 25\ kJ\,mol^{-1}", 38, col="R", dx=10, gap=10),
       Card([M(r"E_{a(reverse)} = 70\ kJ\,mol^{-1}", 42)], fill=(232, 248, 236), outline=(80, 180, 110),
            col="R", dx=60, gap=10))
slides.append(s)

s = Slide("practice", section=SEC14, label="PRACTICE 1.5", cols={"L": (120, 930), "R": (990, 1800)})
s.step("Practice one point five. Use what you have learned about energy profile diagrams to answer these "
       "three questions. Pause the video and try them.",
       T("[b]1.[/b] Draw a potential energy diagram for an exothermic reaction and label the following:\n"
         "   i) the potential energy of the reactants and products,\n   ii) the activation energy for both the "
         "forward and reverse reactions, and\n   iii) the heat of reaction.", 28, width=800, col="L"),
       T("[b]2.[/b] For the reaction X + Y → Z, the enthalpy change of the forward reaction is −45 kJ/mol, and "
         "the activation energy of the forward reaction is 70 kJ/mol.\n   a) Sketch the reaction profile of this "
         "reaction.\n   b) Calculate the activation energy of the reverse reaction.\n   c) State whether the "
         "reaction is exothermic or endothermic.", 28, width=800, col="R"),
       T("[b]3.[/b] For the reaction P + Q → R + S, the enthalpy change for the forward reaction is +30 kJ/mol, "
         "and the activation energy of the forward reaction is 75 kJ/mol.\n   a) Draw the energy profile for "
         "this reaction.\n   b) Calculate the activation energy for the reverse reaction.\n   c) Compare the "
         "potential energy of the reactants and products.", 28, width=800, col="L", gap=26), pause=2.5)
slides.append(s)

# ============================================================ SUMMARY
s = Slide(title="SUMMARY", cols={"L": (100, 940), "R": (980, 1820)})
summ = [
    ("1.1  Reaction Rate", ["Rate = change in concentration over time (M s⁻¹).",
                            "Reactant: Rate = −d[A]/dt     Product: Rate = +d[B]/dt"],
     "To summarise. In one point one, reaction rate is the change in concentration over time. Reactants take a "
     "negative sign, and products a positive sign."),
    ("1.2  Differential Rate Equation", ["Rate = −(1/a) d[A]/dt = −(1/b) d[B]/dt\n"
                                         "        = +(1/c) d[C]/dt = +(1/d) d[D]/dt",
                                         "Divide by coefficients: − for reactants, + for products."],
     "In one point two, the differential rate equation divides each rate of change by its stoichiometric "
     "coefficient."),
    ("1.3  Rate Law, Order & Half-Life", ["Rate = k[A]ᵐ[B]ⁿ; overall order = m + n (found experimentally).",
                                          "Integrated laws & t½:  zero [A₀]/2k,  first ln2/k,  second 1/k[A₀]"],
     "In one point three, the rate law is rate equals k, A to the m, B to the n. The orders are found by "
     "experiment, and each order has its own integrated rate law and half-life formula."),
    ("1.4  Theory of Collisions", ["Effective collision: energy ≥ Eₐ and right orientation.",
                                   "Exo: Eₐ(rev) = Eₐ(fwd) + |ΔH|    Endo: Eₐ(rev) = Eₐ(fwd) − ΔH"],
     "And in one point four, only effective collisions, with enough energy and the right orientation, produce "
     "a reaction. The energy profile diagram links the forward and reverse activation energies through delta H."),
]
for i, (h, items, spoken) in enumerate(summ):
    s.step(spoken, Card([T(f"[b][n]{h}[/n][/b]", 31, width=780), Bullets(items, size=25, width=770, spacing=6)],
                        width=840, col="L" if i % 2 == 0 else "R", y=250 if i < 2 else 540, min_h=250))
slides.append(s)

s = Slide("end")
s.step("That's the end of subtopics one point one to one point four. Remember to attempt all the practice "
       "questions in your module. Thank you for watching!",
       T("[b][n]Thank you for watching![/n][/b]", 80, kind="body", pos=(960, 360), align="center"),
       T("Chapter 1 · Reaction Kinetics · Subtopics 1.1 – 1.4", 40, color="teal", pos=(960, 500),
         align="center"),
       T("Attempt all the practice questions in your module.", 34, color="gray", pos=(960, 580), align="center"),
       pause=1.5)
slides.append(s)
