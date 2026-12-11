# Using Tough 1500 Resin V2

URL: https://formlabs.com/global/support/Using-Tough-1500-Resin/
Descripción SEO: Tough 1500 Resin has material properties that fall between Tough 2000 Resin and Tough 1000 Resin, making it a resilient, robust and versatile material.
Tipo: support
Consultado: 2026-12-03


Tough 1500 Resin produces stiff and pliable parts that bend and spring back quickly under repeated use. This material is ideal for functional prototypes, jigs and fixtures, and connectors undergoing temporary deflection or high impacts.

[IMG] https://formlabs-media.formlabs.com/filer_public/cb/2a/cb2aa972-cf64-4799-b31a-9337cf455fb8/tough-1500-resin.jpg (alt: alt text)

[IMG] https://formlabs-media.formlabs.com/filer_public/cb/2a/cb2aa972-cf64-4799-b31a-9337cf455fb8/tough-1500-resin.jpg (alt: alt text)

Formlabs developed Tough 1500 Resin to bridge the gap in mechanical properties between [Tough 1000 Resin](/global/support/Using-Tough-1000-Resin/) and [Tough 2000 Resin](/global/support/Using-Tough-Resin/). Tough 1500 Resin performs similarly to polypropylene in terms of strength and stiffness, which makes it an excellent choice for prototyping products that will be made from that material.

> [Warning] Recommended for:
> 
> - Prototyping
> - Functional assemblies
> - Snap fits
> - Hinges
> - Jigs and fixtures

