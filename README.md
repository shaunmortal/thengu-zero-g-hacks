<h1 align="center">THENGU</h1>
<p align="center"><b>A fully 3D-printed climbing collar that grips harder the heavier the load.</b><br>
Zero-G Hacks 2026 · theme: <b>Defying Gravity</b> · <i>Thengu</i> (തെങ്ങ്) is Malayalam for the coconut palm</p>
<p align="center"><img src="images/india_flag.png" height="28" alt="Flag of India">&nbsp; <b>Made in India 🇮🇳</b>, for the coconut climbers of Kerala</p>

<p align="center"><img alt="Made in: India" src="https://img.shields.io/badge/made%20in-India-FF9933?style=for-the-badge&labelColor=138808"> <img alt="3D printed: 100%" src="https://img.shields.io/badge/3D%20printed-100%25-f0861a?style=for-the-badge"> <img alt="screws glue tape: 0" src="https://img.shields.io/badge/screws%20glue%20tape-0-222222?style=for-the-badge"> <img alt="supports: none" src="https://img.shields.io/badge/supports-none-2e7d32?style=for-the-badge"> <img alt="CAD: CadQuery 2.8" src="https://img.shields.io/badge/CAD-CadQuery%202.8-1565c0?style=for-the-badge"> <img alt="slicer: PrusaSlicer 2.9.7" src="https://img.shields.io/badge/slicer-PrusaSlicer%202.9.7-fa6831?style=for-the-badge"> <img alt="FEA: gmsh + scikit-fem" src="https://img.shields.io/badge/FEA-gmsh%20%2B%20scikit--fem-6a1b9a?style=for-the-badge"></p>

<p align="center"><img src="images/00_demo.gif" width="88%" alt="THENGU demo: lock, climb and pawl catch"><br><sub><b>Demo: unloaded it slides, loaded it locks, and if friction fails the printed pawl catches it</b></sub></p>

<p align="center"><img src="images/00_annotated.png" width="88%" alt="What every part of THENGU does"><br><sub><b>What every part does (callouts placed by projecting the real CAD points through the render camera)</b></sub></p>

<table>
<tr>
<td width="50%" align="center"><img src="images/15_lock_animation.gif" width="100%"><br><sub><b>Hang a load: the collar tips 5° and two edges bite. Locked.</b></sub></td>
<td width="50%" align="center"><img src="images/16_pawl_catch_animation.gif" width="100%"><br><sub><b>Friction fails (wet bark)? The printed pawl lands on the next leaf scar.</b></sub></td>
</tr>
</table>

<p align="center"><a href="https://youtu.be/_XuIQaErB4I"><img src="images/00_youtube_thumbnail.png" width="70%" alt="Watch the THENGU demo on YouTube"></a><br><sub><b>▶ Click to watch the 28 s demo on YouTube</b></sub></p>

<p align="center"><img src="images/00_at_a_glance.png" width="100%" alt="THENGU at a glance"></p>

### Rotate it in 3D (GitHub renders STL in the browser)
[Collar half A (arm)](out/collar_A.stl) · [Collar half B (fall-arrest pawl)](out/collar_B.stl) · [Load hook](out/load_hook.stl) · [Foot stirrup](out/foot_stirrup.stl) · [Hand grip](out/hand_grip.stl) · [Demo trunk](out/trunk.stl)

### At a glance

| | |
|---|---|
| 🔒 **Load-independent lock** | locks whenever **e ≥ h / 2μ**: here it needs only μ ≥ 0.10 (2× margin on PLA) |
| 🪂 **Fall-arrest backup** | printed flexure pawl, arrests **~100 N** (5× the design load) |
| 🧮 **Verified** | every number asserted in `model.py`; FEA safety factor **7**; tolerance study across pipe sizes |
| 🖨️ **Print** | collars **59 g · 4.2 h · zero supports** (PrusaSlicer 2.9.7, PLA, 0.2 mm) |
| 📏 **Sizes** | one parameter → standard **40 / 50 / 63 / 75 mm** PVC pipe, all re-checked |
| 🧗 **Kit** | 2 collars + foot stirrup + hand grip + load hook, tool-free T-bar slot |

