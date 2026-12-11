# Using Clear Cast Resin

URL: https://formlabs.com/global/support/Using-Clear-Cast-Resin/
Descripción SEO: Using Formlabs Clear Cast Resin, produce parts right away without tooling, soluble cores, or other complex wax formation techniques. Features like undercuts, channels, and thin walls that are difficult to pattern for wax injection are easy to 3D print.
Tipo: support
Consultado: 2026-12-03


> [Warning] **Notice:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

Investment casting is a foundry process for producing metal parts with intricate shapes that cannot be manufactured in other ways. Using Formlabs Clear Cast Resin, you can produce parts right away without tooling, soluble cores, or other complex wax formation techniques. Features like undercuts, channels, and thin walls that are difficult to pattern for wax injection are easy to 3D print.

Clear Cast is designed to work for larger molds, generally where the wall thicknesses are greater than ⅛ inch or 3 mm thick across the majority of the part. It requires latticing and drain holes to function properly, as a solid part is extremely likely to crack shells.

[IMG] https://formlabs-media.formlabs.com/filer_public/32/e9/32e97f3b-ba0e-4ffa-8f82-1ffb17c83652/clear-cast-resin.jpg (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/32/e9/32e97f3b-ba0e-4ffa-8f82-1ffb17c83652/clear-cast-resin.jpg (alt: alttext)

Clear Cast Resin prints at 50 and 100 microns.

### Required resources

> [Warning] **Tip:**
> 
> The custom link to Materialise Magics provides a discounted price.