> [Warning] **Note:**
> 
> - To learn more about the performance or specific material properties of Tough 1500 Resin, please refer to the [ Safety Data Sheet (SDS)](https://formlabs.com/global/3d-printers/resin/tech-specs/#data-sheets) and [Technical Data Sheet (TDS)](https://formlabs.com/global/3d-printers/resin/tech-specs/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.
> - As a result of its reformulation for improved mechanical properties, Tough 1500 Resin V2 has a stronger odor than its predecessor. This odor does not pose a safety risk but may be noticeable by some users.

### Comparison with other materials

[IMG] https://formlabs-media.formlabs.com/filer_public/13/dd/13ddeabd-9108-4d17-9531-261d139eef72/tough-durable-flex-comparison.jpg (alt: alt text)

[IMG] https://formlabs-media.formlabs.com/filer_public/13/dd/13ddeabd-9108-4d17-9531-261d139eef72/tough-durable-flex-comparison.jpg (alt: alt text)

Tough 1500 Resin has material properties that fall between [Tough 1000 Resin](/global/support/Using-Tough-1000-Resin/) and [Tough 2000 Resin](/global/support/Using-Tough-Resin/), making it a resilient, robust and versatile material.
See the table below for a comparison of relevant [material properties](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets):

| Resin | Tough 1000 Resin (post-cured) | Tough 1500 Resin V2 (post-cured) | Tough 2000 Resin V2 (post-cured) |
| --- | --- | --- | --- |
| Ultimate Tensile Strength (MPa) | 26.3 | 34 | 40.4 |
| Tensile Modulus (MPa) | 932 | 1,460 | 1,800 |
| Elongation at Break (%) | 180 | 155 | 79 |
| Gardner Impact Strength @ 1/32 in (0.8 mm) (J) | 13.1 | 5.9 | 1.6 |
| Work of Fracture (J/m2) | 3200 | 1,011 | 305 |
| Heat Deflection Temp @ 0.45 MPa (ºC) | 55.3 | 66 | 70 |

To learn more about the performance properties of Formlabs resins, refer to the library of [material properties datasheets](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets).

> [Warning] **Required resources:**
> 
> - Formlabs 3D printer with [up-to-date firmware](/global/support/Firmware-Release-Notes/#latest)
> - PreForm software ([most recent version](https://formlabs.com/global/software/#preform))
> - Build platform
> - Resin tank
> - Tough 1500 Resin
> - [Form Wash](/global/support/Receiving-and-Setting-Up-Form-Wash/) or Finish Kit
> - [Form Cure](/global/support/Receiving-and-Setting-Up-Form-Wash/)

### Printing with Tough 1500 Resin

> [Warning] **Notice:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

[Install](/global/support/Install-PreForm-Software/) or [update](/global/support/How-do-I-update-PreForm/) PreForm, then set up the next print job.
To prepare a model for printing in PreForm:

- [Open a model](/global/support/Opening-a-model-in-PreForm/).
- [Select the resin, resin version, and the desired layer thickness](https://support.formlabs.com/s/article/Changing-material-and-layer-thickness-in-PreForm).
- [Orient to preserve fine details](https://support.formlabs.com//s/article/Moving-and-rotating-a-model-in-PreForm).
- [Generate supports](https://support.formlabs.com/s/article/What-Supports-Do).

> [Warning] **Notice:**
> 
> Always use supports when printing with Tough 1500 Resin. Do not print parts directly on the build platform.

- [Send the print job to the printer](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/).
PreForm has two settings for Tough 1500 Resin: 50 microns and 100 microns. For more information about available settings and compatibility, see the support article [Choosing the right material](/global/support/Choosing-the-Right-Material/).
**Printing and installing a cartridge shim**
The newest Tough family of resins (Tough 1000 Resin V1, Tough 1500 Resin V2, and Tough 2000 Resin V2) cause the resin cartridge bite valve to swell over time. A swollen bite valve dispenses resin more slowly, especially towards the end of a cartridge’s life. In a limited and contained number of cases, the bite valve can ultimately fall off the resin cartridge entirely, leading to a significant resin spill.
If your resin cartridge is from [lot number](/global/support/Resin-Care/#lot-number) 20251022 or later, it is not at risk for a resin spill, so you can print a shim that mitigates poor dispensing even if the valve swells. To prevent dispense interruptions caused by valve swelling, Formlabs recommends using this shim.

> [Warning] **Notice:**
> 
> If your resin cartridge’s lot number is earlier than 20251022, do not add a shim. Use it as normal until the printer displays **[Error 1.227.5](/global/support/Form-4-generation-error-messages/#1.227.5)** or **[Error 1.227.6](/global/support/Form-4-generation-error-messages/#1.227.6)**, pour resin from the cartridge into the resin tank until the resin level reaches the maximum fill line marked on the resin tank frame, then discontinue use of the resin cartridge and [contact Formlabs Support](https://support.formlabs.com/s/contact-support).

[VIDEO] https://www.youtube.com/watch?v=NLwwffGCHC0

[IMG] https://formlabs-media.formlabs.com/filer_public/82/5c/825c9a63-6513-4181-9a4a-94c7d07232d0/tough-shim-printed.jpg (alt: Printed cartridge shim)

[IMG] https://formlabs-media.formlabs.com/filer_public/82/5c/825c9a63-6513-4181-9a4a-94c7d07232d0/tough-shim-printed.jpg (alt: Printed cartridge shim)

To install the cartridge shim:

- [Download the shim file](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Form%204/Printable%20parts%20for%20Formlabs%20devices/Tough%20family%20cartridge%20shim.stl).

- Prepare the print job.
	

- Import the shim file into PreForm.

- Select your printer and resin type. The shim is designed to print with any General Purpose Resin, Fast Model Resin, or any resin in the Tough family.

- Set the **Raft Type** to **None** and generate supports. This will support the overhanging portions of the shim while leaving it flat against the build platform.

- Print and post-process the shim.

- Position the shim so that its rounded edges are aligned with the cartridge skirt.

- Insert the retention tabs straight into the opening next to the bite valve. They should click into place with minimal force. The flat portion between the tabs should sit next to, not on top of, the bite valve.

[IMG] https://formlabs-media.formlabs.com/filer_public/b9/1e/b91ef702-b10d-4b00-8b1c-6b33c85cb677/tough-shim-clip-1.jpg (alt: Installing the Tough family cartridge shim)

[IMG] https://formlabs-media.formlabs.com/filer_public/b9/1e/b91ef702-b10d-4b00-8b1c-6b33c85cb677/tough-shim-clip-1.jpg (alt: Installing the Tough family cartridge shim)

[IMG] https://formlabs-media.formlabs.com/filer_public/a0/73/a073848c-4465-48ef-b506-ce75a9e9dece/tough-shim-clip-2.jpg (alt: Installing the Tough family cartridge shim)

[IMG] https://formlabs-media.formlabs.com/filer_public/a0/73/a073848c-4465-48ef-b506-ce75a9e9dece/tough-shim-clip-2.jpg (alt: Installing the Tough family cartridge shim)

- Check that the four grooves around the shim align with the walls on the bottom of the cartridge.

[IMG] https://formlabs-media.formlabs.com/filer_public/f9/a4/f9a42bb4-ff31-450a-b9e7-c340af78c916/tough-shim-groove-1.jpg (alt: Installing the Tough family cartridge shim)

[IMG] https://formlabs-media.formlabs.com/filer_public/f9/a4/f9a42bb4-ff31-450a-b9e7-c340af78c916/tough-shim-groove-1.jpg (alt: Installing the Tough family cartridge shim)

[IMG] https://formlabs-media.formlabs.com/filer_public/20/0a/200af39b-2768-4216-b146-f303884a213f/tough-shim-groove-2.jpg (alt: Installing the Tough family cartridge shim)

[IMG] https://formlabs-media.formlabs.com/filer_public/20/0a/200af39b-2768-4216-b146-f303884a213f/tough-shim-groove-2.jpg (alt: Installing the Tough family cartridge shim)

### Washing

The [Form Wash](/global/support/Using-Form-Wash/) agitates the solvent bath and removes parts from the bath after a set time. Wash parts according to the support article [Form Wash time settings](/global/support/Form-Wash-Time-Settings/). Pay particular attention to information that affects mechanical properties or biocompatibility requirements.

> [Warning] **Notice:**
> 
> 	
> - If parts printed with Tough 1500 Resin will be used for skin contact use, wash parts in ≥99% IPA in a Form Wash for 20 minutes to comply with biocompatibility requirements.
> 	
> - Formlabs does not recommend using Resin Washing Solution to wash parts printed in Tough 1500 Resin V2.

If the model is [hollow or has internal channels](/global/support/Cleaning-Internal-Cavities-and-Channels/), ensure liquid resin is flushed out thoroughly from these features. Allow parts to fully dry before post-curing.

### Post-curing requirements

Tough 1500 Resin requires post-curing to reach its optimal mechanical properties. Cure parts printed in Tough 1500 Resin on supports to prevent warping or distortion. Refer to the time and temperature settings for your machine for post-curing recommendations:

- [Form Cure V1](/global/support/Form-Cure-Time-and-Temperature-Settings/)
- [Form Cure V2](/global/support/Form-Cure-2nd-Generation-time-and-temperature-settings/)
- [Form Cure L V1](/global/support/Form-Cure-L-time-and-temperature-settings/)
- [Form Cure L V2](/global/support/Form-Cure-L-V2-time-and-temperature-settings/)

### Additional resources

- [Tough 1500 Resin V1 sterilization report](https://media.formlabs.com/m/4260c707cec424ca/original/-ENUS-Sterilization-Results-Tough-1500.pdf)