**▶ [Watch the 28 s demo on YouTube](https://youtu.be/_XuIQaErB4I)** · **[STEP / STL files](out/)** · **[PrusaSlicer project (.3mf)](slicer/THENGU_plate2_collars.3mf)** · **[How it locks](#how-it-works-the-load-cancels-out)** · **[FEA](#structural-check-fea)**

### Gallery

<table>
<tr>
<td width="50%" align="center"><img src="images/12_pvc_pipe_use.png" width="100%"><br><sub><b>Useful today: on a standard 50 mm PVC pipe, holding a 1 L bottle</b></sub></td>
<td width="50%" align="center"><img src="images/13_climbing_kit.png" width="100%"><br><sub><b>Climbing kit: hand grip on the upper collar, foot stirrup on the lower</b></sub></td>
</tr>
<tr>
<td width="50%" align="center"><img src="images/14_kit_flatlay.png" width="100%"><br><sub><b>Everything in the kit, laid out as printed</b></sub></td>
<td width="50%" align="center"><img src="images/08_concept_palm.png" width="100%"><br><sub><b>Concept: on a palm trunk with a coconut bunch</b></sub></td>
</tr>
<tr>
<td width="50%" align="center"><img src="images/11_pawl_closeup.png" width="100%"><br><sub><b>Fall-arrest pawl: slit, flexure tongue, release tab</b></sub></td>
<td width="50%" align="center"><img src="images/05_closeup_bite_edge.png" width="100%"><br><sub><b>Dovetail seam and 0.2 mm layer lines</b></sub></td>
</tr>
<tr>
<td width="50%" align="center"><img src="images/03_exploded.png" width="100%"><br><sub><b>Exploded: half A (arm), half B (pawl), load hook</b></sub></td>
<td width="50%" align="center"><img src="images/04_bottom_dovetails.png" width="100%"><br><sub><b>Underside: dovetail sockets open downward</b></sub></td>
</tr>
</table>

---

> *Thengu* (തെങ്ങ്) is Malayalam for the coconut palm.

![Concept: THENGU on a palm trunk with a coconut bunch](images/08_concept_palm.png)
*Concept render on a bark-textured trunk. The printed demo uses a smooth PLA pole.*

## Inspiration
Coconuts in Kerala have to be harvested roughly every 45 days, and the state needs at least 50,000 climbers to do it. Climbers are in short supply. Those who climb do it barefoot, and the job is dangerous: in a 2012 study of 240 climbers, eight had fallen, and four of those falls were fatal or left the climber severely disabled. Steel climbing devices exist (an award-winning one was invented by a Kerala farmer), but they are heavy, welded, and need nuts and bolts.

We asked a simple question: **can the gripping part be printed in one go, with no hardware at all, and still be safe because of physics rather than clamping force?** This entry answers that at model scale: a 1:6 palm demo plus a version that works today on standard 50 mm pipe. It is not a finished climbing device.

## What it does
THENGU is a two-piece printed collar that wraps around a trunk.
- **Unloaded and level:** it slides up freely, with 0.8 mm clearance on every side.
- **Loaded:** the weight on its 80 mm arm tips it **5°**. Its bottom inner edge on the load side and its top inner edge on the far side bite into the trunk. **The heavier the load, the harder they bite.**
- **Climbing:** two collars inchworm up the trunk. Unload one, slide it up, load it, then repeat with the other. This is how a climber's hands and feet would use it.
- **Backup if friction ever fails:** a printed ratchet pawl inside each collar clicks over the trunk's leaf scars as you climb. If the collar ever slips (wet bark, oil), the pawl lands on the next scar and stops it. That gives a second, independent load path.

The demo model is 1:6 scale: a 50 mm "trunk" with sawtooth leaf-scar rings, two collars, a load hook, a foot stirrup, a hand grip, and a 1 kg test weight (in the renders it stands in for a coconut bunch).

**Useful today at this size.** 50 mm is a standard outside diameter for PVC pipe (ISO/IS 4985 metric series), and it's close to the size of bamboo poles and garden or tent posts. So the printed collar works now as a no-drill hanger: clip it on anywhere along a pipe or pole and hang a lantern, a plant pot or a bag at any height. Move it by lifting the arm. The full-size palm version is the same design scaled up, because the lock condition below depends only on the ratio e/h, not on size.

![THENGU on a 50 mm PVC pipe holding a 1 L water bottle](images/12_pvc_pipe_use.png)
*The same printed collar on a standard 50 mm PVC pipe, holding a 1 L water bottle (10 N, half the design load).*

**One design, four pipe sizes.** The pole diameter is a single parameter (`THENGU_POLE_D`). `sizes.py` rebuilds the collar for each standard PVC OD and re-runs every check in `model.py`: the lock condition, jam angle, fits, and the pawl's strain, engagement and arrest load. STEP and STL files for every size are in `out/sizes/`.

| pipe OD | arm reach e | min μ to lock | jam tilt | pawl strain | pawl arrest | collar mass |
|---|---|---|---|---|---|---|
| 40 mm | 75.0 mm | 0.107 | 5.1° | 1.01% | 100 N | 42.9 g |
| 50 mm | 80.0 mm | 0.100 | 5.0° | 1.00% | 100 N | 47.1 g |
| 63 mm | 86.5 mm | 0.092 | 4.9° | 1.02% | 101 N | 52.6 g |
| 75 mm | 92.5 mm | 0.086 | 4.8° | 0.96% | 98 N | 57.8 g |

## The THENGU climbing kit
![Climbing set-up: hand grip on the upper collar, foot stirrup on the lower](images/13_climbing_kit.png)
![Everything in the kit, laid out as printed](images/14_kit_flatlay.png)

Real coconut-climbing aids use one loop for the feet and one for the hands, so THENGU ships as a kit. **This kit is a 1:6 demonstration of the climbing method, not a person-rated device.** A human-scale version would need full-size parts, a tougher material (PETG or nylon), and sandbag testing before anyone climbs on it. At pipe scale (40–75 mm) the hook, grip and stirrup are useful as they are. Every accessory uses the same T-bar-and-slot interface as the load hook, so they swap without tools.

| part | qty | what it does | check (at 20 N) |
|---|---|---|---|
| collar half A (arm) + half B (pawl) | 2 sets | the friction lock + fall-arrest pawl | lock needs μ ≥ 0.10; FEA SF 7 |
| foot stirrup | 1 | hangs from the lower collar; ridged tread | tread bar 3.8 MPa |
| hand grip | 1 | D-handle on the upper collar | grip bar 7.0 MPa |
| load hook | 1 | hang anything (bottle, lantern, bunch) | shaft 4 × 4 mm in a 6.5 mm slot |

**Climbing:** stand in the stirrup (that loads and locks the lower collar), slide the upper collar up by its grip, hang on the grip (that locks it), then lift your feet, which frees the lower collar so it can be slid up. Repeat. The pawls click over every leaf scar on the way.

## How it works: the load cancels out
![How it locks](images/02_how_it_locks.png)

When the collar jams, the trunk pushes on it at two diagonal edges, each with force **N**:
- Moments about the collar centre: **F · e = N · h** (e = arm reach, h = collar height)
- Friction at both edges can hold it if **2μN ≥ F**
- Combining the two: **e ≥ h / (2μ)**. **F has disappeared.** Friction never runs out as the load grows; only the plastic's strength does. On this 1:6 PLA model, FEA puts first yield at about 140 N (14 kg), seven times the 20 N design load.

| | value |
|---|---|
| Collar height h | 16 mm |
| Arm reach e | 80 mm |
| Friction μ needed to lock | **0.10** (we design for a conservative μ = 0.2) |
| Safety factor on friction at μ = 0.2 | **2.0×** |
| Jam tilt (from the 0.8 mm clearance) | 5.0° |
| Edge contact force at 20 N load | 100 N |
| Arm bending stress at 20 N | 2.2 MPa (printed PLA: tens of MPa) |

Every number above is computed and asserted by `model.py`. If a design change breaks the lock condition, the build fails.

Two consequences matter for real use:
- **The lock is scale-free.** It depends only on e/h (here 5:1). A 300 mm palm version locks the same way with h = 96 mm and e = 480 mm.
- **Pipe tolerance doesn't break it.** The lock condition doesn't contain the clearance at all. Pipe size and print error only change how far the collar tips before it bites. `model.py` checks this:

| pipe OD | jam tilt with bore print error of ±0.2 mm |
|---|---|
| 49.4 mm | 5.6–7.7° |
| 50.0 mm (nominal) | 3.9–6.1° |
| 50.6 mm | 2.0–4.5° |

It locks in every case. The minimum friction it needs stays at 0.10.

## Fall-arrest backup: a printed ratchet pawl
![How the pawl works](images/10_pawl_how.png)
![Pawl close-up: slit, flexure tongue and release tab](images/11_pawl_closeup.png)

Friction locks are only as good as the friction. Real coconut-climber accidents are slips, so THENGU carries a second, independent load path, printed in place with no springs or pins:
- **Flexure tongue.** A 1.2 mm strip of half B's bore wall, three extrusion lines thick, is cut free by two 0.8 mm vertical slits and acts as a cantilever spring 18 mm long. The slits run the full height, so there are no bridges, and the hoop keeps a 5 mm outer wall: at 20 N the ring tension there is about 50 N on 80 mm², roughly 0.6 MPa.
- **Tooth.** At the free end, a tooth sticks 1.8 mm into the bore. Its underside is flat and its top is a 45° ramp.
- **Sawtooth leaf scars.** The trunk's scars have a flat, upward-facing ledge and a 45° flank. Both print without supports when the trunk prints upright.
- **Climbing:** each 45° flank cams the tooth outward and the tongue flexes, so you hear a click.
- **Slipping:** the flat tooth lands on the flat ledge and the collar stops.
- **Release tab.** A tab rises 6 mm above the collar. Pull it outward to lift the tooth and climb down.

| pawl check (in `model.py`) | value |
|---|---|
| spring rate / preload on the pole | 3.6 N/mm / 3.6 N (≈0.7 N extra drag when climbing) |
| tooth seated in a ledge | 1.0 mm (the ledge is 1.2 mm deep) |
| worst-case flexure strain (collar pushed fully toward the pawl) | 1.0% (PLA yields at about 2%) |
| arrest load before the tongue yields | **~100 N, 5× the design load** |

## Structural check: FEA
![FEA stress map](images/09_fea_stress.png)

We ran a linear-elastic finite-element model of collar half A in gmsh and scikit-fem, using quadratic tetrahedra and two mesh sizes so the results could be compared.
- **Supports:** the dovetail socket faces are fixed (half B holds A there), and the bite edge can't move radially or vertically.
- **Load:** 20 N goes down through the hook slot.
- **Material:** printed PLA, E = 3 GPa, ν = 0.35.

| result | value |
|---|---|
| Bulk stress (99.5th percentile) | **2.1 MPa**, which matches the 2.2 MPa hand calculation for the arm |
| Peak stress away from the supports | 5.0 (at the R3 arm-to-ring fillet; the finer mesh changes it by 11%) MPa |
| Hook-slot deflection | 146 µm (the same on both meshes) |
| Safety factor against 35 MPa (printed PLA, conservative) | **7×**, which puts first yield at roughly 140 N on the 1:6 model |

The first FEA run also caught a real defect: the arm's outline met the ring in a thin sliver that couldn't take a fillet, which left a sharp inside corner with a stress spike there. We moved the arm profile so it starts inside the ring wall, which made the junction one clean R3 fillet, then re-ran everything.

## How we built it
- **Code-CAD (CadQuery 2.8).** The whole model is parametric (`model.py`). Changing h, e or the clearance re-runs the physics checks: lock condition, jam angle, interference between parts, and solid validity.
- **Design for additive manufacturing:**
  - **Split collar with dovetails.** A real trunk has no "top" to slide a ring over, so the collar comes in two halves. Half B slides **up** into half A's dovetail sockets. The sockets are closed at the top by a 2 mm stop. Under load, friction pushes B *up*, so the load drives the joint into its stop instead of pulling it apart.
  - **0.25 mm sliding clearance** on the dovetails, and **0.15 mm crush ribs** so B doesn't drop out when the collar is unloaded.
  - **Sharp edges only where they should bite.** The two inner edges that must *not* grip get 1 mm lead-in chamfers. The edges that bite stay sharp, and half A's bite edge is the first layer, kept sharp with 0.2 mm elephant-foot compensation.
  - **Open hook slot.** The printed hook slides in from the side, so no pin is needed.
  - **Tapered, filleted arm** (R3 on every outline corner). It reads as one smooth part and has no stress-raising inside corners where it meets the ring.
  - **Trunk** has a flared base and irregular, slightly tilted leaf-scar rings, like a real palm. Each scar is a sawtooth (an upward-facing ledge for the pawl plus a 45° flank), so the upright trunk prints without supports.

![Close-up: dovetail seam and 0.2 mm layer lines](images/05_closeup_bite_edge.png)
![Exploded](images/03_exploded.png)
![Dovetail seams from below](images/04_bottom_dovetails.png)
![CAD timeline](images/07_cad_timeline.png)

## Slicer readiness (PrusaSlicer 2.9.7)
![Real PrusaSlicer 2.9.7 screenshot: collars sliced, 59.45 g, 4h14m, no supports](images/06b_prusaslicer_screenshot.png)
*Real PrusaSlicer 2.9.7 screenshot of `slicer/THENGU_plate2_collars.3mf`: 0.2 mm PLA, 20% infill, supports: none, 59.45 g, 4 h 14 min.*

![Slicer proof: toolpaths and settings](images/06_slicer_proof.png)

| Plate | contents | filament | time |
|---|---|---|---|
| 2 (the product) | 2 collars (A + B each) | **59 g PLA** | **~4.2 h** |
| 1 (stand + kit) | demo trunk, load hook, foot stirrup, hand grip | 205 g PLA | ~13.3 h |

Settings: 0.2 mm layers, 4 perimeters (Arachne), 5 top and 4 bottom layers, 20% gyroid, **no supports**, no brim, 215 °C / 60 °C.
- **Collars print flat.** The hoop load runs along the layers (the strong direction), and the bite edge is the crisp first layer.
- **Dovetail sockets** open downward, with a short bridged stop on top.

The `.3mf` project files include the full print settings.

## Challenges
- **Getting the jam geometry exactly right.** Too little clearance and the collar never slides. Too much and it has to tip so far before biting that it feels sloppy. The model checks that the level collar clears the trunk (apart from the deliberately preloaded pawl tooth), that at 5.0° it just touches, and that 1° more would dig in.
- **Making a two-piece collar whose joint gets *tighter* under load**, rather than one that relies on a pin.
- **Where to put a spring in a part that must be rigid.** Half B bites the trunk at its far side (180°), so a flexible tongue there would soften the lock. The pawl therefore runs from −100° to −139°, well clear of the bite zone. It is cut free by full-height slits so it prints with no bridges or supports, and it is three extrusion lines thick so the slicer fills it solid.
- **Letting the FEA argue back.** The first FEA run showed a stress spike at a sliver where the arm met the ring. We changed the geometry rather than the mesh, and the spike went away.

## Honest limitations
- **Nothing has been printed or load-tested.** We don't own a printer. Friction is assumed to be μ = 0.2, and the design still locks down to μ = 0.10.
- **The palm demo is 1:6 scale.** Real palms are 25–40 cm across with rough, varying bark. A full-size version would need collars sized per tree, or an adjustable band, and probably replaceable bite inserts. At pipe scale (40–75 mm) the parts work as they are.
- **The bite edges see about 100 N of line contact at 20 N load**, so PLA will wear there over time. PETG or replaceable inserts would last longer.
- **The pawl adds a little drag (about 0.7 N) when climbing, and it has to be released to climb down.** The tooth's flat underside is a 1.8 mm overhang, which prints fine at this size but may sag slightly.

## What's next
- Print it and measure the real slip threshold against the 0.10 prediction.
- A full-size, tree-adjustable version with a printed TPU tread on the bite edges.
- A foot-stirrup and seat version, so a climber can rest hands-free.

## Files
| path | what |
|---|---|
| `out/collar_A.step/.stl`, `out/collar_B.step/.stl` | the product: collar halves |
| `out/trunk.step/.stl`, `out/load_hook.step/.stl` | demo stand and hook |
| `out/foot_stirrup.step/.stl`, `out/hand_grip.step/.stl` | climbing-kit accessories |
| `out/THENGU_assembly.step` | assembled model, collars at the jam angle |
| `slicer/THENGU_plate2_collars.3mf`, `slicer/THENGU_plate1_trunk_hook.3mf` | PrusaSlicer projects with settings |
| `video/THENGU_demo.mp4` ([YouTube](https://youtu.be/_XuIQaErB4I)) | ~28 s walkthrough: lock, climb, pawl slip-and-catch, kit and real-world use |
| `model.py` | parametric CAD + physics checks (`python model.py`) |
| `fea.py` | FEA of collar half A (gmsh + scikit-fem), two mesh sizes |
| `sizes.py`, `out/sizes/` | size family for 40/50/63/75 mm pipe, every size re-checked |
| `build_all.sh` | rebuilds everything: checks, CAD, slicing, FEA, renders, video |
| `blender/`, `render.py`, `diagram.py`, `anim.py`, `slicer/` | photoreal renders, diagram, video, slicing scripts |

**Built with:** CadQuery, Python, PrusaSlicer, Blender (Cycles/EEVEE), gmsh, scikit-fem, matplotlib, ffmpeg

**Sources:** [Down To Earth: Climbers on call](https://www.downtoearth.org.in/environment/climbers-on-call-39588) · [Health of coconut tree climbers of rural southern India (JCDR, 2012)](https://www.jcdr.net/articles/PDF/1829/13%20-%203430.(A).pdf) · [NIF: Coconut Tree Climber](https://nif.org.in/upload/innovation_catalog_pdf/Coconut%20Tree%20Climber.pdf) · [NPR: Kerala needs coconut pickers](https://www.npr.org/transcripts/678136536)

## Rebuild everything yourself

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python model.py        # parametric CAD + every engineering check (asserts) + STEP/STL export
.venv/bin/python sizes.py        # 40/50/63/75 mm variants, all re-checked
.venv/bin/python fea.py          # FEA of collar half A (two mesh sizes)
bash build_all.sh                # slicing, Blender renders, CAD timeline, video (needs PrusaSlicer + Blender)
```