> [Warning] **Notice:**
> 
> Read the [whitepaper](https://formlabs.com/global/white-papers/industrial-investment-casting-with-3d-printed-patterns-using-formlabs-clear-cast-resin/) for detailed instructions about the workflow.

### Design guidelines

When choosing a casting resin, take the casting properties of each material into consideration. For smaller parts or wire filigree, use Castable Wax Resin. For medium to heavy jewelry or small engineering components, use True Cast Resin. For larger investment casting, use Clear Cast Resin.

[IMG] https://formlabs-media.formlabs.com/filer_public/59/fd/59fde1ea-1f74-49f6-919a-4f165ea5770c/range-castable-wax-true-cast-clear-cast.png (alt: Suitability range for Formlabs castable resins)

[IMG] https://formlabs-media.formlabs.com/filer_public/59/fd/59fde1ea-1f74-49f6-919a-4f165ea5770c/range-castable-wax-true-cast-clear-cast.png (alt: Suitability range for Formlabs castable resins)

Sacrificial patterns for industrial investment casting must be strong enough to withstand the pressure of being dipped in ceramic slurry while also being thin enough to burn away. Thin walls prevent cracking caused by thermal expansion during burnout. Software solutions are available that hollow the part and build inner lattice scaffolding to strengthen the part. The lattice supports the exterior of the part, prevents warping, and enables printing with thin walls. The sprue can also be 3D printed as part of the pattern. Since the lattice is required to create quality castings, it is recommended not to go below ⅛ inch or 3 mm for the majority of the part.

After designing the part with your CAD software, import the CAD file into the lattice module and determine the settings for the outer shell, the lattice structure, and drain holes. Thinner walls improve casting success, but they increase the risk of print failures and may weaken parts.

**Print feature recommendations**

|  | Wall Thickness | Lattice Diameter | Lattice Distance |
| --- | --- | --- | --- |
| Highly Conservative | 1 mm | 1 mm | 3 mm |
| Conservative | 1 mm | 0.50 mm | 3 mm |
| Common | 0.75 mm | 0.75 mm | 3 mm |
| Recommended | 0.5 mm | 1 mm | 3 mm |
| Detail Size | 0.5 mm (standard) |  |  |
| Hole Size | 2 mm (minimum, increase as needed) |  |  |

[IMG] https://formlabs-media.formlabs.com/filer_public/b0/85/b085d16f-d6a9-4917-98a1-91f6f2e4af49/investment-casting-lattice.jpg (alt: 3D model of a part designed for casting showing the internal lattice structure)

[IMG] https://formlabs-media.formlabs.com/filer_public/b0/85/b085d16f-d6a9-4917-98a1-91f6f2e4af49/investment-casting-lattice.jpg (alt: 3D model of a part designed for casting showing the internal lattice structure)

**Large, thick-walled parts**
For larger parts that are intended to have thicker walls, you can hollow the walls as well for printing. For example, you could print a large statue with walls that are 5 mm thick in total, provided that you hollow and lattice the walls themselves with your latticing software.

### Drain holes

Drain holes reduce the risk of print failures caused by cupping and allow liquid resin to drain out of the part. 

- Keep the planned orientation of the part in mind when designing drain holes.

- Place holes near the extremes of parts, or along the edges to allow IPA and liquid resin to drain completely.

- Place holes at the top and bottom of the planned part orientation.

- Place holes on surfaces that will be machined or cut to simplify post-processing. 

- Create straight holes (r1 = r2) or only slightly chamfered holes (r1 > r2). 

- Place holes in the location where the sprue will be attached to allow for good airflow during burnout.

Latticed parts can result in large file sizes, which slow down the print preparation and support generation process. Convert your exported files to 3MF to reduce the file size.

### Printing with Clear Cast Resin

> [Warning] **Notice:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

[Install](/global/support/Install-PreForm-Software/) or [update](/global/support/How-do-I-update-PreForm/) PreForm, then set up the next print job.
To prepare a model for printing in PreForm:

- [Open a model.](/global/support/Opening-a-model-in-PreForm/)
- [Select the resin](/global/support/Selecting-a-material-in-PreForm/), resin version, and the desired [layer thickness](/global/support/Adjusting-layer-thickness/).
- Follow [Formlabs best practices for orienting parts](/global/support/Model-Orientation/). Orient the model 30-45 degrees relative to the build platform.
- [Generate supports.](https://support.formlabs.com/s/article/What-Supports-Do)
- Add a full raft, using 0.75 support density and 0.30 mm touchpoints or smaller. Avoid placing support touchpoints on critical surfaces.

- Formlabs recommends turning off internal supports on latticed parts, as they may interfere with the lattice structure.

- Due to their geometry, casting patterns frequently trigger PreForm warnings about being undersupported or having cups. Support minima on the skin of the part to minimize these warnings as much as possible.

- You may wish to generate supports for a non-latticed pattern and match the supports on the latticed version to that.

- [Send the print job to the printer.](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/)

### Finishing

The Form Wash and other washing systems agitate the solvent bath and remove parts from the bath after a set time. [Wash parts according to the support article for your device](https://support.formlabs.com/s/topic/0TO1Y000000IvrWWAS/finishing). Pay particular attention to information that affects mechanical properties or biocompatibility requirements.

After an initial wash, dry parts and clear the lattice structure using compressed air. Wash the part again and thoroughly clear it with compressed air, taking care to clear out as much IPA and resin as possible from the interior. Allowing IPA and resin to sit in the part may cause the shell to become floppy, making it unsuitable for casting.

### Post-curing requirements

Clear Cast Resin requires post-curing to reach its optimal mechanical properties. Follow [Formlabs best practices](/global/support/Best-practices-for-post-curing-prints/#specific-geometries) when deciding whether to remove supports before or after post-curing. [Refer to the support article for your device](https://support.formlabs.com/s/topic/0TO1Y000000IvrWWAS/finishing) for post-curing recommendations.

Follow the instructions in the support articles [Removing support marks](/global/support/Removing-Support-Marks/) and [Advanced support removal techniques](/global/support/Advanced-Support-Removal-Techniques/) to post-process printed parts.

### Preparing the pattern

> [Warning] **Notice:**
> 
> Read the [whitepaper](https://formlabs.com/global/white-papers/industrial-investment-casting-with-3d-printed-patterns-using-formlabs-clear-cast-resin/) for detailed instructions about the workflow.

**Patching drain holes**
There are three main ways to patch drain holes:

- Wax: This is typically the easiest method but is sometimes prone to pinhole failures. This can also simply be done as attaching the drain holes to vents or gating that is otherwise necessary.

- Resin: Formlabs recommends placing a small amount of resin over the hole and using a UV pen to cure it. This typically creates solid coverings that are functionally the same as the rest of the part.

- Part design: You may wish to generate the hole patches as their own parts, print them, and then attach these to the parts, though this is typically unnecessary for parts without extremely large holes.

[IMG] https://formlabs-media.formlabs.com/filer_public/41/5e/415effb1-c588-4e82-b1d0-9918c7910756/clear-cast-resin-patching-drain-holes.gif (alt: Patching a drain hole with Clear Cast Resin)

[IMG] https://formlabs-media.formlabs.com/filer_public/41/5e/415effb1-c588-4e82-b1d0-9918c7910756/clear-cast-resin-patching-drain-holes.gif (alt: Patching a drain hole with Clear Cast Resin)

Check the fit of the holes by forcing compressed air into the last hole and looking for leaks.

**Bonding multiple pieces**
You have similar options for bonding multiple pieces together before casting if your design exceeds the build volume of your printer:

- Wax
- Resin: Apply liquid Clear Cast Resin to the seam and cure with a UV pen or gun. As with drain holes, this creates a solid connection that is functionally the same as the rest of the part.
- Casting-specific adhesives
**Burnout**
Follow your usual process for pattern assembly, shell creation, and burnout. For burnout, Formlabs recommends flash firing at a temperature of 1300–1650 °F (700–900 °C) for two hours. Do not use an autoclave to dewax parts as this can cause parts to expand, warp, and buckle, and will often crack shells. Check for any cracking or flashing in the shell after the burnout and blow out any remaining ash from the mold.

[IMG] https://formlabs-media.formlabs.com/filer_public/d8/c7/d8c70067-44df-4d4e-a391-6324a6ba1899/foundry-casting.jpg (alt: Foundry casting)

[IMG] https://formlabs-media.formlabs.com/filer_public/d8/c7/d8c70067-44df-4d4e-a391-6324a6ba1899/foundry-casting.jpg (alt: Foundry casting)

Follow your usual process for casting and finishing.
