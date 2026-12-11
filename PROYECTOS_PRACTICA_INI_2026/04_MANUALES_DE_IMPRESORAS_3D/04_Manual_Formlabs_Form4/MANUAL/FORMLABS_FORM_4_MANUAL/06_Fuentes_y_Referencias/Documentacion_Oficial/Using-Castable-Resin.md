# Using Castable Resin

URL: https://formlabs.com/global/support/Using-Castable-Resin/
Descripción SEO: Developed specifically with investment casting in mind, Castable Resin burns out cleanly with no ash or residue.
Tipo: support
Consultado: 2026-12-03


> [Warning] **Notice:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

Use Formlabs Castable Resin to produce detailed fine jewelry through the investment casting process. Developed specifically with investment casting in mind, Castable Resin burns out cleanly with no ash or residue.

> [Warning] **Notice:**
> 
> Avoid storing this material for longer than one month in a standard resin tank or two months in a Resin Tank LT to prevent resin leaks and subsequent damage.

Castable Resin is an acrylate photopolymer, which requires a different process from a traditional wax schedule. Instead of melting at low temperatures, Castable Resin transitions to a gas. The recommended burnout schedule is designed and tested to allow Castable Resin to transition into a gas gradually. The slow transition reduces the possibility of the investment cracking due to rapid expansion of the printed part.
Some customers have reported success in casting Formlabs Clear Resin. More advanced casting houses familiar with successfully casting photopolymers may want to try this material, which offers high detail, good surface finish, and a faster cure cycle.

### Required resources

