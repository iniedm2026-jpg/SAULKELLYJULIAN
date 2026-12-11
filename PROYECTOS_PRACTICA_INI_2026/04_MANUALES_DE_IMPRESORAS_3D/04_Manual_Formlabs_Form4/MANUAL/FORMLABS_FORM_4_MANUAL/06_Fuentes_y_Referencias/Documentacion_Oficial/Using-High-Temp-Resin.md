# Using High Temp Resin

URL: https://formlabs.com/global/support/Using-High-Temp-Resin/
Descripción SEO: High Temp Resin is designed for functional prototyping in high heat applications. Understand the technical specifications and best uses.
Tipo: support
Consultado: 2026-12-03


High Temp Resin is designed for functional prototyping in high heat applications. Understand the technical specifications and best uses.

> [Warning] **NOTICE:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.
> 
> **Form 2: **Avoid [storing this material](/global/support/Storing-standard-resin-tanks-and-Resin-Tanks-LT-Form-2/) for longer than one month in a standard resin tank or two months in a Resin Tank LT to prevent resin leaks and subsequent damage.

The most notable property of this material is its Heat Deflection Temperature, which is the temperature at which a material will deform under a specified load. For High Temp, the heat deflection temperature is **238 °C @ 0.45 MPa** for V2 (FLHTAM02) and **289 °C @ 0.45 MPa** for V1 (FLHTAM01).
High Temp is ideal for applications requiring the part to stand up to high temperatures with minimal loading. The material has almost no flex, however, so snap fits and living hinges are not suited for printing with High Temp Resin.

[IMG] https://formlabs-media.formlabs.com/filer_public/5b/47/5b470467-43e8-4115-b52e-fbc25b675ba3/hightempmoldjpg1354x0_q80_crop-smart.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/5b/47/5b470467-43e8-4115-b52e-fbc25b675ba3/hightempmoldjpg1354x0_q80_crop-smart.jpg

> [Warning] **Note:**
> 
> To learn more about the performance or specific material properties of High Temp Resin, please refer to the [ Safety Data Sheet (SDS)](https://formlabs.com/global/materials/#data-sheets) and [Technical Data Sheet (TDS)](https://formlabs.com/global/materials/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.

> [Warning] **Recommended for**
> 
> - Hot air, gas, and fluid flow
> 
> - Heat resistant mounts, housings, and fixtures
> 
> - Molds and inserts
> 
> - [Vulcanization](https://formlabs.com/global/media/upload/Vulcanized-Rubber-Molding-with-3D-Printed-Masters-Formlabs.pdf)

> [Warning] **Not recommended for:**
> 
> 	
> - Injection molding with industrial equipment
> 	
> - Parts that will be under load
> 	
> - Snap-fits and/or flexible parts

### Comparison with other materials

For more information on High Temp's mechanical properties, please see the High Temp datasheet [V2 (FLHTAM02)](https://formlabs.com/global/media/upload/HighTemp-DataSheet.pdf) and [V1 (FLHTAM01)](https://formlabs.com/global/media/upload/HighTemp-DataSheet-v1.pdf). To learn more about the performance properties of each Formlabs resin, refer to the [library of material properties datasheets.](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets)

### Printing with High Temp Resin

> [Warning] **Notice:**
> 
> When printing in High Temp Resin with a standard resin tank, regularly inspect the clarity of the tank’s elastic layer. High Temp Resin requires a higher peel force to print and shortens the tank lifespan as a result. Replace the resin tank as needed.

[Install](/global/support/Install-PreForm-Software/) or [update](/global/support/How-do-I-update-PreForm/) PreForm, then set up the next print job.
To prepare a model for printing in PreForm:

- [Open a model](/global/support/Opening-a-model-in-PreForm/).
- [Select the resin, resin version, and the desired layer thickness](https://support.formlabs.com/s/article/Changing-material-and-layer-thickness-in-PreForm).
- [Orient to preserve fine details](/global/support/Model-Orientation/).
- [Generate supports](https://support.formlabs.com/s/article/What-Supports-Do).
- [Send the print job to the printer](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/).
High Temp is available in 25, 50, and 100 micron layer heights. Reserve the 25 micron setting only for small objects that are the size of a piece of jewelry or smaller. The only difference between printing at 25 microns and printing at 50 microns is a slightly smoother surface finish. Otherwise, the print quality is the same.

> [Warning] **NOTICE:**
> 
> Do not mix V2 (FLHTAM02) with V1 (FLHTAM01).

Printing in High Temp Resin requires more laser power. Keep the prints small and move parts around the build platform, especially when printing at 25 microns.
Always print High Temp part with supports. Avoid printing parts directly on the build platform with High Temp Resin because adhesion issues can occur between the part and the build platform surface. When printing very large or very heavy objects, increase the support touchpoint size or density. If the support touchpoint size is too small, the model may separate from its supports.

### Finishing

The finishing process for parts printed in High Temp varies slightly from the post-print steps for Formlabs standard resins.

- The [Form Wash](/global/support/Using-Form-Wash/) agitates the solvent bath and removes parts from the bath after a set time. Wash parts according to the support article [Form Wash time settings](/global/support/Form-Wash-Time-Settings/). Pay particular attention to information that affects mechanical properties or biocompatibility requirements.
- When using a [Finish Kit](/global/support/Form-2-Finish-Kit-Setup/), wash in the first bucket for 5 minutes, then transfer to the second, cleaner bucket for 5 additional minutes.
- Do not rinse High Temp Resin for more than 6 minutes in isopropyl alcohol (IPA), or the part will absorb IPA.
- Remove parts from the rinse bucket and allow to fully air dry before post-curing. If the part does not dry thoroughly, it will crack with exposure to light and heat during post-curing.
Use the [standard support removal](https://support.formlabs.com/s/article/Form-2-Basic-Finishing-Steps) and sanding techniques when post-processing parts printed with High Temp Resin.

### Post-curing requirements

High Temp Resin requires post-curing to reach its optimal mechanical properties and high heat deflection temperature (HDT). [Refer to the Form Cure time and temperature settings for post-curing requirements.](/global/support/Form-Cure-Time-and-Temperature-Settings/)

> [Warning] **NOTICE:**
> 
> There are several post-curing options for High Temp v2. To achieve the highest HDT, thermally post-cure the parts in a non-food oven after using Form Cure. Refer also to the [technical data sheet](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets) to understand how different options affect mechanical properties, and choose the post-cure option that is best suited to the intended application.

