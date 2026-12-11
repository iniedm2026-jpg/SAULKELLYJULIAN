# Design guidelines and custom supports for Silicone 40A Resin

URL: https://formlabs.com/global/support/Design-guidelines-and-tearaway-supports-for-Silicone-40A-Resin/
Descripción SEO: Follow Formlabs best practices to maximize print success with Silicone 40A. You may wish to design custom tearaway supports for parts printed with Silicone 40A, which allow you to eliminate support marks and reduce post-processing time.
Tipo: support
Consultado: 2026-12-03


Printing with elastomeric resins can present an additional risk of print failures. Follow Formlabs best practices to maximize print success with Silicone 40A. You may wish to design custom tearaway supports for parts printed with Silicone 40A, which allow you to eliminate support marks and reduce post-processing time.

[VIDEO] https://www.youtube.com/embed/k0EYx34QDNQ?si=QxvgbD_INoFjYZdE

> [Warning] **Notice:**
> 
> To learn more about the performance or specific material properties of Silicone 40A Resin, refer to the [Safety Data Sheet (SDS) and Technical Data Sheet (TDS)](https://formlabs.com/global/materials/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.

### Best practices for designing with Silicone 40A Resin

For best results, follow the guidelines below when designing and printing parts with Silicone 40A Resin. See the [Model comparisons](#model-comparisons) section below for examples.
**Expanding areas**
When possible, avoid orientations that increase the cross-sectional area of the model as the print progresses. Orient the part with the largest layers closest to the build platform.
**Customer tearaway supports**
Designing custom support structures as part of the model geometry can improve surface finish and print success.
**Build platform parallelism and cleanliness**
Maintain your printer and build platform to reduce the number of print failures related to build platform non-adherence.

- Recalibrate and fine tune your printer’s Z-axis to correct non-adherence.
- [Form 3 generation printers](/global/support/Fine-Tuning-Formlabs-LFS-printers/#non-adherence)
- [Form 4 generation printers](/global/support/Fine-tuning-Form-4-generation/#non-adherence)

- After washing your printed parts and removing them from the build platform, spray the build platform with isopropyl alcohol and scrub dry with a paper towel. Residual washed silicone and butyl acetate can reduce the adhesion of future prints.
**Printing on the build platform with supports**
Printing on the build platform gives the model a solid base and reduces the number of required support touch tips. When possible, set **Raft Type** to **None** for models printed directly on the build platform.
**Edge profile when printing on the build platform**
When printing directly on the build platform, consider the edge profile of your model. Models with no radius or a small radius around their base print more reliably than those with a larger radius. Download the models for the examples below to examine in more detail or print them yourself.

| Profile | Printability | Example |
| --- | --- | --- |
| No radius / [Download model (STL)](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/Square%20gasket.stl) | Good |  |
| Small radius / [Download model (STL)](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/Small%20radius%20gasket.stl) | Good |  |
| Medium radius / [Download model (STL)](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/Medium%20radius%20gasket.stl) | Likely to print |  |
| Large radius / [Download model (STL)](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/Large%20radius%20gasket.stl) | Likely to fail |  |
| Full radius/round / [Download model (STL)](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/Full%20radius%20gasket.stl) | Will fail |  |

### Examples of custom-designed tearaway supports

This table compares different representative silicone part models, how PreForm supports them, and how you can support them with custom-designed support structures. Custom supports can be removed with flush cutters, resulting in surfaces with minimal ridgelines instead of numerous small touchpoint artifacts, enhancing surface quality. Download the models for the examples below to examine in more detail or print them yourself.

| Original part geometry | Auto-generated supports / (less preferable option) | Custom-designed supports / (more preferable option) | Final part printed directly on build platform |
| --- | --- | --- | --- |
| [STL](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-elbow-model.stl) |  | [STL](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-elbow-custom-supports.stl) \| [STEP](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-elbow-custom-supports.step) |  |
| [STL](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-bellows-model.stl) / Note: Bellows-like models are very flexible and do not print well without supports, even if they are well-adhered to the build platform. They stretch and compress between layers, leading to ripping and poor layer registration. |  | [STL](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-bellows-custom-supports.stl) \| [STEP](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-bellows-custom-supports.step) / Note: This model includes a [vent hole](https://support.formlabs.com/s/article/Adding-holes-to-models-in-PreForm) at the base. |  |
| [STEP](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-standoff-model.step) |  | [STL](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-standoff-custom-supports.stl) \| [STEP](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-standoff-custom-supports.step) |  |
| [STL](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-plug-model.stl) \| [STEP](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-plug-model.step) |  | [STL](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-plug-custom-supports.stl) \| [STEP](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/Example%20models/silicone-plug-custom-supports.step) / Note: This custom CAD support structure comes up though the inside of the model before bridging through the middle at the end to support the overhang. |  |

### Designing custom tearaway supports

Watch this video for expert tips on designing custom tearaway supports for models printed in Silicone 40A Resin. Learn how to take part geometry into account when creating supports as well as Silicone 40A Resin's unique properties, such as a high elongation at break (230%), and tear strength (12 kN/m). By strategically designing tearaway supports, you can improve print success, ensure easy support removal, and achieve an excellent surface finish with no small touchpoints that could interfere with the part’s application. The video also covers techniques for reinforcing tall parts to enhance printing reliability and demonstrates strategies for common elastomeric models like bellows, gaskets, seals, and tubes.

[VIDEO] https://www.youtube.com/embed/k0EYx34QDNQ?si=02XXTHfKecVjVK6I

### Models with cups

Include vent or drain holes whenever possible to alleviate [suction cups](/global/support/Preventing-suction-cups-in-PreForm/) while printing with Silicone 40A Resin. Cupping increases the possibility of print failures resulting from [part blowouts](/global/support/Cupping-Blowout/). For geometries that don’t have an obvious location for drain holes, consider adding them to custom designed support structures as shown in the example here.

[IMG] https://formlabs-media.formlabs.com/filer_public/97/3d/973de80b-c93c-4a57-91a0-402841757142/silicone-part-without-vents.png (alt: Example model without a custom support structure)

[IMG] https://formlabs-media.formlabs.com/filer_public/97/3d/973de80b-c93c-4a57-91a0-402841757142/silicone-part-without-vents.png (alt: Example model without a custom support structure)

[IMG] https://formlabs-media.formlabs.com/filer_public/f6/9a/f69ab872-3296-4e88-8de8-7c5600d91bd4/silicone-part-with-vents.jpg (alt: Example model with a vent in the custom support structure)

[IMG] https://formlabs-media.formlabs.com/filer_public/f6/9a/f69ab872-3296-4e88-8de8-7c5600d91bd4/silicone-part-with-vents.jpg (alt: Example model with a vent in the custom support structure)
_Example model without a custom support structure_
_Example model with a vent in the custom support structure_

### Design specifications

**Supported wall thickness**

Minimum: 1.0 mm

[IMG] https://formlabs-media.formlabs.com/filer_public/0f/0c/0f0cc234-e066-4358-afae-31903f03fa26/minimum-supported-wall-thickness.png (alt: Supported wall thickness)

[IMG] https://formlabs-media.formlabs.com/filer_public/0f/0c/0f0cc234-e066-4358-afae-31903f03fa26/minimum-supported-wall-thickness.png (alt: Supported wall thickness)

**Unsupported wall thickness**

Recommended: 2.0 mm

[IMG] https://formlabs-media.formlabs.com/filer_public/3e/12/3e1202b8-56bf-4814-bd4d-a194b29a3f77/minimum-unsupported-wall-thickness.png (alt: Unsupported wall thickness)

[IMG] https://formlabs-media.formlabs.com/filer_public/3e/12/3e1202b8-56bf-4814-bd4d-a194b29a3f77/minimum-unsupported-wall-thickness.png (alt: Unsupported wall thickness)

**Unsupported overhangs**

Maximum length: 400 microns

[IMG] https://formlabs-media.formlabs.com/filer_public/40/d4/40d4fdeb-940c-4465-a243-4c0c8eee2f67/maximum-unsupported-overhang.png (alt: Unsupported overhangs)

[IMG] https://formlabs-media.formlabs.com/filer_public/40/d4/40d4fdeb-940c-4465-a243-4c0c8eee2f67/maximum-unsupported-overhang.png (alt: Unsupported overhangs)

**Unsupported angles**

Recommended: 45 degrees

[IMG] https://formlabs-media.formlabs.com/filer_public/d9/be/d9bed434-685e-420b-9304-9d7190461398/minimum-unsupported-overhang-angle.png (alt: Unsupported angles)

[IMG] https://formlabs-media.formlabs.com/filer_public/d9/be/d9bed434-685e-420b-9304-9d7190461398/minimum-unsupported-overhang-angle.png (alt: Unsupported angles)

**Vertical wire diameter**

Recommended: 1.0 mm

[IMG] https://formlabs-media.formlabs.com/filer_public/d8/b6/d8b68ab5-d267-45d5-ab6b-b460132901db/minimum-vertical-wire-diameter.png (alt: Vertical wire diameter)

[IMG] https://formlabs-media.formlabs.com/filer_public/d8/b6/d8b68ab5-d267-45d5-ab6b-b460132901db/minimum-vertical-wire-diameter.png (alt: Vertical wire diameter)

**Minimum hole diameter**

Recommended: 1.0 mm

[IMG] https://formlabs-media.formlabs.com/filer_public/12/f4/12f4d047-5e49-4e13-bcb7-ddde72f092a4/minimum-hole-diameter.png (alt: Minimum hole diameter)

[IMG] https://formlabs-media.formlabs.com/filer_public/12/f4/12f4d047-5e49-4e13-bcb7-ddde72f092a4/minimum-hole-diameter.png (alt: Minimum hole diameter)

### Additional resources

- [Using Silicone 40A Resin](/global/support/Using-Silicone-40A-Resin/)
- [Advanced tips for printing with Silicone 40A Resin](/global/support/Advanced-tips-for-printing-with-Silicone-40A-Resin/)
- [Troubleshooting issues with parts printed in Silicone 40A Resin](/global/support/Troubleshooting-issues-with-parts-printed-in-Silicone-40A-Resin/)
- [Silicone 40A IPA sonication wash guide](/global/support/Silicone-40A-IPA-Sonication-wash-guide/)
- [Silicone 40A Resin safety data sheet (SDS)](https://formlabs.com/global/materials/#data-sheets)
