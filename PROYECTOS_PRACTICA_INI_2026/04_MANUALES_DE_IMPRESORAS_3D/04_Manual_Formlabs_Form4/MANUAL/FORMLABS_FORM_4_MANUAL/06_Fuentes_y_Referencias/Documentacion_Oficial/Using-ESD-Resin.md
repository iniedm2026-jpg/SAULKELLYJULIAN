# Using ESD Resin

URL: https://formlabs.com/global/support/Using-ESD-Resin/
Descripción SEO: Formlabs ESD Resin prevents static buildup that can damage sensitive electronics, making it ideal for producing robust custom parts that comply with ESD safety standards.
Tipo: support
Consultado: 2026-12-03


Static electricity is a challenge for the manufacturing industry. Materials that build up static electricity can discharge when close to conductive materials, damaging electronics and other sensitive components.

[IMG] https://formlabs-media.formlabs.com/filer_public/67/fa/67fae3ef-7db7-429d-9a4f-183c8de2a9d2/esd-resin-2.jpg (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/67/fa/67fae3ef-7db7-429d-9a4f-183c8de2a9d2/esd-resin-2.jpg (alt: alttext)

Most plastics, including Formlabs resins, are insulators that may build up static electricity and discharge it when they come into contact with conductive materials. Formlabs ESD Resin safely dissipates static buildup that can damage sensitive electronics, making it ideal for producing robust custom parts that comply with ESD safety standards.

> [Warning] **Notice:**
> 
> Ensure ESD Resin parts are properly grounded to prevent damage to components they may come into contact with. Use materials like ESD mats or grounding cables to allow static charges to safely dissipate.

ESD Resin prints at 50 microns and 100 microns.

> [Warning] **Note:**
> 
> To learn more about the performance or specific material properties of ESD Resin, please refer to the [ Safety Data Sheet (SDS)](https://formlabs.com/global/materials/#data-sheets) and [Technical Data Sheet (TDS)](https://formlabs.com/global/materials/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.

### Comparison with other materials

Surface resistivity measures the resistance to current running along the surface of a material. The higher the resistivity, the less conductive the material. ESD Resin is more conductive than other Formlabs resins, allowing electric charges to flow in a controlled manner.

[IMG] https://formlabs-media.formlabs.com/filer_public/f6/d3/f6d35f38-79ce-415e-b87a-9eb47757c7eb/esd-resin-1.jpg (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/f6/d3/f6d35f38-79ce-415e-b87a-9eb47757c7eb/esd-resin-1.jpg (alt: alttext)

See the table below for a comparison of relevant material properties:

|  | ESD Resin | Tough 2000 Resin |
| --- | --- | --- |
| Surface resistivity (ohm/cm2) | 105 - 108 | > 1012 |
| Ultimate tensile strength (MPa) | 44 | 46 |
| Tensile modulus (GPa) | 1937 | 2140 |
| Elongation at break (%) | 12 | 45 |
| Izod Impact strength (J/m) | 26 | 40 |
| Heat deflection temperature (HDT) @ 1.8 MPa | 54.2 | 62.0 |
| Heat deflection temperature (HDT) HDT @ 0.45 MPa (°C) | 62.2 | 53 |

To learn more about the performance properties of Formlabs resins, refer to the [library of material properties data sheets](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets).

### Printing with ESD Resin

> [Warning] **Notice:**
> 
> - ESD Resin is conductive in its liquid state and should be handled carefully to avoid contact with any electrical components, especially those inside the printer. Promptly [clean and inspect the printer](/global/support/Cleaning-After-a-Resin-Spill-Form3/) after a resin spill to minimize any damage to the printer. Monitor the printer closely if ESD Resin has reached the inside of the printer, as it may present a smoking hazard.
> - To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

[Install](/global/support/Install-PreForm-Software/) or [update](/global/support/How-do-I-update-PreForm/) PreForm, then set up the next print job.
To prepare a model for printing in PreForm:

- [Open a model](/global/support/Opening-a-model-in-PreForm/).
- [Select the resin, resin version, and the desired layer thickness](https://support.formlabs.com/s/article/Changing-material-and-layer-thickness-in-PreForm).
- [Orient to preserve fine details](/global/support/Model-Orientation/).
- [Generate supports](https://support.formlabs.com/s/article/What-Supports-Do).
- [Send the print job to the printer](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/).
Before printing, ensure ESD Resin is mixed thoroughly for best results. Shake the resin cartridge and stir the resin in the tank with the wiper or a spatula with rounded corners. Mix new resin cartridges and any ESD Resin stored in the cartridge or tank after several weeks.

### Finishing

The [Form Wash](/global/support/Using-Form-Wash/) agitates the solvent bath and removes parts from the bath after a set time. Wash parts according to the support article [Form Wash time settings](/global/support/Form-Wash-Time-Settings/).

> [Warning] **Notice:**
> 
> Use a separate wash bucket to prevent ESD Resin from transferring to other parts.

If the model is hollow or has [internal channels](/global/support/Cleaning-Internal-Cavities-and-Channels/), ensure liquid resin is flushed out thoroughly from these features. [Allow parts to fully dry before post-curing](/global/support/Best-practices-for-post-curing-prints/).

### Post-curing requirements

ESD Resin requires post-curing to reach its optimal mechanical properties.
Refer to the support article [Form Cure time and temperature settings](/global/support/Form-Cure-Time-and-Temperature-Settings/) for post-curing recommendations.