> [Warning] **Made by Formlabs:**
> 
> - [Compatible Formlabs SLA printer](/global/support/Checking-a-printer-s-model-type/) with [up-to-date firmware](/global/support/Firmware-Release-Notes/)
> 
> - PreForm software ([most recent version](https://formlabs.com/global/software/#preform))
> 
> - [Compatible resin tank](/global/support/Choosing-the-Right-Material/)
> 
> - Build platform
> 
> - Castable Resin
> 
> - [Form Wash](https://support.formlabs.com/s/article/Form-Wash-System-Overview) or [Finish Kit](/global/support/Form-2-Finish-Kit-Setup/)
> 
> - [Form Cure](/global/support/Form-Cure-Overview-and-Set-Up/)

> [Warning] **Made by third parties:**
> 
> - R&R Plasticast with BANDUST investment – [Find a dealer](https://www.ransom-randolph.com/distributors)
> 
> - Furnace, vacuum investment machine, and casting system, such as Indutherm MC-series
> 
> - Alternative curing solutions: NextDent LC Curing Lightbox or Gesswein UV Curing Chamber

> [Warning] **Note:**
> 
> To learn more about the performance or specific material properties of Castable Resin, please refer to the [ Safety Data Sheet (SDS)](https://formlabs.com/global/materials/#data-sheets) and [Technical Data Sheet (TDS)](https://formlabs.com/global/materials/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.

### Workflow overview

> [Warning] **Notice:**
> 
> This is an abbreviated version of the complete instructions in the application guide [Introduction to Casting for 3D Printed Jewelry Patterns](https://media.formlabs.com/m/5df7ee4477cb6ea8/original/-ENUS-Introduction-to-Casting-for-3D-Printed-Jewelry-Patterns.pdf) [en]. Read the application guide for detailed instructions about design, settings, and part orientation for Castable Resin.

### Design for casting

Casting is both a skill and an art form. For successful results, the design of the piece to be cast is as important as the material properties. Learn more in our white paper [Jewelry 3D Printing: Basic Design Parameters, Supports, and Orientation](https://media.formlabs.com/m/3d8d183d3454c130/original/Jewelry-3D-Printing-Basic-Design-Parameters-Supports-and-Orientation-ENUS-P-.pdf) (English only).

[IMG] https://formlabs-media.formlabs.com/filer_public/e3/2b/e32b3c18-b841-44ce-8ce2-1cca3d9ad682/castable-drainage-hole.png

[IMG] https://formlabs-media.formlabs.com/filer_public/e3/2b/e32b3c18-b841-44ce-8ce2-1cca3d9ad682/castable-drainage-hole.png
_Design airflow vents in thick geometries to allow sufficient ventilation during burnout._

### Print and prepare parts

[Install](/global/support/Install-PreForm-Software/) or [update](/global/support/How-do-I-update-PreForm/) PreForm, then set up the next print job.
To prepare a model for printing in PreForm:

- [Open a model](/global/support/Opening-a-model-in-PreForm/).
- [Select the resin, resin version, and the desired layer thickness](https://support.formlabs.com/s/article/Changing-material-and-layer-thickness-in-PreForm).
- [Orient to preserve fine details](/global/support/Model-Orientation/).
- [Generate supports](https://support.formlabs.com/s/article/What-Supports-Do).
- [Send the print job to the printer](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/).
Castable Resin print settings are optimized for printing jewelry, with a focus on achieving the features and detail that matter to jewelers. For the majority of designs, printing with the 50 micron layer height provides the best results and superior print speeds.
Agitate Castable Resin by shaking the cartridge and mixing resin in the resin tank before printing. Castable Resin contains a component, called titanium dioxide, that separates from the rest of the mixture when left unused. The separation appears as white crystalline or flake-like deposits, often on the outside of the resin tank or printed part. Mix the resin regularly to maintain normal resin performance.

### Finishing

The [Form Wash](/global/support/Using-Form-Wash/) agitates the solvent bath and removes parts from the bath after a set time. Wash parts according to the support article [Form Wash time settings](/global/support/Form-Wash-Time-Settings/). Pay particular attention to information that affects mechanical properties or biocompatibility requirements.
Make sure the IPA is fully evaporated prior to post-curing and casting, as it could interfere with the investment and cause pitting.

### Post-curing requirements

To maximize part strength and increase part integrity in the investment, prints made with Castable Resin should be fully and evenly post-cured on all surfaces. Post-cure the parts under 405 nm light and heat until the surface is hard and rigid.
Post-curing solutions vary widely in terms of heating capability, light wavelength, and output. When using the [Form Cure](https://support.formlabs.com//s/article/Form-Cure-Overview-and-Set-Up), post-cure Castable Resin parts at 60 °C for at least four hours. Small UV sources like home UV nail dryers use UV light (0–400 nm) and may take up to eight hours to properly post-cure parts, while industrial UV curing ovens may take only two hours.

> [Warning] **Note:**
> 
> UV nail salons prove an effective entry-level solution, partly because the parts are typically placed very close to the bulbs. The parts get very hot (sometimes greater than 60 °C) and the heat helps the parts fully cure. Higher cure temperatures provide a faster cure, but make sure to inspect parts for warping.

Rotate parts during post-curing to ensure even exposure to the light and heat. The [Form Cure](https://support.formlabs.com//s/article/Form-Cure-Overview-and-Set-Up) will automatically rotate parts, but if using another method, it may be necessary to manually flip or rotate parts during the post-cure.

[IMG] https://formlabs-media.formlabs.com/filer_public/92/f0/92f07935-e21f-410a-a57d-87318665297f/castable-cured-vs-uncured.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/92/f0/92f07935-e21f-410a-a57d-87318665297f/castable-cured-vs-uncured.jpg
_Comparison of green (before post-curing) Castable Resin (left) and the post-cured Castable Resin (right)._

During post-curing, part color might change from bright blue to dark, matte blue. This photobleaching is a natural effect of some types of light. If a portion of the part is photobleached, this is one indicator of sufficient light exposure. When post-curing the part with supports still attached, add 30 minutes of additional post-cure time after removing supports to fully post-cure the touchpoint surfaces.
It is important for all surfaces under the supports to be cured evenly. For larger parts like bracelets, it can be beneficial to cure on supports to counteract any possible warping and help the part retain its original shape at higher temperatures.

[IMG] https://formlabs-media.formlabs.com/filer_public/02/ef/02ef2a73-3985-4e6b-b5cf-e3eb05fb9761/castable-removing-supports.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/02/ef/02ef2a73-3985-4e6b-b5cf-e3eb05fb9761/castable-removing-supports.jpg
_Using flush cutters to remove supports from a part._

Carefully remove any support material from your print after post-curing. Use fine sandpaper (400 grit and above) to [gently sand support marks](https://support.formlabs.com//s/article/Removing-Support-Marks).

[IMG] https://formlabs-media.formlabs.com/filer_public/da/e2/dae29b61-af15-42ba-9819-c5da264f4226/castable-polishing.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/da/e2/dae29b61-af15-42ba-9819-c5da264f4226/castable-polishing.jpg
_Using a buffing attachment to polish a part._

Polish the surface using polishing paper or a rotary tool with a buffing attachment. Do not finish the print with mineral oil after sanding.

### Casting with Castable Resin

For detailed steps about casting with Formlabs resins, read the support article [Introduction to casting with Formlabs resins](/global/support/Introduction-to-casting-with-Formlabs-resins/) and other [Formlabs resources](https://support.formlabs.com//s/topic/0TO1Y000000Ivz0WAC).

> [Warning] **Notice:**
> 
> Follow the investment manufacturer's safety recommendations.

### Troubleshooting

Success with Castable Resin depends on more variables than other Formlabs materials due to the additional steps in the casting workflow. Consider the tips and recommendations at each step of the process when evaluating or troubleshooting issues.

### Additional resources

- Introduction to Casting for 3D Printed Jewelry Patterns [[en](https://media.formlabs.com/m/5df7ee4477cb6ea8/original/-ENUS-Introduction-to-Casting-for-3D-Printed-Jewelry-Patterns.pdf)] [[de](https://media.formlabs.com/m/5e53c6ded7118a6/original/-DE-Introduction-to-Casting-for-3D-Printed-Jewelry-Patterns.pdf)] [[es](https://media.formlabs.com/m/60f9accf724815e8/original/-ES-Introduction-to-Casting-for-3D-Printed-Jewelry-Patterns.pdf)] [[it](https://media.formlabs.com/m/1c043469f49c2e89/original/-IT-Introduction-to-Casting-for-3D-Printed-Jewelry-Patterns.pdf)] [[ja](https://media.formlabs.com/m/15b933aa9237d3b5/original/-JP-Introduction-to-Casting-for-3D-Printed-Jewelry-Patterns.pdf)] [[zh](https://media.formlabs.com/m/93970312cf92f29/original/-CN-Introduction-to-Casting-for-3D-Printed-Jewelry-Patterns.pdf)]
- Castable Resin: Jewelry Pattern Burnout Process [[en](https://media.formlabs.com/m/5338f705419e1fbe/original/-ENUS-Castable-Resin-Jewelry-Pattern-Burnout-Process.pdf)] [[de](https://media.formlabs.com/m/00ba3b6440a84841/original/-DE-Castable-Resin-Jewelry-Pattern-Burnout-Process.pdf)] [[es](https://media.formlabs.com/m/045f9d14075fa7e6/original/-ES-Castable-Resin-Jewelry-Pattern-Burnout-Process.pdf)] [[fr](https://media.formlabs.com/m/3b213a9b5a32290c/original/-FR-P-Castable-Resin-Jewelry-Pattern-Burnout-Process.pdf)] [[it](https://media.formlabs.com/m/622f1ae349f1bcae/original/-IT-Castable-Resin-Jewelry-Pattern-Burnout-Process.pdf)]
- [Castable Resin safety data sheet (SDS)](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets)
