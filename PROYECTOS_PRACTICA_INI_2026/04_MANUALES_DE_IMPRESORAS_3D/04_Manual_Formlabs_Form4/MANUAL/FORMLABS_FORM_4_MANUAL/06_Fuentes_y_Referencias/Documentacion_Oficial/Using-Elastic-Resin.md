# Using Flexible 50A Resin

URL: https://formlabs.com/global/support/Using-Elastic-Resin/
Descripción SEO: Elastic 50A Resin is an elastomeric material designed for applications requiring high elongation and high energy return.
Tipo: support
Consultado: 2026-12-03


Flexible 50A Resin is an elastomeric material designed for applications requiring high elongation and high energy return. Use Flexible 50A Resin for parts that will bend, stretch, compress, and hold up to repeated cycles without tearing. Elastic is transparent, which makes it well suited for medical models for simulation or education. To learn more about potential applications for this material, read the blog post [Introducing Elastic Resin: A Soft, Resilient 3D Printing Material](http://formlabs.com/blog/elastic-resin-soft-resilient-3d-printing) (English only).

> [Warning] **Note:**
> 
> As of June 9, 2026, Elastic 50A Resin V2 has been renamed to Flexible 50A Resin. This better describes its performance relative to other flexible Formlabs resins.

[IMG] https://formlabs-media.formlabs.com/filer_public/d1/6c/d16c52fe-90cf-402a-bf08-d8f5f3099afa/elastic-resin-variety.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/d1/6c/d16c52fe-90cf-402a-bf08-d8f5f3099afa/elastic-resin-variety.jpg

> [Warning] Recommended for:
> 
> - Wearables and consumer goods prototyping
> - Medical models and devices
> - Compliant features for robotics
> - Special effects props and models

> [Warning] **Note:**
> 
> To learn more about the performance or specific material properties of Flexible 50A Resin, please refer to the [ Safety Data Sheet (SDS)](https://formlabs.com/global/materials/#data-sheets) and [Technical Data Sheet (TDS)](https://formlabs.com/global/materials/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.

[IMG] https://formlabs-media.formlabs.com/filer_public/18/da/18dadb74-5b21-4d71-a76f-eccd773e6ede/elastic-resin-housing.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/18/da/18dadb74-5b21-4d71-a76f-eccd773e6ede/elastic-resin-housing.jpg

### Comparison with other materials

Elasticity is the ability of an object or material to resume its normal shape after being stretched or compressed. Flexible 50A Resin is designed to “bounce back” and return to its original shape quickly.
Durometer is the hardness of a material. Flexible 50A Resin has a lower durometer than other Formlabs resins, making it suitable for prototyping parts normally produced with silicone. Flexible 50A Resin also has a higher tear strength than comparable materials, making it capable of repeated cycles of use.
See the table below for a comparison of relevant material properties with other [engineering resins](https://support.formlabs.com//s/topic/0TO1Y000000IvrvWAC/) and with other products:

|  | Formlabs Flexible 50A Resin, post-cured | Formlabs Flexible 80A Resin |
| --- | --- | --- |
| Durometer/shore hardness | 50A | 80A |
| Elongation at break (%) | 160 | 120 |
| Tensile strength (MPa) | 3.4 | 8.9 |
| Tear strength (kN/m) | 12.3 | 24.0 |
| Color | Clear | Clear |

To learn more about the performance properties of each Formlabs resin, refer to the [library of material properties datasheets](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets).

### Printing with Flexible 50A Resin

> [Warning] **Notice:**
> 
> - To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.
> - There may occasionally be some crystalized or gelled resin blocking the bite valve. If resin does not dispense normally, squeeze the bite valve with a gloved hand to remove the blockage.

Flexible 50A Resin is a unique material that requires more support than some other Formlabs resins. Increase support density for parts with large cross sections, and keep large cross sections closer to the build platform. Avoid orienting parts with merging features-- areas that begin printing separately and then merge together later in the printing process.
[Install](/global/support/Install-PreForm-Software/) or [update](/global/support/How-do-I-update-PreForm/) PreForm, then set up the next print job.
To prepare a model for printing in PreForm:

- [Open a model](/global/support/Opening-a-model-in-PreForm/).
- [Select the resin, resin version, and the desired layer thickness](https://support.formlabs.com/s/article/Changing-material-and-layer-thickness-in-PreForm).
- [Orient to preserve fine details](/global/support/Model-Orientation/).
- [Generate supports](https://support.formlabs.com/s/article/What-Supports-Do).
- [Send the print job to the printer](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/).

Avoid long unconnected supports when printing with Flexible 50A Resin. Generating isolated supports more than 20 mm long may lead to print failures. Increase support density or add additional supports manually to the model to increase trussing between supports. Supports printed with Flexible 50A Resin normally distort slightly from the force of the peel cycle.
**Print feature recommendations**
Improve print success with Flexible 50A Resin by designing features according to Formlabs recommendations.
**Supported wall thickness**
Minimum: 400 microns
Recommended: 600 microns
**Unsupported wall thickness**
Minimum: 600 microns
Recommended: 800 microns
**Shallow angles**
Minimum: 19 degrees
Recommended: 45 degrees
**Horizontal span/bridge**
Maximum: 600 microns
**Vertical wire diameter**
Minimum: 300 microns
Maximum: 1500 microns
**Clearance between adjacent parts**
Minimum: 1000 microns
**Hole diameter**
Minimum: 800 microns

### Finishing

The [Form Wash](/global/support/Using-Form-Wash/) agitates the solvent bath and removes parts from the bath after a set time. Wash parts according to the support article [Form Wash time settings](/global/support/Form-Wash-Time-Settings/). Pay particular attention to information that affects mechanical properties or biocompatibility requirements.
The surface of parts printed with Flexible 50A Resin may feel slightly sticky after washing. 

If the model is hollow or has [internal channels](/global/support/Cleaning-Internal-Cavities-and-Channels/), ensure liquid resin is flushed out thoroughly from these features. [Allow parts to fully dry before post-curing](/global/support/Best-practices-for-post-curing-prints/).

### Post-curing requirements

Flexible 50A Resin requires post-curing to reach its optimal mechanical properties.

> [Warning] **Note:**
> 
> To post-cure this resin, submerge parts in a [glass container](https://www.amazon.com/Karter-Scientific-213A2-Borosilicate-Beaker/dp/B006UKICJA/ref=sr_1_3?crid=3VJOCBFACMSIU&keywords=glass+beaker&qid=1674134423&sprefix=glass+beaker%2Caps%2C100&sr=8-3) of water at least 500mL in size. Parts should be fully submerged with no air bubbles on surfaces.

Always allow parts to dry thoroughly before post-curing. Refer to the support article [Form Cure time and temperature settings](https://support.formlabs.com//s/article/Form-Cure-Time-and-Temperature-Settings) for post-curing recommendations.
